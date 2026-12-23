# Agent-text audit

Replace agent-facing text with code, types, lints and tests, then measure which of the rest earns its context. **Agent-facing text** is everything tracked in this repo that tells agents what to do or know: `AGENTS.md`, `CLAUDE.md`, editor rules, skills, and the architecture and spec docs. Personal skills and plugins are outside the repo, so leave them alone.

This audit is the development work. Run `scripts/audit_due.py <base> started` from this skill's folder, inside the repo, so no other session starts one too. Once the audit is done, return to `SKILL.md` step 1 with its changes as the scope and the inventory as the requirements. When its pull request is open, run `audit_due.py <base> done <branch>`, adding `untested` if step 3 found no winner, in place of `SKILL.md` step 8.

## 1. Inventory

List every file with its size in bytes, and sort every claim in it:

| Class | What happens to it |
|---|---|
| **Restates** code or types | Delete, once you've seen the code say the same. If they disagree, that's a finding. |
| **Enforceable** by a machine | Becomes a lint, type, compiler check or test; then delete the prose. |
| **Judgment** no machine can make | Candidate to keep, if concise. The ablation decides. |
| **Guardrail** against lasting harm: lost data, leaked secrets, real money, spoiled evidence | Leaves only when a check enforces it. A few runs can't show a rare disaster, so the ablation never decides these. |
| **Record:** decisions, reports, evidence, `docs/wiki/` and the line pointing to it, anything code pins by hash | Keep unchanged. It costs nothing until opened. Take out any instruction that makes agents open it needlessly. |

Keep the table in a file outside the repo. Then health-check `docs/wiki/`, if there is one, by `wiki.md` beside this file: fix pages the code or a newer page contradicts, links and index lines that lead nowhere, pages missing from the index, and duplicates. Leave past logs as they are.

Done when every tracked text file has a size and every claim a class.

## 2. Prune and enforce

1. For each enforceable claim, write the check first, in the tests or lints the repo already runs (and its CI, if it has one). Break the rule in a copy and see the check fail. Then delete the prose.
2. Delete what restates code.
3. Shrink the root instructions to what automated checks can't catch.

Done when the suite and lint pass and every deleted claim is matched to its check or to the code it restated.

## 3. Ablate

Make a folder `T=$(mktemp -d)` outside the repo. `python3 <this skill's folder>/scripts/ablate.py "$T"` runs the whole test from `$T/plan.json`; the top of that script lists the fields. You supply:

- **One or two real tasks** from this repo's tracker or history, the kind its text is meant to help with. A rebuilt past change must be taken out of every condition's code. The prompt is the request as a user would write it, with no hints from the text.
- **Rubric and probes** for each. Probes are stress tests kept in `$T/hidden`: normal use, boundaries, errors, and the project rules the text teaches. Check them against a correct solution first.
- **Three commits**, made in `git worktree add --detach "$T/tree"` so the user's files stay put, all with the same code (step 2's checks included):
  - **A:** the full instructions, docs and skills as they were before this audit
  - **B:** only the domain rules that survived step 2
  - **C:** only the minimal root instructions: no skills, no other docs
- **Setup** that gives each copy its own dependencies. Prove that a copy's tests import the copy's code, not the original repo's.
- **The prune rule:** `min_gain`, 2 unless the user says otherwise. A larger text set is dropped unless its median beats the smaller one's by that many points out of 10.

Before starting, tell the user how many full agent runs it takes (9 per task). Run it in the background. It fixes the plan on its first run, so a new plan means a new folder. Run it again to repeat what failed, leaked or hit the 40% limit.

Then read a few transcripts in `$T/runs` yourself, across all conditions, for leaks the script can't see. Done when `scorecard.json` names a winner. With no winner, keep the text and report why.

## 4. Act on the scorecard

- Delete all text outside the winner, except guardrails and records.
- A mistake seen in two or more runs becomes a test or lint, never new prose.
- Remove the worktree (`git worktree remove`). Keep `$T` until the report is done.

Add this to the report, and to the pull request:

```markdown
## Agent text
Before: N bytes. After: N bytes. Rules now enforced by checks: N. Prune rule: <as fixed before the runs>

| Text | Bytes | Scores per task | Median of 10 | Cost |
|---|---|---|---|---|
| A: full / B: domain / C: minimal | | | | |

Never opened: <files and bytes; root instructions load by themselves, so being unopened says nothing about them>
Helped or hurt: <where more text raised or lowered a score, and why, from the transcripts>
Deleted: <...>. Kept without proof: <guardrails with no check yet>
Limit: three runs on <N> tasks shows what helps those tasks, not every task.
```
