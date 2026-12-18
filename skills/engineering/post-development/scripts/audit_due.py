#!/usr/bin/env python3
"""Decide whether this repo's agent-text audit is due. Run inside the repo:

  audit_due.py <base>                           prints {"run": true or false, "reason": ...}
  audit_due.py <base> started                   an audit has begun
  audit_due.py <base> done <branch> [untested]  its pull request is open; untested if no winner

Measures the text on origin/<base>, so unmerged work never counts. Remembers the last
audit in this clone's .git folder. --selftest checks the rules.
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MIN_BYTES = 8000    # less text than this costs too little to be worth testing
GROWTH = 1.2        # test again once it is 20% larger than the last audit left it
START_LEFT = 70     # % of Claude's 5-hour limit, so the runs don't stop halfway
DAY = 86400
INSTRUCTIONS = re.compile(
    r"(^|/)((AGENTS|CLAUDE|GEMINI|SKILL)\.md|\.cursorrules|copilot-instructions\.md)$"
    r"|(^|/)\.(cursor|claude|agents|codex)/.*\.mdc?$|^docs/agents/")


class NoOrigin(Exception):
    """origin can't be fetched, so the text on it can't be measured."""


def out(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=60).stdout


def fetch(ref):
    try:
        out("git", "fetch", "-q", "origin", ref)
    except subprocess.CalledProcessError:
        raise NoOrigin(f"could not fetch origin/{ref} (no origin remote, or it can't be reached), "
                       "so the merged agent text can't be measured") from None


def decide(size, state, pr, room, now):
    if size < MIN_BYTES:
        return False, f"only {size:,} bytes of agent instructions"
    if now - state.get("started", 0) < DAY:
        return False, "an audit is already under way"
    if pr == "OPEN":
        return False, "the last audit's pull request is still open"
    if pr == "UNKNOWN":
        return False, "could not read the state of the last audit's pull request"
    why = "never audited" if "after" not in state else "the last audit did not finish its test"
    # A pull request closed unmerged is the user's answer, so measure from what they kept.
    if state.get("tested") or pr == "CLOSED":
        last = state["before"] if pr == "CLOSED" else state["after"]
        why = f"agent instructions went from {last:,} to {size:,} bytes since the last audit"
        if size < last * GROWTH:
            return False, f"{why}, under 20% growth"
    if not room:
        return False, f"due ({why}), but Claude's limit is too low: left for the next run"
    return True, why


def text_size(base):
    fetch(base)
    rows = (line.split(None, 4) for line in out("git", "ls-tree", "-r", "-l", f"origin/{base}").splitlines())
    return sum(int(r[3]) for r in rows if INSTRUCTIONS.search(r[4]))


def pr_state(branch):
    if not branch:
        return None
    try:
        return json.loads(out("gh", "pr", "view", branch, "--json", "state"))["state"]
    except Exception:
        return "UNKNOWN"


def claude_room():
    workers = json.loads(out(sys.executable, str(Path(__file__).with_name("check_workers.py"))))["workers"]
    claude = next(w for w in workers if w["worker"] == "claude")
    return claude["use"] and claude["left_percent"]["5h"] >= START_LEFT


def main(base, action=None, branch=None, untested=None):
    common = Path(out("git", "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    file = common / "agent-text-audit.json"
    state = json.loads(file.read_text()) if file.exists() else {}
    if action == "started":
        state |= {"started": time.time(), "size_at_start": text_size(base)}
    elif action == "done":
        fetch(branch)
        state = {"before": state.get("size_at_start") or text_size(base), "after": text_size(branch),
                 "branch": branch, "tested": untested is None}
    else:
        try:
            size = text_size(base)
        except NoOrigin as e:
            return print(json.dumps({"run": False, "reason": str(e)}))
        pr = pr_state(state.get("branch"))
        # The limit check is slow, so only when everything else says yes.
        run, reason = decide(size, state, pr, True, time.time())
        if run:
            run, reason = decide(size, state, pr, claude_room(), time.time())
        return print(json.dumps({"run": run, "reason": reason}))
    file.write_text(json.dumps(state))


def selftest():
    def run(size, state=None, pr=None, room=True):
        return decide(size, state or {}, pr, room, 10 * DAY)[0]
    last = {"before": 30000, "after": 10000, "branch": "b", "tested": True}
    assert run(30000) and not run(7999) and not run(30000, room=False)
    assert not run(30000, {"started": 9.5 * DAY}) and run(30000, {"started": 8 * DAY})
    assert not run(30000, last, "OPEN") and not run(30000, last, "UNKNOWN")
    assert not run(11999, last, "MERGED") and run(12000, last, "MERGED")
    assert not run(30000, last, "CLOSED") and run(36000, last, "CLOSED")
    assert run(10000, last | {"tested": False}, "MERGED")
    assert not run(30000, last | {"started": 9.5 * DAY}, "MERGED")
    yes = ["AGENTS.md", "a/CLAUDE.md", ".claude/skills/x/SKILL.md", ".cursor/rules/x.mdc", "docs/agents/x.md"]
    assert all(INSTRUCTIONS.search(p) for p in yes)
    assert not any(INSTRUCTIONS.search(p) for p in ["README.md", "docs/research/report.md", "src/agents/x.md"])
    with tempfile.TemporaryDirectory() as d:
        here = os.getcwd()
        os.chdir(d)
        try:
            out("git", "init", "-qb", "main")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                main("main")
            got = json.loads(buf.getvalue())
            assert got["run"] is False and "origin" in got["reason"], got
        finally:
            os.chdir(here)
    print("ok")


if __name__ == "__main__":
    try:
        selftest() if sys.argv[1:] == ["--selftest"] else main(*sys.argv[1:])
    except NoOrigin as e:
        sys.exit(str(e))
