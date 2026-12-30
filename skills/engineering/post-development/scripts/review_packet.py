#!/usr/bin/env python3
"""Build the reviewers' packets for one review round. Run inside the repo:

  review_packet.py <base> <round> <P> <requirements.md> [--risky]

Snapshots the working tree (untracked files included, real index untouched) to
<P>/tree-<round>, takes the diff (round 1: since the base; later rounds: since the
last round), picks the reviews from its size, and writes one packet per review to
<P>/packet-<review>-r<round>.md: the brief word for word, the requirements file as
given, and the diff as git prints it. Round 1 sees only the top of each docs/wiki/log file (goal,
requirements, steps), none of its dated entries or handoffs, later rounds nothing of it: a reviewer told
what the implementer or an earlier reviewer concluded tends to agree. Prints JSON listing the packets and the
reviewers' effort: the session's ($CLAUDE_EFFORT), one step up when the change is big
or --risky (money, data integrity, security, concurrency, schema migrations). --risky
in any round holds for every later round. Stops if a changed file's name says it may hold
secrets, unless <P>/not-secret lists its path.

  review_packet.py --check <P>

Says whether the work is done: the code is what the last round reviewed, every
packet has its report saved as <P>/report-<review>-r<round>.md ending REVIEW COMPLETE,
every report has its "review | Round <n>, <review>" entry in
docs/wiki/log (where the repo has that folder), and every finding (F1, F2, ... in each report,
plus any other id in the ledger) has a valid row in <P>/findings.tsv:
<review>-r<round>-F<n> TAB fixed|fixed-no-test|rejected|deferred TAB evidence
(deferred: recheck findings only). A fixed row must
name, in backticks, a test added or edited after that round's snapshot, and every test
name it gives must be one. Prints JSON, with
report_rows, the report's Findings and Final check rows, and the count of findings fixed, fixed-no-test, rejected, deferred and open, for the report, and
code_changed: false when the whole change is docs or text only.
--selftest checks it on a throwaway repo.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SMALL = 300  # changed lines below which two combined reviews do the job
MANY_FILES = 10  # shortcut: size only, the skill adds risk areas (money, data, security) by judgement
STATUSES = ("fixed", "fixed-no-test", "rejected", "deferred")
EFFORTS = ["low", "medium", "high", "xhigh", "max"]
# shortcut: by path only; a repo that reads .md or .txt files at runtime needs them treated as code
DOCS = re.compile(r"\.(md|mdx|rst|txt|adoc)$|^docs/", re.I)
# shortcut: by name only; a secret pasted into an ordinary file is not caught, use a secret scanner for that
SECRET = re.compile(r"(^|/)(\.env(\.(?![^/]*(example|sample|template|dist)$)[^/]+)?|id_(rsa|dsa|ecdsa|ed25519)"
                    r"|credentials(\.json)?|[^/]+\.(pem|key|p12|pfx))$", re.I)
# the logs are written as the work goes: no later-round packet shows them, no edit there needs a round
NO_LOG = ("--", ":(top)", ":(top,exclude)docs/wiki/log")
# from the first dated entry or handoff on, a log records what was concluded; a "## Steps" heading above stays
TIMELINE = re.compile(r"^## (?:\[|Handoff to ).*", re.M | re.S)
TEST_FILE = re.compile(r"test|spec", re.I)  # shortcut: path-based, misses tests kept beside code under other names
# shortcut: common test-definition shapes (pytest, unittest, Go, Rust, JS, JUnit); add one when a repo uses another
TEST_DEF = re.compile(r"\b(def|func|fn)\s+test|\b(it|test|describe)\s*\(|@Test\b|\bTest\w*\s*\(|\bfun\s+`", re.I)

FOCUS = {
    "requirements": "requirements missed or built wrongly, and bugs.",
    "tests": "use cases without a real test, boundaries, errors and unusual states, and tests that would "
             "pass if the behaviour broke (expected value taken from the code under test) or fail if only "
             "the internals changed.",
    "safety": "security, data loss, broken project rules, an approach docs/wiki/failures records as failed, problems silenced instead of fixed "
              "(ignore comments, skipped tests, swallowed errors), and needless complexity.",
    "architecture": "whether the change fits the architecture this repo already uses, judged from its "
                    "own layout, architecture docs and decision records, and the code around the change, "
                    "not from an outside ideal. Look for code in the wrong layer or module, dependencies "
                    "pointing the wrong way, a boundary or interface bypassed, a decision record "
                    "contradicted, a domain term used differently from the repo's glossary, and new code "
                    "that duplicates a helper or pattern the repo already has.",
}
COMBINED = {"correctness": ["requirements", "tests"], "design": ["safety", "architecture"]}
RULES = ["AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", ".github/copilot-instructions.md", "docs/wiki/index.md", "docs/wiki/failures"]
ARCH = ["ARCHITECTURE.md", "GLOSSARY.md", "CONTEXT.md", "docs/adr", "docs/architecture"]

BRIEF = """Review a finished code change in this repository. You are an independent reviewer:
be skeptical, and read the surrounding code, not only the diff.

Read only: other agents share this folder and it holds uncommitted work. Do not edit the
repository, run its tests or programs, change git, use the network, or open .env or
credential files. Do not open the files in docs/wiki/log/, whatever the project rules say: they
record earlier reviews, and your judgement must be your own; the diff holds all you may see of
them. The one file you may write is your report, below. Do the review
yourself: no skills and no other agents.

- Repository: {repo}
- Change: {change}
- Requirements: below
- Project rules: {rules}
- Architecture docs: {arch}

Review everything, and look hardest at:
{focus}

Number your findings, one problem per number: anything that needs its own fix gets its
own number. Start each with one line in this form:
F1 [blocker|should-fix|minor] file:line: what goes wrong
then give a concrete input or state that shows it, and the evidence in the code. Report
only what you can support from the code, however small. If you find nothing, write the
line NO FINDINGS and list what you checked.

Deliverable: write the whole review, ending with the line REVIEW COMPLETE, to
{report}
with the Write tool. Then reply with the single word: saved. Finding problems is a
success, not a failure.
"""

# Later rounds judge the fixes only. A fresh reader of a whole change always finds something,
# so asking for "anything, however small" on the same text never reaches a fixed point.
RECHECK_BRIEF = """Re-check the fixes made after an earlier review of a change in this repository. You are an
independent reviewer. The earlier rounds reviewed the rest of the change; do not review it again.

Read only: other agents share this folder and it holds uncommitted work. Do not edit the
repository, run its tests or programs, change git, use the network, or open .env or
credential files. Do not open the files in docs/wiki/log/, whatever the project rules say: they
record earlier reviews, and your judgement must be your own; the diff holds all you may see of
them. The one file you may write is your report, below. Do the review
yourself: no skills and no other agents.

- Repository: {repo}
- Change: {change}
- Requirements: below
- Project rules: {rules}

Read the diff and only the code or text around the lines it changes. Report a problem only if
it is one of these, and say which:
(a) a fix that does not fix what it set out to, or that breaks a requirement below;
(b) a defect the fix introduced (a bug, a contradiction with text beside it, a missing case it opened).
Do not raise new topics about text or code the diff did not touch, or wording and style
preferences. Mark [blocker] or [should-fix] only for a problem that changes behaviour or a
decision; use [minor] for the rest, and keep minor findings to what you would not want merged.

Number your findings, one problem per number, each starting with one line in this form:
F1 [blocker|should-fix|minor] file:line: what goes wrong
then a concrete input or state that shows it, and the evidence in the code. If the fixes are
right, write the line NO FINDINGS and list what you checked: that is the expected result.

Deliverable: write the whole review, ending with the line REVIEW COMPLETE, to
{report}
with the Write tool. Then reply with the single word: saved.
"""


def git(*args, env=None, stdin=None):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True, input=stdin,
                          env={**os.environ, **(env or {})}).stdout


def repo_root():
    return git("rev-parse", "--show-toplevel").strip()


def stop_on_secrets(start, P):
    """Packets hold the diff word for word, so a secret file in it would reach every reviewer."""
    root, cleared = repo_root(), P / "not-secret"
    names = (git("-C", root, "diff", "--name-only", "-z", start)
             + git("-C", root, "ls-files", "-oz", "--exclude-standard")).split("\0")
    ok = cleared.read_text().splitlines() if cleared.exists() else []
    bad = sorted({n for n in names if SECRET.search(n) and n not in ok})
    if bad:
        sys.exit(f"may hold secrets, so no packet was written: {', '.join(bad)}. Ask the user: ignore or move each "
                 f"file, or, if they confirm it holds no secret, add its path as a line in {cleared}")


def write_tree(index):
    env = {"GIT_INDEX_FILE": str(index)}
    root = repo_root()  # run from a subfolder, "." would leave the rest of the repo out
    # subagent worktrees aren't the work; git add fails if asked to exclude a folder it already ignores
    ignored = subprocess.run(["git", "-C", root, "check-ignore", "-q", ".claude/worktrees"]).returncode == 0
    git("-C", root, "add", "-A", "--", ".", *([] if ignored else [":(exclude).claude/worktrees"]), env=env)
    return git("write-tree", env=env).strip()


def snapshot(P, rnd):
    tree = write_tree(P / "idx")
    (P / f"tree-{rnd}").write_text(tree)
    return tree


def logs(tree):
    """(mode, blob, path, text) of every log in a tree."""
    for row in git("-C", repo_root(), "ls-tree", "-rz", tree, "--", "docs/wiki/log").split("\0"):
        if row:
            meta, path = row.split("\t", 1)
            mode, _, blob = meta.split()
            yield mode, blob, path, git("cat-file", "blob", blob)


def unlogged_reviews(P, now, names):
    """Reviews whose log entry is not there yet. An entry from before the round's snapshot is an earlier run's."""
    if not (Path(repo_root()) / "docs/wiki/log").is_dir():
        return []  # the repo keeps its log elsewhere, or none
    current = "".join(text for *_, text in logs(now))
    out = []
    for name in names:
        review, rnd = name.rsplit("-r", 1)
        heading = re.compile(rf"^## \[[^\]\n]*\] review \| Round {rnd}, {review}\b", re.M | re.I)
        before = "".join(text for *_, text in logs((P / f"tree-{rnd}").read_text().strip()))
        if len(heading.findall(current)) <= len(heading.findall(before)):
            out.append(f"Round {rnd}, {review}")
    return out


def without_timeline(tree, index):
    """The tree with every log cut down to its top, built in a throwaway index."""
    env = {"GIT_INDEX_FILE": str(index)}
    root = repo_root()
    git("-C", root, "read-tree", tree, env=env)
    for mode, _, path, text in logs(tree):
        blob = git("hash-object", "-w", "--stdin", stdin=TIMELINE.sub("", text)).strip()
        git("-C", root, "update-index", "--cacheinfo", f"{mode},{blob},{path}", env=env)
    return git("write-tree", env=env).strip()


def test_lines(start, tree):
    """Test-definition lines added since start, or whose test body was edited, as one string."""
    keep, out = False, []
    # shortcut: -W widens a hunk to its enclosing function, or the whole class for indented methods
    for line in git("diff", "-W", start, tree).splitlines():
        if line.startswith("+++ "):
            keep = bool(TEST_FILE.search(line[4:]))
        elif keep and line[:1] in "+ " and line[:3] != "+++" and TEST_DEF.search(line):
            out.append(line[1:])
    return "\n".join(out)


def effort_for(big, risky):
    session = os.environ.get("CLAUDE_EFFORT", "").strip() or "medium"
    i = EFFORTS.index(session) if session in EFFORTS else 1
    return EFFORTS[min(i + 1, len(EFFORTS) - 1)] if (big or risky) else EFFORTS[i]


def check(P):
    P = Path(P).resolve()
    rounds = sorted(int(t.name[5:]) for t in P.glob("tree-[0-9]*"))
    if not rounds:
        sys.exit(f"no review round in {P} yet: run round 1 first")
    last = rounds[-1]
    now = write_tree(P / "idx-check")
    last_tree = (P / f"tree-{last}").read_text().strip()
    fixes = git("diff", "--name-only", last_tree, now, *NO_LOG).splitlines()
    reviewed = not fixes
    # anything not clearly minor counts, so an odd format costs a round instead of skipping one
    severe = any(re.search(r"^\W*F\d+\b(?!\W*minor\b)", r.read_text(), re.M | re.I)
                 for r in P.glob(f"report-*-r{last}.md"))
    # fixes to text after a round that found only minor problems need no further round
    skipped = not reviewed and not severe and all(DOCS.search(f) for f in fixes)
    reviewed = reviewed or skipped
    since = {}  # round -> test lines changed after that round's snapshot

    def added(finding):
        m = re.search(r"-r(\d+)-F\d+$", finding)
        rnd = int(m.group(1)) if m and (P / f"tree-{m.group(1)}").exists() else 0
        if rnd not in since:
            start = (P / f"tree-{rnd}" if rnd else P / "base").read_text().strip()
            since[rnd] = test_lines(start, now)
        return since[rnd]
    missing, incomplete, ids, saved = [], [], [], []
    for packet in sorted(P.glob("packet-*.md")):
        name = packet.stem[len("packet-"):]
        report = P / f"report-{name}.md"
        if not report.exists():
            missing.append(report.name)
            continue
        saved.append(name)
        text = report.read_text()
        lines = [x.strip() for x in text.splitlines() if x.strip()]
        found = [f"{name}-F{n}" for n in dict.fromkeys(re.findall(r"^\W*F(\d+)\b", text, re.M))]
        if not lines or lines[-1] != "REVIEW COMPLETE" or not (found or "NO FINDINGS" in text):
            incomplete.append(report.name)
        ids += found
    ledger = P / "findings.tsv"
    closed = {}
    for row in (ledger.read_text().splitlines() if ledger.exists() else []):
        cells = row.split("\t")
        if cells[0].strip() and cells[0].strip() not in ids:
            ids.append(cells[0].strip())  # your own findings count and must close like the reviewers'
        if len(cells) < 3 or cells[1].strip() not in STATUSES or not cells[2].strip():
            continue
        if cells[1].strip() == "deferred" and not cells[0].startswith("recheck-"):
            continue  # only a recheck can raise something outside what it was asked to judge
        cited = re.findall(r"`([^`]+)`", cells[2])
        tests = added(cells[0].strip())
        named = [c for c in cited if len(c) >= 4 and re.search(rf"(?<!\w){re.escape(c)}(?!\w)", tests)]
        gone = [c for c in cited if re.fullmatch(r"test\w*", c, re.I) and c not in named]
        if cells[1].strip() == "fixed" and (not named or gone):
            continue  # a fix counts only with a test this change adds or edits
        closed[cells[0].strip()] = cells[1].strip()
    open_ = [i for i in ids if i not in closed]
    unlogged = unlogged_reviews(P, now, saved)
    out = {"done": reviewed and not (missing or incomplete or open_ or unlogged), "reviewed": reviewed,
           "missing_reports": missing, "incomplete_reports": incomplete, "open_findings": open_,
           "unlogged_reviews": unlogged,
           "untested_fixes": [i for i in ids if closed.get(i) == "fixed-no-test"],
           "deferred": [i for i in ids if closed.get(i) == "deferred"],
           "counts": {k: sum(closed.get(i) == k for i in ids) for k in STATUSES}
           | {"open": len(open_)},
           "code_changed": any(not DOCS.search(f) for f in
                               git("diff", "--name-only", (P / "base").read_text().strip(), now).splitlines())}
    untested = ", ".join(out["untested_fixes"]) or "none"
    out["report_rows"] = ["| Findings | " + ", ".join(f"{n} {k}" for k, n in out["counts"].items()) + " |",
                          f"| Final check | done: {str(out['done']).lower()}, reviewed: {str(reviewed).lower()}, "
                          f"open findings: {', '.join(open_) or 'none'}, untested fixes: {untested} |"]
    if skipped:
        out["no_round_needed"] = "only text changed since a round with no blocker or should-fix finding"
    if not reviewed:
        out["next_round"] = last + 1
    return out


def diff_size(a, b, paths=()):
    rows = [line.split("\t") for line in git("diff", "--numstat", a, b, *paths).splitlines()]
    lines = sum(int(x) + int(y) for x, y, _ in rows if x != "-")  # binary files count as 0
    return lines, len(rows)


def pick(rnd, lines, docs_only=False):
    if rnd > 1:
        return {"recheck": list(FOCUS)}
    if docs_only and lines < SMALL:
        return {"review": list(FOCUS)}  # text has no code to split across two readers
    if lines < SMALL:
        return COMBINED
    return {f: [f] for f in FOCUS}


def fence(text):
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    return "`" * max(3, longest + 1)


def build(base, rnd, P, requirements, risky=False):
    P, rnd = Path(P).resolve(), int(rnd)
    root = Path(git("rev-parse", "--show-toplevel").strip()).resolve()
    if P == root or root in P.parents:  # an empty $P resolves to the folder the command ran in
        sys.exit(f"the packet folder must be outside the repo, not {P}: make it with mktemp -d")
    if risky:
        (P / "risky").write_text("set\n")
    risky = (P / "risky").exists()
    req = Path(requirements).read_text()
    if not req.strip():
        sys.exit("requirements file is empty: write the requirements first")
    if rnd == 1:
        start = git("merge-base", base, "HEAD").strip()
        (P / "base").write_text(start)
        change = "the diff below, which holds the whole change, untracked files included"
    else:
        prev = P / f"tree-{rnd - 1}"
        if not prev.exists():
            sys.exit(f"no snapshot for round {rnd - 1} in {P}: run the rounds in order")
        start = prev.read_text().strip()
        change = ("the diff below: only the fixes made since the last review round. The rest of "
                  "the change was reviewed already, but read it where the fixes touch it.")
    stop_on_secrets(start, P)
    tree = snapshot(P, rnd)
    if rnd == 1:
        a, b, paths = without_timeline(start, P / "idx-a"), without_timeline(tree, P / "idx-b"), ()
    else:
        a, b, paths = start, tree, NO_LOG
    diff = git("diff", a, b, *paths)
    if not diff.strip():
        sys.exit(f"empty diff for round {rnd}: nothing changed, so there is nothing to review")
    lines, files = diff_size(a, b, paths)
    docs_only = all(DOCS.search(f) for f in git("diff", "--name-only", a, b, *paths).splitlines())
    root = Path(repo_root())

    def found(names):
        return ", ".join(n for n in names if (root / n).exists()) or "none"

    out = []
    for name, focuses in pick(rnd, lines, docs_only).items():
        report = P / f"report-{name}-r{rnd}.md"
        brief = (RECHECK_BRIEF if rnd > 1 else BRIEF).format(repo=root, change=change, rules=found(RULES), arch=found(ARCH), report=report,
                             focus="\n".join(f"- {f}: {FOCUS[f]}" for f in focuses))
        f = fence(diff)
        packet = P / f"packet-{name}-r{rnd}.md"
        packet.write_text(f"{brief}\n## Requirements\n\n{req.strip()}\n\n## Diff\n\n{f}diff\n{diff}{f}\n")
        out.append({"review": name, "packet": str(packet), "report": str(report)})
    big = lines >= SMALL or files >= MANY_FILES
    return {"round": rnd, "changed_lines": lines, "changed_files": files, "big": big,
            "effort": effort_for(big, risky),
            "model": "opus", "reviews": out}


def selftest():
    with tempfile.TemporaryDirectory() as d:
        repo, P = Path(d, "repo"), Path(d, "P")
        repo.mkdir()
        P.mkdir()
        os.chdir(repo)
        git("init", "-qb", "main")
        Path("AGENTS.md").write_text("rules\n")
        Path("docs/wiki/failures").mkdir(parents=True)
        Path("docs/wiki/failures/x.md").write_text("x fails\n")
        git("add", "-A")
        git("-c", "user.name=t", "-c", "user.email=t@e", "commit", "-qm", "start")
        req = P / "req.md"
        req.write_text("1. do it\n")
        Path("a.py").write_text("x = 1\n")  # untracked: must still be reviewed
        Path(".claude/worktrees/agent-1").mkdir(parents=True)
        Path(".claude/worktrees/agent-1/w.py").write_text("w = 1\n")
        Path("docs/wiki/log").mkdir()
        log = Path("docs/wiki/log/b.md")
        log.write_text("# b\n**Goal:** kept goal\n## Steps\n- [x] kept step\n## [2026-01-01 10:00] main | chose\nearlier choice\n"
                       "## [2026-01-01 10:01] review | Round 1\nearlier finding\n"
                       "## [2026-01-01 10:02] subagent | read\nearlier reply\n"
                       "## [2026-01-01 10:03] result | Pass\nearlier verdict\n## Handoff to #2\nearlier handoff\n")
        r1 = build("main", 1, P, req)
        assert [r["review"] for r in r1["reviews"]] == ["correctness", "design"], r1
        text = Path(r1["reviews"][0]["packet"]).read_text()
        assert "kept goal" in text and "kept step" in text, "round 1 reviews the top of the log"
        assert not any(f"earlier {w}" in text for w in ("choice", "finding", "reply", "verdict", "handoff")), "no entry"
        assert "Do not open the files in docs/wiki/log/" in text and "earlier finding" in log.read_text()
        assert r1["big"] is False and r1["changed_files"] == 2, r1
        text = Path(r1["reviews"][0]["packet"]).read_text()
        assert "+x = 1" in text and "1. do it" in text and "- tests:" in text and "AGENTS.md" in text
        assert "AGENTS.md, docs/wiki/failures" in text, "reviewers are pointed at recorded failures"
        assert "code under test" in text and "only the internals" in text, "the tests focus names vacuous and pinned tests"
        assert "a.py" not in git("ls-files"), "the real index was touched"
        assert "w.py" not in text and r1["changed_files"] == 2, "a subagent worktree must stay out of the review"
        Path(".git/info/exclude").write_text(".claude/worktrees/\n")  # git add rejects naming an ignored folder
        assert write_tree(P / "idx-ignored") == (P / "tree-1").read_text().strip()
        Path(".git/info/exclude").write_text("")
        Path("a.py").write_text("x = 2\n")
        log.write_text(log.read_text() + "later entry\n")
        r2 = build("main", 2, P, req)
        assert [r["review"] for r in r2["reviews"]] == ["recheck"] and r2["changed_lines"] == 2, r2
        text = Path(r2["reviews"][0]["packet"]).read_text()
        assert "-x = 1" in text and "+x = 2" in text and "Re-check the fixes" in text
        assert "later entry" not in text, "later rounds never see the log"
        assert r2["model"] == "opus" and r1["model"] == "opus", "every reviewer runs on opus"
        for inside in ("", "sub"):  # an unset $P must not turn the repo into the packet folder
            try:
                build("main", 2, inside, req, risky=True)
                raise AssertionError(f"a packet folder in the repo must be refused: {inside!r}")
            except SystemExit as e:
                assert "outside the repo" in str(e), e
        assert not Path("risky").exists(), "nothing is written before the refusal"
        Path("b.py").write_text("y = 1\n" * SMALL)
        r3 = build("main", 3, P, req)
        assert [r["review"] for r in r3["reviews"]] == ["recheck"], "later rounds are one recheck, however big the fix"
        assert r3["big"] is True, r3
        try:
            build("main", 4, P, req)
            raise AssertionError("an empty diff must stop the round")
        except SystemExit:
            pass
        Path("c.md").write_text("```\ncode\n```\n")
        r5 = build("main", 5, P, req)
        assert "````diff" in Path(r5["reviews"][0]["packet"]).read_text(), "fence must outlast backticks"
        for i in range(MANY_FILES):
            Path(f"m{i}.py").write_text("z = 1\n")
        r6 = build("main", 6, P, req)
        assert r6["big"] is True and r6["changed_lines"] < SMALL, "many small files still count as big"
        assert str(P / "report-correctness-r1.md") in Path(r1["reviews"][0]["packet"]).read_text(), "brief names the report"
        for env, big, risky, want in [("medium", False, False, "medium"), ("medium", True, False, "high"),
                                      ("medium", False, True, "high"), ("", False, False, "medium"),
                                      ("max", True, True, "max"), ("high", False, False, "high")]:
            os.environ["CLAUDE_EFFORT"] = env
            assert effort_for(big, risky) == want, (env, big, risky)
        os.environ["CLAUDE_EFFORT"] = "medium"
        assert r6["effort"] in EFFORTS
    with tempfile.TemporaryDirectory() as d:
        repo, P = Path(d, "repo"), Path(d, "P")
        repo.mkdir()
        P.mkdir()
        os.chdir(repo)
        git("init", "-qb", "main")
        git("-c", "user.name=t", "-c", "user.email=t@e", "commit", "-q", "--allow-empty", "-m", "start")
        req = P / "req.md"
        req.write_text("1. do it\n")
        Path("a.py").write_text("x = 1\n")
        Path("tests").mkdir()
        Path("tests/test_a.py").write_text("def test_old():\n    pass\n")
        build("main", 1, P, req, risky=True)
        c = check(P)
        assert not c["done"] and c["reviewed"] and len(c["missing_reports"]) == 2, c
        (P / "report-correctness-r1.md").write_text("F1 [minor] a.py:1: x\n**F2** [minor] a.py:1: y\nREVIEW COMPLETE\n")
        (P / "report-design-r1.md").write_text("NO FINDINGS\nchecked a.py\n")
        c = check(P)
        assert c["incomplete_reports"] == ["report-design-r1.md"], "a report must end REVIEW COMPLETE"
        assert c["open_findings"] == ["correctness-r1-F1", "correctness-r1-F2"], c
        (P / "report-design-r1.md").write_text("NO FINDINGS\nchecked a.py\nREVIEW COMPLETE\n")

        def ledger(f1):
            (P / "findings.tsv").write_text(f"correctness-r1-F1\t{f1}\ncorrectness-r1-F2\trejected\tno caller\n")
            return check(P)

        assert ledger("fixed\t`test_old`")["open_findings"] == ["correctness-r1-F1"], "a test from before the review proves nothing"
        Path("tests/test_a.py").write_text("def test_old():\n    pass\n\n\ndef test_x():\n    assert 1\n")  # the fix's test
        (P / "findings.tsv").write_text("correctness-r1-F1\tfixed\t`test_x` fails before\ncorrectness-r1-F2\trejected\t\n")
        assert check(P)["open_findings"] == ["correctness-r1-F2"], "a row without evidence stays open"
        assert ledger("fixed\t`test_nope` passes")["open_findings"] == ["correctness-r1-F1"], "a test not in the change"
        assert ledger("fixed\ttest_x passes")["open_findings"] == ["correctness-r1-F1"], "cite the test in backticks"
        assert ledger("fixed\t`pass` `test`")["open_findings"] == ["correctness-r1-F1"], "a stray word is not a test"
        assert ledger("fixed\t`test_x` and `test_gone`")["open_findings"] == ["correctness-r1-F1"], "every test named must exist"
        assert ledger("fixed\t`test_x` and `refund(5)`")["open_findings"] == [], "other code may be cited too"
        c = ledger("fixed-no-test\treworded the doc")
        assert c["untested_fixes"] == ["correctness-r1-F1"], c
        assert c["counts"] == {"fixed": 0, "fixed-no-test": 1, "rejected": 1, "deferred": 0, "open": 0}, c
        (P / "findings.tsv").write_text("correctness-r1-F1\tfixed-no-test\treworded the doc\n"
                                        "correctness-r1-F2\trejected\tno caller\n"
                                        "user-1\trejected\t2.5% of 1000 is 25\nuser-2\tfixed\tno test named\n")
        c = check(P)
        assert c["counts"] == {"fixed": 0, "fixed-no-test": 1, "rejected": 2, "deferred": 0, "open": 1}, "own rows are counted"
        assert c["open_findings"] == ["user-2"] and not c["done"], "an own row must close like any other"
        Path("tests/test_a.py").write_text("def test_old():\n    assert 2\n\n\ndef test_x():\n    assert 1\n")
        assert ledger("fixed\t`test_old`")["open_findings"] == [], "editing a test's body after the review counts"
        assert not check(P)["done"] and check(P)["next_round"] == 2, "the fixes need a round"
        r2 = build("main", 2, P, req)
        assert r2["effort"] == effort_for(False, True), "--risky holds for later rounds"
        (P / "report-recheck-r2.md").write_text("NO FINDINGS\nchecked tests\nREVIEW COMPLETE\n")
        assert check(P)["done"] is True
        Path("a.py").write_text("x = 2\n")  # a fix after the last review
        c = check(P)
        assert not c["done"] and not c["reviewed"] and c["next_round"] == 3, c
        assert "a.py" not in git("ls-files"), "the check touched the real index"
        (P / "report-x-r1.md").write_text("I looked and it is fine.\nREVIEW COMPLETE\n")
        (P / "packet-x-r1.md").write_text("")
        assert "report-x-r1.md" in check(P)["incomplete_reports"], "unnumbered findings must not pass"
        assert c["code_changed"] is True, "a.py is code"
    with tempfile.TemporaryDirectory() as d:
        repo, P = Path(d, "repo"), Path(d, "P")
        repo.mkdir()
        P.mkdir()
        os.chdir(repo)
        git("init", "-qb", "main")
        git("-c", "user.name=t", "-c", "user.email=t@e", "commit", "-q", "--allow-empty", "-m", "start")
        (P / "req.md").write_text("1. doc it\n")
        Path("docs").mkdir()
        Path("docs/guide.html").write_text("x\n")
        Path("README.md").write_text("x\n")
        d1 = build("main", 1, P, P / "req.md")
        assert [r["review"] for r in d1["reviews"]] == ["review"], "docs only: one reviewer"
        assert check(P)["code_changed"] is False, "docs and text only"
        (P / "report-review-r1.md").write_text("F1 [minor] README.md:1: wording\nREVIEW COMPLETE\n")
        (P / "findings.tsv").write_text("review-r1-F1\tfixed-no-test\treworded\n")
        Path("README.md").write_text("y\n")
        c = check(P)
        assert c["done"] and c.get("no_round_needed"), "text fixes after a minor-only round need no round"
        (P / "report-review-r1.md").write_text("F1 [should-fix] README.md:1: wrong\nREVIEW COMPLETE\n")
        c = check(P)
        assert not c["done"] and c["next_round"] == 2, "a should-fix finding still needs a recheck"
        Path("README.md").write_text("x\n")
        Path("docs/wiki/log").mkdir(parents=True)
        Path("docs/wiki/log/b.md").write_text("## Result: Pass\n")
        c = check(P)
        assert not c["done"] and c["unlogged_reviews"] == ["Round 1, review"], "a report without its log entry"
        Path("docs/wiki/log/b.md").write_text("## [2026-01-01 10:00] review | Round 1, review\n## Result: Pass\n")
        c = check(P)
        assert c["done"] and not c["unlogged_reviews"], "the log is written after the review and needs no round"
        assert c["report_rows"] == ["| Findings | 0 fixed, 1 fixed-no-test, 0 rejected, 0 deferred, 0 open |",
                                    "| Final check | done: true, reviewed: true, open findings: none, "
                                    "untested fixes: review-r1-F1 |"], c["report_rows"]
        real = (P / "tree-1").read_text()
        (P / "tree-1").write_text(write_tree(P / "idx-old"))
        assert check(P)["unlogged_reviews"] == ["Round 1, review"], "an earlier run's entry does not count"
        (P / "tree-1").write_text(real)
        Path("README.md").write_text("y\n")
        assert not check(P)["done"], "other text still does"
        Path("setup.cfg").write_text("[x]\n")
        assert check(P)["code_changed"] is True, "config is code"
        Path("setup.cfg").unlink()
        for head, done in [("**F1** [blocker]", False), ("F1 [**should-fix**]", False), ("F1: Blocker", False),
                           ("F1 no severity given", False), ("**F1** [minor]", True)]:
            (P / "report-review-r1.md").write_text(f"{head} README.md:1: wrong\nREVIEW COMPLETE\n")
            assert check(P)["done"] is done, f"severity misread in {head!r}"
    with tempfile.TemporaryDirectory() as d:
        repo, P = Path(d, "repo"), Path(d, "P")
        (repo / "sub").mkdir(parents=True)
        P.mkdir()
        os.chdir(repo)
        git("init", "-qb", "main")
        Path("root.py").write_text("a = 1\n")
        Path("sub/b.py").write_text("b = 1\n")
        git("add", "-A")
        git("-c", "user.name=t", "-c", "user.email=t@e", "commit", "-qm", "start")
        (P / "req.md").write_text("1. do it\n")
        Path("sub/b.py").write_text("b = 2\n")
        os.chdir("sub")
        r1 = build("main", 1, P, P / "req.md")
        assert r1["changed_files"] == 1, "a run from a subfolder must still cover the whole repo"
        assert check(P)["reviewed"], "the check too"
        os.chdir(repo)
        assert check(P)["reviewed"], "the folder it runs from changes nothing"
        for r in r1["reviews"]:
            Path(r["report"]).write_text("F1 [minor] root.py:1: old\nREVIEW COMPLETE\n")
        rows = "correctness-r1-F1\tdeferred\told code\ndesign-r1-F1\trejected\tno caller\n"
        (P / "findings.tsv").write_text(rows)
        assert check(P)["open_findings"] == ["correctness-r1-F1"], "round 1 covers the whole change: nothing to defer"
        Path("root.py").write_text("a = 3\n")
        build("main", 2, P, P / "req.md")
        (P / "report-recheck-r2.md").write_text("F1 [minor] sub/b.py:1: old\nREVIEW COMPLETE\n")
        (P / "findings.tsv").write_text(rows.replace("deferred", "rejected") + "recheck-r2-F1\tdeferred\tuntouched by the fixes\n")
        c = check(P)
        assert c["done"] and c["deferred"] == ["recheck-r2-F1"] and c["counts"]["deferred"] == 1, c
        for name in [".env", "sub/.env.local", "sub/key.pem"]:
            Path(name).write_text("KEY=hunter2\n")
            try:
                build("main", 3, P, P / "req.md")
                raise AssertionError(f"{name} must stop the round")
            except SystemExit as e:
                assert name in str(e) and "hunter2" not in str(e), e
            assert not (P / "tree-3").exists(), "it stops before the snapshot"
            Path(name).unlink()
        Path(".env.example").write_text("KEY=\n")
        Path("sub/key.pem").write_text("public\n")
        (P / "not-secret").write_text("sub/key.pem\n")
        assert build("main", 3, P, P / "req.md")["changed_files"] == 2, "templates and cleared files are reviewed"
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) == 3 and sys.argv[1] == "--check":
        print(json.dumps(check(sys.argv[2]), indent=1))
    elif len(sys.argv) in (5, 6) and sys.argv[5:] in ([], ["--risky"]):
        print(json.dumps(build(*sys.argv[1:5], risky=sys.argv[5:] == ["--risky"]), indent=1))
    else:
        sys.exit(__doc__)
