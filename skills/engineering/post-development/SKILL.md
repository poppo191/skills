---
name: post-development
description: Post-development check that takes finished work to a pass before it is merged or its ticket closed. Checks that every requirement is met and every use case is tested, gets independent reviews from fresh reviewer subagents on a strong model, verifies each finding instead of trusting it, fixes every real one, repeats until the verdict is Pass, then opens a pull request, and records the result, a handoff to the next ticket, the work done, decisions and failed approaches in the repo's wiki so later sessions don't repeat them. Also audits agent-facing text (AGENTS.md, skills, docs), replacing it with checks and testing what is worth keeping. Use when development is done and the user asks "is it ready?", "are all requirements met?", "do tests cover everything?", for a final or pre-merge check, for an independent review, or to audit, prune or ablate agent instructions.
---

# Post-development check

You are the **implementer**. Loop: audit, get reviews, verify every finding, fix every real one, check again, until the verdict is **Pass**. The reviewers only supply leads; you own what is true and what changes.

Follow the repo's own rules (`AGENTS.md`, `CLAUDE.md`) on which tests to run and what needs permission. Commits made while building stay as they are; leave what you change from here on uncommitted until step 7.

**After a context compact,** don't start over. Read this branch's file in `docs/wiki/log/`, then the run's folder `$P`, whose path is in `"$(git rev-parse --git-dir)/post-development"`: its packets and reports show which rounds ran, `findings.tsv` what was closed, and `review_packet.py --check "$P"` what is left. Carry on from there. If that folder is missing or its `requirements.md` is for other work, no review of this work has started.

**Write the wiki as you go.** The moment you learn, decide, do or get back something a later session needs, add it to the log, failure page or topic page (`references/wiki.md` in this skill's folder), or update what is there, before acting on it. Never save it up for the end of the run: a compact or a stopped session loses whatever isn't in a file yet.

If the request is itself an **agent-text audit** (instructions, skills or docs cut down, turned into checks or tested), do `references/agent-text-audit.md` first. Otherwise step 8 decides whether one is due.

## Pass

The verdict is **Pass** when all of these hold for the code as it is now:

1. Every requirement is met.
2. Every use case has a real test.
3. All tests pass: the full suite with its opt-in tests switched on, run by `--check` on the final code (step 6), none failed and none skipped, whether or not this change caused it.
4. No lint defects, and no ignore patterns (below).
5. Every finding of every severity is closed: **fixed**, **rejected** (above minor, with a command that was run: step 4) or, from a recheck only, **deferred** (step 6), with evidence. A wording or style preference that changes no behaviour or decision is closed by rejecting it in one line, not by a long fix.
6. The last review round ran on this code, or on this code plus text-only fixes to a round that found no blocker or should-fix, and `review_packet.py --check "$P"` prints `"done": true`.
7. When a `--risky` change holds code, a fresh subagent that didn't write it ran the changed behaviour and reported `VERDICT: PASS` (step 6).

**Lint** means every linter, type checker and format check the repo sets up (config, CI, pre-commit). If it sets up none, use the language's usual linter with its default rules, such as `ruff check` for Python, without adding it to the project.

An **ignore pattern** silences a problem instead of solving it: `noqa`, `type: ignore`, `eslint-disable`, `@ts-ignore`, `nosec`, `pragma: no cover`; a test marked skip, xfail or only; a rule switched off, a path excluded, a baseline or a lowered threshold in config; an error caught and dropped, or a cast to `Any`, just to quiet a tool. Fix the cause properly instead: move a shared fixture to `conftest.py` rather than silencing its import, correct the type rather than casting it. A condition the project needs, such as a database test that runs only when switched on, is not an ignore pattern: switch it on and run it.

For lint and ignore patterns, **every file this change touches must be fully clean**, including problems that were already there, and the rest of the repo no worse than before. Count what's left elsewhere in the report; cleaning it up is separate work. If a tool is simply wrong and no proper fix exists, ask the user.

**Task only.** Only when your brief or the user says so: a real finding that was there before this change, breaks no requirement and puts no money, data or security at risk is `deferred`, not fixed, with evidence that the base already had it (run it there). The same goes for optional refactors. Lint in touched files is still cleaned in full, since `--check` fails on it. List each under **Left open**. Pass `--task-only` to the script in round 1. Without those words, everything below applies in full.

## 1. Pin the scope

- **Base:** the branch this work started from. If the work has its own branch, that's the one it was cut from; otherwise it's the branch checked out now. A base the user names wins. If you can't tell, ask.
- **Change:** default to everything since the work left its base, uncommitted and untracked files included. On the base itself, default to the uncommitted work.
- **Requirements:** whatever this work was based on. Collect every source that exists, not just the first:
  1. **The plan:** the one agreed in this conversation, a plan or handoff file, a `Handoff to` this ticket in `docs/wiki/log/`, or the open work state.
  2. **The GitHub issue** (or Jira, or whichever tracker the repo uses): its body, acceptance criteria and comments, plus its parent and the issues it depends on. Find it from the user's words, the plan, the branch or the commits.
  3. **Other documents the work names:** specs, proposals, decision records, the PR description.
  4. **What the user asked for or corrected** along the way.

  A ticket's own criteria set the scope; a parent spec explains them, but its other tickets' work isn't missing here. When sources disagree, the user's latest decision wins; if you can't tell which that is, ask. With no source at all, infer the requirements and label them **inferred** in the report.

Done when the diff is non-empty and each requirement is listed with its source.

## 2. Audit requirements and tests

Build one table, with a row for every requirement and for every use case it implies: the normal path, each error or refusal, each boundary, and existing behaviour the change could break. Derive the rows from the requirements **before** reading the code, since rows derived from the code can only confirm what was built.

| Use case | Source | Met? | Code | Tested? | Test |
|---|---|---|---|---|---|

- **Met?** `yes`, `no`, or `can't tell`, with the `file:line` that does it. Trace the real path from its entry point: code nothing calls is `no`.
- **Tested?** `yes`, `weak` or `no`, with the test's `file:line`. Ask of each test: *if this behaviour broke, would it fail?* and *if only the internals changed, every observable result the same, would it still pass?* A test that mocks out the behaviour, asserts nothing specific, takes its expected value from the code under test, fails the second question (it is pinned to the implementation), or is skipped in this run is `weak`. Line coverage shows that code ran, not that it was checked, so it can't earn a `yes`.

Run the **fast suite**, the test suite with opt-in tests off (in a repo without them, the whole suite), and record passed, failed and skipped counts. The **full suite**, with opt-in tests such as database tests switched on, runs at the end, inside `--check` (step 6); until then a test skipped only because it is opt-in doesn't make its row `weak`. Run lint over the whole repo, and search the touched files for ignore patterns. In text for agents that this change adds or edits, find each rule a test, lint or type could enforce instead, and each line that only restates the code. Every such line, failure, skip, lint defect and ignore pattern Pass doesn't allow is a finding. Then prove the `yes` answers that matter most (money, data, security, the main path): in a copy of the repo outside the working tree (never `git stash`, `reset` or `checkout` the user's work), break that behaviour on purpose and run its tests. If they still pass, the row is `weak`. Make the copy in the same command as the break, so that a failed step stops the rest instead of running it in the real repo: `C=$(mktemp -d "${TMPDIR:-/tmp}/br.XXXXXX") && cp -R . "$C" && cd "$C" || exit 1`. Run no git there: a copied worktree still points at the real repo.

**Long test runs:** run a suite that may take over 5 minutes in the background (Bash `run_in_background: true` in Claude Code), its output sent to a log in a temp folder outside the repo, and `timeout` set above its expected length (the default stops it at 30 minutes, the maximum is 2 hours). Tell the user once that it is running, then wait to be woken when it ends: no monitor, polling or status in between, since each one costs a turn over your whole context. Then read the end of the log and report the final counts. If your client can't run it in the background, run it in the foreground with a `timeout` long enough.

Every row that isn't `yes` and `yes` becomes a finding. Done when every row has both answers with evidence.

**Check the wiki** now, so the reviews cover its pages: follow `references/wiki.md`. What you wrote as you went should be there; add what is missing, so that this branch's log has each requirement from step 1 (what, why, when), what was done, what was decided and what each subagent returned, file what stays true after this work on its topic page, give each failed approach its page, correct the topic pages this work changed, and update the index and the pointer. Look in this conversation, every subagent's reply in it, the log and pages started while building, any handoff file, and the issue's comments. Delete entries that don't qualify.

## 3. Get the reviews from reviewer subagents

The reviewers are fresh subagents started with your client's Agent or subagent tool; in Claude Code, as `subagent_type: read-only-reviewer`. That agent has only Read, Grep, Glob and Write, and its brief lets it write only its own report, so it doesn't change the repo, and it starts with about a quarter of a general agent's context, so it costs far less per turn. Installed as a plugin it is `pop-skills:read-only-reviewer`. If neither is available, use `general-purpose`, and tell the user that it can edit files and that copying `agents/read-only-reviewer.md` from this skill's folder to `~/.claude/agents/` fixes that. In another client, use its own subagent type, one that can't edit files if it has one. Use only your client's own subagents: no other agent CLIs or Orca workers. Every reviewer runs on a **strong model**, however small the one this session runs on, and you set it on each call. A model the user or your brief named for reviews wins. Otherwise use the newest Opus wherever your client offers it, whichever client that is (`opus` in Claude Code, which the script prints; `claude-agent/opus` in OpenCode). With no Opus, use the most capable model your client offers, never its small, fast or free tier. If there is no such model, or your client can't set a subagent's model and this session's own isn't a strong one, the reviews didn't run. Name the reviewers' model in the report. Don't use the `advisor` tool as a reviewer: it sees your whole conversation, findings included, so its review isn't independent.

Run the reviews on every change, however small, and even when your own audit found everything. Pass needs a review round on the final code (Pass, item 6), and your own checking is not that review: you built the work, and a fresh reader finds what you can't. If the reviews didn't run, the verdict is **Not passed**.

1. **Write the requirements** as written, with their sources, to `$P/requirements.md`, with `$P` a new temp folder outside the repo (`P=$(mktemp -d "${TMPDIR:-/tmp}/pd.XXXXXX") || exit 1`), kept for the whole run. Shell variables don't carry over between commands, so write the folder's full path into every later command; never save it to a shared file such as `/tmp/pd`, which another session running this skill would overwrite. Save it once where only this worktree looks, for after a compact: `echo "$P" > "$(git rev-parse --git-dir)/post-development"`. Leave out your findings, suspicions and earlier rounds: a reviewer told what you think tends to agree. Write `$P/checks`, one shell command per line, each run from the repo's root and exiting non-zero on failure: the full suite with its opt-in tests switched on, and lint over the touched files. These are the repo's own commands, as CI or its rules give them; never narrow one, or add `|| true`, to get a pass. Record file hashes, from the repo's root folder: `git ls-files -coz --exclude-standard | xargs -0 shasum > "$P/before" 2>&1`
2. **Build the packets:** `python3 <this skill's folder>/scripts/review_packet.py <base> <round> "$P" "$P/requirements.md"`, with round 1, 2, 3 and so on. Add `--risky` when the change touches money, data integrity, security, concurrency or a schema migration, where a missed bug costs most, or when its plan or your brief says it is risky. Decide it once, in round 1, from the whole change: the script keeps it for later rounds. It snapshots the work, untracked files included, takes the diff (round 1: the whole change; later rounds: only the fixes since the last round), picks the reviews from its size, writes one packet per review (the brief, the requirements and the diff), and prints the reviewers' `effort`: this session's level, one step higher when the change is big or `--risky`. Don't write or edit packets yourself: the script keeps them exact and free of your own view. If it stops with an error, fix the cause and run it again; if it names files that may hold secrets, don't open them, ask the user.
3. **Start one reviewer per packet** the script lists, all in one message so they run in parallel, each with the prompt "Read `<packet>` and do what it says." and its `effort` set to exactly what the script printed, where your client takes one. Change nothing while they work, the wiki included (write what comes back after the next snapshot, or step 4 takes your entry for another session's edit), and tell the user which reviews are running and what each checks.
4. **Snapshot again** to `$P/after` and `diff` it with `$P/before`. If files changed and it wasn't your test run's caches, a reviewer or another session is editing this repo: ask the user before fixing anything.

Each reviewer writes its own report to the `report` path the script listed (`packet-design-r1.md` gives `report-design-r1.md`) and replies "saved". Read the reports from `$P`; never write, edit or summarise a report file yourself: the check in step 6 reads them as the reviewers wrote them. A review **failed** if its subagent errored or its report file is missing or doesn't end with `REVIEW COMPLETE`. Failed is different from finding nothing: rerun that review once with a new subagent, and report it.

If the session has an `advisor` tool, call it once after the last round, when you believe Pass holds, as a final check on the verdict. Treat what it raises like any other finding (step 4).

The script holds the brief and the four focuses: **requirements** (missed or built wrongly, and bugs), **tests** (untested use cases, boundaries, errors), **safety** (security, data loss, project rules, silenced problems, needless complexity) and **architecture** (fit with this repo's own layers, decision records, glossary and existing helpers).

## 4. Verify each finding first

Reviewers are often confidently wrong, and a fix for a problem that isn't there adds a real one. So change no code for a finding until you have checked it yourself:

- **Real:** it needs fixing, whatever its severity and even if it was there before this change. You made it happen, with a test that fails because of it or a command showing the wrong result. For something that can't be run, such as a broken project rule or needless complexity, you found the rule or traced the code.
- **Rejected:** the code or the requirement shows it's wrong, or it needs input that no caller can send and no requirement or project rule covers. Note the evidence. For a blocker, a should-fix or your own finding, that evidence is a run: put the command through `python3 <this skill's folder>/scripts/review_packet.py --prove "$P" <id> '<command>'`, which saves it and its output, read the output, and note what it shows. A reviewer's minor finding needs only the reason. A claim above minor that nothing can run, such as wording, a project rule or needless complexity, is `rejected-no-run`, with the rule or the lines; the report names each one. Wanting to avoid another review round is not evidence: a real finding raised in the last round gets fixed, and then reviewed in one more round.

Severity, confident wording, and several reviewers agreeing are not evidence. "Can't decide" is not an outcome: dig until it's one of the two, or it's a question for the user.

Record every reviewer finding in `$P/findings.tsv`, one line each: its id (the report name and its number, such as `design-r1-F2`), a tab, `fixed`, `fixed-no-test`, `rejected`, `rejected-no-run` or `deferred` (step 6), a tab, and the evidence. A `rejected` line without its `--prove` file counts as open, unless the report marks the finding minor. A `fixed` line must name, in backticks, a test you added or edited after that finding's review round, which fails without the fix (`` `test_refund_twice` ``); the check looks for it among the test changes since that round, and every test the line names must be there. A finding without a line, a line without evidence, or a `fixed` line naming no such test counts as open. Use `fixed-no-test` only for a fix no test can show, such as wording, a doc, deleting a duplicate or dead test or code, or reshaping a test without changing what it catches (a rename, a merge, `subTest`): naming a test that would pass without the fix doesn't prove it; the check lists these as `untested_fixes`, and the report names each one. Record your own audit's findings and the user's review points too, under any id (such as `user-1`): the check counts every line, and closes them by the same rules. When a later round repeats a rejected finding without new evidence, it stays rejected.

`$P` is a temp folder that can vanish, so the log keeps step with it: as soon as you have read a round's reports, append a `review` entry for each to this branch's log, one with no findings too, titled `Round <n>, <review>` (`--check` looks for it), and add each finding's decision and reason to it the moment you make it.

Done when every finding is real, rejected or deferred.

## 5. Fix all, and verify each fix

Fix every real finding (apart from what **Task only** defers): blocker, should-fix and minor alike. Severity sets the order, never whether. "Minor", "nice to have" and "later" are not reasons to leave one. For each, worst first:

1. Have a test that fails because of it (from step 4, or write it now). For a missing test on code that already works, write the test and prove it by breaking the code in a copy.
2. Fix the cause with the smallest change. Make the code meet the test and the requirement; leave the bar where it is, so no ignore patterns, no deleting or loosening tests, and no editing requirements.
3. See that test pass.

If a finding or a failed fix taught something a later session could repeat, write it in the wiki right then, before the next attempt. Then run the fast suite and lint again. Done when every real finding has a fix and its proof.

## 6. Go round again

If this round changed anything, go back to step 2 for the rows the fixes touch (rerun a deliberate break only if the code it breaks, or its test, changed), then run step 3 with new reviewer subagents, never ones from an earlier round: fixes cause bugs too. Stop when **Pass** holds, which the script decides, not you: run `python3 <this skill's folder>/scripts/review_packet.py --check "$P"`. Until it prints `"done": true`, close each `open_findings` item (steps 4 and 5), log each of `unlogged_reviews` (step 4), correct the heading time of each of `future_log_entries` from `date`, rerun any review whose report is missing, and if `"reviewed": false`, run step 3 as round `next_round`. Any code change after a review started, even one test line, needs another round on the changed code before you can say Pass; the script waives the round only for text-only fixes after a round with no blocker or should-fix finding, and says so in `no_round_needed`. That round is yours to run, not a question for the user: start it rather than stopping to ask.

**Stop rule.** After round 3, the only round you start without asking is one that checks code fixes for minor findings. A recheck judges only whether the fixes work and whether they broke something, so it should come back with `NO FINDINGS`. If round 3 or a later one still finds a blocker or should-fix, ask the user (below). If it finds only minor items, close them and run `--check`: a code fix needs one more round, a text fix or a rejection doesn't. Before you fix a recheck finding, ask whether it is about text the fixes touched. A finding on untouched text or code is a new topic. Verify it as in step 4: reject it if it's wrong; if it's real, record it as `deferred` with the evidence and list it under **Left open**, so a known problem is never logged as a false one. Fix it now instead if it breaks a requirement or puts money, data or security at risk.

When you fix a finding by adding a rule or a clause to a document, keep it to one line. Each clause you add is new text for the next reviewer to question, and the loop that follows is what this rule prevents.

**The gate runs the commands.** Once the reviews and findings are closed, `--check` itself runs `$P/checks` on this final code and prints `checks` and `verification`. Start it in the background if the suite is long (step 2). It skips them when `"code_changed": false` (the change is docs or text only). `"checks": "failed"` is a finding like any other: read `$P/check-<n>.log`, fix it (step 5) and run the round the fix needs. Read those logs when they pass too: an exit status doesn't show a skipped test.

**Independent run**, for a `--risky` change only (otherwise `verification` is `not needed`). When `checks` is `passed`, run `python3 <this skill's folder>/scripts/review_packet.py --verify "$P"`, then start one new `general-purpose` subagent (in another client, one that can run commands), on the reviewers' model, with the prompt "Read `<brief>` and do what it says." and nothing of your own added. Never write or edit its report, and remove the copy when it is done. `VERDICT: FAIL` is a finding: record it in `findings.tsv` as `verify-1`, check it as in step 4, fix a real one and run `--verify` again with a new subagent after the round the fix needs. Rejecting it doesn't clear the verdict, and neither does narrowing a requirement or a plan assumption to fit the code, which needs the user's yes even if they said not to ask: if you can prove it wrong, or the verdict is `INCONCLUSIVE` (it couldn't run the change), ask the user; until then the verdict is **Not passed**. Then run `--check` again.

Pause and ask the user only when you can't get to Pass alone: a requirement is unclear or contradicts another, a fix or a test needs permission, something this machine can't run, or breaking a project rule, or the same problem has survived three attempts. Fix everything else first, then ask it all at once. The verdict until then is **Not passed**.

## 7. Record the result, hand off and open the pull request

On **Pass** only, and unless the user said not to. This skill is the user's request to commit, push and open the pull request, which satisfies a repo rule like "commit only when asked". Merging it and closing issues stay theirs.

1. **Branch:** if you're on the base, `git switch -c <short name for the work>`; otherwise keep the work's own branch.
2. **Write the result and the handoff** at the end of this branch's log, following **Result and handoff** in `references/wiki.md`, in place of any an earlier run left there. Check that every review of every round has its `review` entry, and add a missing one from `$P`. `--check` ignores edits to `docs/wiki/log/` after a review, so this needs no new round; tick the last step and date its requirements; change nothing else in the log now. Post neither on the issue, the next ticket or the pull request.
3. **Commit** this work's files, the wiki's included, by name, in the repo's commit style, with no `Co-Authored-By` trailer or "Generated with" line, even if your default instructions add one. Anything else in the tree or already staged stays out of it. Reviewers saw only part of this branch's log, so read its diff first: no secret, private data or local path. If a hook refuses, fix the cause.
4. **Check** that `git log origin/<base>..HEAD` and its diff hold only this work. If the base has other unpushed commits, or isn't on the remote, ask.
5. **Push** the branch and run `gh pr create --base <base>` (or the host's equivalent), with a body from the `pr` skill if there is one, naming the log file. The title and body carry no co-author or "Generated with" line either, and refer to the issue as `For #<number>`: `Closes` or `Fixes` would close it on merge. If the branch already has an open pull request, push to that and update its body.

   The body also tells whoever merges it what to look at. Put the impact in its merge danger section if the `pr` skill gave it one, and add the focus list after it:

   ```markdown
   **Impact:** <who or what it affects once merged: users, callers (`path:line`), stored data; what changes for them; what happens if it is wrong; whether it can be undone, and how>

   ## Review focus
   1. `path:start-end` `<function>`: <what changed there, what could go wrong and who it would hit, and the question to answer>

   **Can skim:** <the parts that are mechanical or fully tested>
   **Not covered by a test:** <what, or "nothing known">
   ```

   Find the impact by searching the code for what uses the changed parts, and say what you couldn't check. List at most five places, riskiest first, with line numbers as they are in the pushed commit, or in the base for deleted lines. If nothing in it is risky, say so in one line instead of filling the list.

Done when the pull request is open against the base with its impact and review focus, and its branch's log holds the result, with the handoff or the reason there is none in the report. If the commit, push or pull request can't be done, the verdict is still Pass: report the exact error.

## 8. Start the agent-text audit, if due

After a Pass, and unless the user said not to, run `python3 <this skill's folder>/scripts/audit_due.py <base>` in the repo and do as it says; whether to audit is its decision, not yours. If `run` is true, start the audit as a background subagent in its own git worktree, so this work isn't held up: the Agent tool with `subagent_type: general-purpose`, `isolation: "worktree"`, `run_in_background: true`, and this prompt:

    Do the agent-text audit of this repo. The post-development skill started it, not the user, so log it that way. Follow <this skill's folder>/references/agent-text-audit.md, then <this skill's folder>/SKILL.md for its review loop and pull request. Base: <base>. First run `git fetch origin <base> && git switch -c agent-text-audit origin/<base>` in your worktree, so the audit starts from the base, not from this work. End with the verdict and the pull request link.

Once it has started, run `audit_due.py <base> started`. It runs inside this session, so tell the user that ending the session stops it. When it finishes, give the user its verdict and pull request link, then remove its worktree (the path in the finish notice) with `git worktree remove <path>`, but only if `git -C <path> status --short` prints nothing and `git -C <path> log @{u}..` shows no unpushed commits; otherwise leave it and tell the user its path.

## 9. Report

Run `review_packet.py --check "$P"` first. If it doesn't print `"done": true`, the work isn't finished: go back to step 6, or, if you're blocked, the verdict is **Not passed** and the report says why.

Keep it short, in plain words, and leave out sections with nothing to say. The report always ends with the `## Gate` section: `cat "$P/gate.md"` after the last `--check` and copy what it prints, every character, however short the rest is. The user checks your claims against it, so never summarise, merge or reword its rows.

```markdown
# <Work>: Pass / Not passed
<one or two sentences: rounds taken and what was fixed, uncounted: the table has the counts>

**Pull request:** <link>, into <base>
**Result and handoff:** `docs/wiki/log/<branch>.md`, handed off to <the next ticket, or why none>
**Impact:** <the pull request's impact, in one or two sentences>
**Review focus:** <the pull request's list, or that nothing in it is risky; written here in full if there is no pull request>
**Needs you:** <each question or blocker>

| Check | Result |
|---|---|
| Requirements met | X of Y, from <the sources: plan, issue numbers, documents> |
| Use cases tested | X of Y |
| Test suite | fast suite: passed / failed / skipped on the final code; full suite (from `$P/check-<n>.log`): passed / failed / skipped on the final code, or skipped because `code_changed` was false |
| Deliberate breaks | N of N caught: N on the final code, N before later fixes |
| Lint | N defects in touched files; N left elsewhere, not from this work |
| Ignore patterns | N in touched files; N left elsewhere, not from this work |
| Agent-text audit | Started as a background subagent in its own worktree, or not run; with the script's reason either way |

## Fixed
<table: problem, file:line, fix, proof (the test), raised by (your audit, a review by name, or the advisor)>

## Wiki
<one line each: the page or log added or changed, and what it now says. On Not passed they are uncommitted: say so>

## Rejected
<one line each: the claim, who made it, why it's wrong>

## Left open
<one line each: the deferred finding, file:line, and why it can wait>

## Reviewers
| Checked | Result |
|---|---|
<every round: which reviews ran, and the advisor if it ran>

<$P/gate.md, copied exactly>
```
