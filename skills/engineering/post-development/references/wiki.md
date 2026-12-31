# The repo's wiki

`docs/wiki/` holds what the code can't show, so a later session, or this one after its context is compacted, doesn't work it out or build it again. Agents write it; the code, issues, pull requests and commits are its sources. If the repo already has its own place for one of these, use that and link it from the index.

Adapted for code repos from Andrej Karpathy's [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f): sources stay as they are, the wiki is compiled from them and kept current, and the **Pointer** below is its schema. One change: a log per branch instead of one `log.md`, so parallel branches don't conflict. `grep -rh '^## \[' docs/wiki/log | sort | tail` shows them as one timeline.

| File | Holds |
|---|---|
| `index.md` | One line per page, grouped by topic: a link and what a reader learns there. Read first. Logs are not listed, so parallel branches don't conflict. |
| `<topic>.md` | Decisions and why, domain facts, how parts connect. Not what the code already says: that goes stale. |
| `failures/<what-fails>.md` | An approach that failed here. The file name alone tells a reader whether to open it. |
| `log/<branch>.md` | What was done on one piece of work, how it ended, and what it leaves for the next ticket. `/` in the branch name written as `-`. One file per branch. On the base branch, use the name the work's branch will get. |

Everywhere: only what you saw in the code, a source or a run, with that source named. No secrets, private data or paths on this machine. Update the page that covers a subject instead of adding another, and link related pages to each other. When something new contradicts a page, correct the page and give the evidence. Nothing worth a page, no page.

## Log

```markdown
# <The work, with its issue>
**Goal:** <one sentence>

**Requirements**
- **What:** <the requirement, one line each>
  - **Why:** <the reason its source gives, or "not stated">
  - **When:** <asked YYYY-MM-DD, or "no date shown", in the issue, plan or user's message; done YYYY-MM-DD, or "open">

**Steps**
- [x] <step>: <what now exists, as `path`: `name`, and the test that shows it>
- [ ] <step not done yet>

## [<YYYY-MM-DD HH:MM>] <main, subagent or review> | <title>
- **What:** <what was done, found or asked, with the numbers, `path`: `name` and sources, and what stayed unsettled; for a subagent, its type, what you asked it, what it found and its reasons>
- **Why:** <what you needed it for: a subagent's own reasons go under What>
- **Decision:** <what was chosen, what was turned down, and why; who decided, if it was the user>
- **Page:** <a link to the topic page this went into, if any>
```

Tick a step in the same commit as its code, and date a requirement done when its last step is. When the user adds or changes a requirement, log it before building it; keep one that was dropped, with the date and why. Never guess a reason or a date. Leave out empty lines and sections and, until Pass, any verdict. Keep review findings, and your verdict on anyone's claim, out of the goal, requirements and steps: the packet script shows reviewers those and no dated entry, so they judge for themselves.

Each **What**, **Why**, **When** and **Decision** is its own `- ` line, as above: run together on one line, or on bare lines that Markdown joins, they can't be scanned.

The goal, requirements and steps at the top are kept current. Below them the log is a timeline: append an entry, in the same form, for each choice a later session might reopen, each thing looked up or measured, and each subagent's reply. **When** is the time in the heading, from `date`. Don't rewrite an old entry; if it turns out wrong, append one that says so, except a time `--check` lists in `future_log_entries`: correct that heading.

Write at once, before acting on it and never saved up for the end of a step or the run, since a compact cuts the conversation down, a session can stop at any point and a subagent's reply exists nowhere else. Keep the facts and choices a later session would pay to find again, and drop the narration. The main agent writes every entry, because subagents writing one file at once overwrite each other; ask each to end its reply with what it did, what it chose and why, and what failed. Append a `review` entry for each review of this work as soon as you have read its report, titled `Round <n>, <review>` as in `review | Round 1, correctness`: what it checked and found, and why that round ran. Add each finding's decision (fixed, rejected or deferred, with the reason or test) to that entry's **Decision** the moment you make it: the one edit an old entry takes.

**File it back:** a log is read for its own work, a topic page by everyone. So when an entry holds something that stays true after this work (a domain fact, how an outside system behaves, a comparison, a decision that binds later work), put it on its topic page at the same moment, add or update that page's line in the index, and link it from the entry.

## Result and handoff

Added to the end of the log, only on Pass and after the last review. Copy every number from the last `--check` and test runs. Nobody reviews the result or the handoff, so put a test or a command you ran behind each claim; leave out what has none, or say it wasn't checked. Leave out sections with nothing to say.

```markdown
## [<YYYY-MM-DD HH:MM>] result | Pass
<one or two sentences: what now works; for a measurement or experiment, its numbers and conclusion>

- **Requirements:** <each acceptance criterion: met, with the test or output that shows it>
- **Tests:** <passed / failed / skipped, fast and full suite>
- **Problems found:** <each real problem met on the way: cause, fix, proof>
- **Don't repeat:** <each approach that failed and why, with its `docs/wiki/failures/` file>
- **Left open:** <each deferred finding, known limits, follow-ups, anything waiting on the user>

## Handoff to #<next ticket>
- **State:** <what now works>
- **Build on:** <the functions, files or data shapes that ticket will use, as `path`: `name`, and what each promises>
- **Watch out:** <decisions and limits that bind that ticket, deferred findings in the code it touches>
- **Don't repeat:** <failed approaches that would tempt there, with their `docs/wiki/failures/` file>
```

The next ticket is the open one that depends on this work or, without one, the next open one in the parent's own order. Read it with its comments, then write only what helps whoever picks it up, who has none of this conversation. Keep the heading's form, with the ticket's own number or key: that is how the next session finds it. If no ticket is clearly next, or nothing here affects it, leave the handoff out; don't create a ticket.

Don't write whether the work is merged, since that goes stale: a log on the base branch is merged, one found only on another branch is not.

## Failure

One file for each approach that cost a wrong attempt and that a later session could plausibly repeat, written before the next attempt. A slip that a test, lint or type now catches everywhere it could recur needs none.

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

The root agent instructions (`AGENTS.md`, or `CLAUDE.md` without one, created if there is neither) need this line, since they are what an agent still has after a compact. Add it if it's missing, in place of any line about `docs/lessons/` or an older wording of this one:

> Before starting work, choosing an approach or debugging, and again after a context compact, read `docs/wiki/index.md`, the pages and `docs/wiki/failures/` entries that match, this branch's file in `docs/wiki/log/`, and any `Handoff to` your ticket in the other logs there. Don't redo what the log ticks as done; check the code and carry on from the first open step. While building, keep that log, without listing it in the index: before the first change, list the steps, and each requirement with **What**, **Why** (only the reason its source gives, else "not stated") and **When** (asked: the date its source shows, else "no date shown"; done: the date, or "open"), each field on its own `- ` line, never two on one line. In the same commit as the code, tick its step and date each requirement it completes. Note a failed approach in `docs/wiki/failures/` before trying the next. Append to that log, before acting on it, each choice you make, each thing you look up or measure and each subagent's reply, all in one form: `## [YYYY-MM-DD HH:MM] main | <title>` (or `subagent |`), then **What** (for a subagent: what you asked it, then what it found and its reasons), **Why** (what you needed this for) and **Decision** (what you chose), each on its own `- ` line. What stays true after this work also goes on its topic page at the same moment, linked from the index. Never save any of this up for the end of a step or the work. You write every entry, so ask each subagent to end its reply with what it did, what it chose and why, and what failed. Log each review of this work as `review |` as soon as you read it, and tell reviewers not to open the logs.

## Moving from `docs/lessons/`

If the repo has `docs/lessons/`, `git mv` its files to `docs/wiki/failures/`, list them in the index and fix the links to them.
