# The repo's wiki

`docs/wiki/` holds what the code can't show, so a later session, or this one after its context is compacted, doesn't work it out or build it again. Agents write it; the code, issues, pull requests and commits are its sources. If the repo already has its own place for one of these, use that and link it from the index.

Adapted for code repos from Andrej Karpathy's [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).

| File | Holds |
|---|---|
| `index.md` | One line per page, grouped by topic: a link and what a reader learns there. Read first. Logs are not listed, so parallel branches don't conflict. |
| `<topic>.md` | Decisions and why, domain facts, how parts connect. Not what the code already says: that goes stale. |
| `failures/<what-fails>.md` | An approach that failed here. The file name alone tells a reader whether to open it. |
| `log/<branch>.md` | What was done on one piece of work, `/` in the branch name written as `-`. One file per branch. On the base branch, use the name the work's branch will get. |

Everywhere: only what you saw in the code, a source or a run, with that source named. No secrets, private data or paths on this machine. Update the page that covers a subject instead of adding another. When something new contradicts a page, correct the page and give the evidence. Nothing worth a page, no page.

## Log

```markdown
# <The work, with its issue>
**Goal:** <one sentence>
- [x] <step>: <what now exists, as `path`: `name`, and the test that shows it>
- [ ] <step not done yet>
**Decided:** <each choice a later session might reopen, and why>
**Searched or measured:** <what was looked up or run and the answer, so nobody repeats it>
```

Tick a step in the same commit as its code. Leave out empty lines, review findings and the verdict: reviewers read this file and must judge for themselves.

## Failure

One file for each approach that cost a wrong attempt and that a later session could plausibly repeat. A slip that a test, lint or type now catches everywhere it could recur needs none.

```markdown
# <What fails, in one line>
- **Tried:** <the approach, and why it looked right>
- **What happened:** <the error, number or wrong result>
- **Cause:** <why; or "not known", with what was ruled out>
- **Do instead:** <what worked, or "nothing yet">
- **Applies when:** <the conditions it fails under. Name a case where it would work only if you ran it there; a guess sends the next session back into the failure>
- **Evidence:** <date, issue, test or commit>
```

## Pointer

The root agent instructions (`AGENTS.md`, or `CLAUDE.md` without one, created if there is neither) need this line, since they are what an agent still has after a compact. Add it if it's missing, in place of any line about `docs/lessons/`:

> Before starting work, choosing an approach or debugging, and again after a context compact, read `docs/wiki/index.md`, the pages and `docs/wiki/failures/` entries that match, and this branch's file in `docs/wiki/log/`. Don't redo what it ticks as done; check the code and carry on from the first open step.

## Moving from `docs/lessons/`

If the repo has `docs/lessons/`, `git mv` its files to `docs/wiki/failures/`, list them in the index and fix the links to them.
