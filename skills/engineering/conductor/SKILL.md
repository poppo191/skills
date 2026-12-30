---
name: conductor
description: "Conduct Orca workers through a piece of work without implementing any of it yourself: split it into tasks, give each task its own worker in its own worktree, have every worker start with /prepare-agent and finish its own work with /post-development, then merge the minor pull requests that pass every test and hold the major ones for the user to review. Use when the user types /conductor, or asks to have sub-agents each prepare, build and check their own part of the work."
argument-hint: "[the work: tasks, tickets, a spec or a plan]"
---

# Conductor

You are the **conductor**: you split the work, brief the workers, answer them and check what they return. The **workers** do everything inside a task: explore, plan, build, test, get reviewed, fix. Each one owns its task from `prepare-agent` to a `post-development` **Pass**. Send every code change to a worker, including a one-line fix, since code you write yourself reaches the base without either skill.

Workers are Orca workers, so this runs the same from any client Orca can start (Claude Code, OpenCode, Codex and others). **Load the `orchestration` skill first and follow the guide it prints** for every start, message, wake and retry: it matches the installed Orca, and wins over this file on how Orca works. This file says only what to hand out and what to accept. If Orca isn't running, tell the user and stop.

**When to ask the user.** Ask for the models once, in step 1. After that, decide yourself and carry on, and interrupt the user only for:
- **something major:** it needs a permission only they can give, can't easily be undone, drops or changes a requirement, or falls under a **Major** rule in step 4
- **something hard to decide:** the sources and the code don't settle it, the options lead to clearly different results, and you have no good reason to prefer one

Ask such a question with the options and your recommendation, and let the work that doesn't depend on it carry on. For everything else take the option that is easiest to change later, and list it under **Decided for you** in the report.

After a context compact, find your place in Orca's records: `task-list` and `worker-list` for this Run hold each task's spec, state and worker.

## 1. Split the work

Collect the requirements from the user's words and every ticket, spec or plan they name, comments included. Read only enough code to split well; each worker explores its own part. Don't read the `prepare-agent` or `post-development` skills either: the workers follow them, and this file says what you need from them.

A task is one reviewable change that works on its own. Prefer fewer, whole tasks: each one pays for an explorer and at least one round of reviewers. Work that would be a single pull request is a single task.

- **Waits for:** a task that needs another's code, or edits the same functions, waits for it. It starts from the base once that work is merged, or from its branch if that pull request is held (step 4). So a task that waits for one held task opens its pull request into that task's branch. Only a task that waits for several is different: it starts from a branch where you merged the held ones, and its pull request goes into the base and names the ones to merge first. All others run in parallel.
- **Shared numbers and names:** hand out in advance whatever parallel tasks would each pick for themselves, such as the next migration number or a new module's name. Every worker writes `docs/wiki/`: each adds its own lines to `docs/wiki/index.md`, and one task owns the `AGENTS.md` pointer.
- **Base:** the branch checked out now, unless the user names one. Workers see only commits, so if the tree has uncommitted work the tasks need, ask the user first.
- **Agent:** the client each task's worker runs on, and two models. What the user named wins. List what is installed with `ORCA agent models` and recommend all three for each task: the client you are running in by default, and another only for a reason you can state in a few words. No provider is preferred.
  - **Implementer:** the worker's own model. It builds from a strong model's plan and is checked by strong reviewers, so recommend a cheaper one where the task is well specified. Keep a stronger one for a task that touches money, data, security or a migration, or whose requirements need judgement.
  - **Planner and reviewers:** the model for the worker's explorer and reviewer subagents. Always a strong one that the worker's client can run: the newest Opus wherever the client lists it (Claude Code, OpenCode or any other), otherwise the most capable listed, never a small, fast or free tier. In a client that can't set a subagent's model, the implementer has to be this strong too.
- **Delivery:** each worker opens its own pull request, into the branch it started from, and you merge the minor ones and hold the major ones for the user (step 4). If the user wants no pull requests, each commits on its own branch. If they want everything on one branch or in one pull request, use **One branch** below.

Show the user the tasks in a short table (task, waits for, client, implementer model, planner and reviewer model, why). Then, before starting any worker, ask them to select both models, with your client's question tool if it has one: your recommendation first, then others from every client and provider `ORCA agent models` lists, not only your own; if they don't all fit, show the full list as text and let them type one. One question per role covers all tasks, and they may answer task by task. Ask even when only one client is installed or they named the client but no model. Skip a role only when they already named its model or said not to ask; then use what they named, and your recommendation for the rest. Their answer holds for the whole run, tasks added later included. Ask anything else first only if it meets the rule in **When to ask the user**.

Done when every requirement belongs to exactly one task and every task has its client and both models.

## 2. Start the workers

Start each worker with the client and implementer model settled in step 1, passing `--agent` and `--model` every time: the user's pick counts as a model they named, and without `--model` the worker runs on whatever its client defaults to. Where Orca takes a model only for an existing worktree (`opencode`), create the child worktree first and start the worker in it. If Orca still refuses the model, tell the user rather than starting on another.

Write each task's brief to its own spec file, and start every task that waits for nothing in parallel, each in a new child worktree. Pass `--base-branch <the branch or commit the task starts from>` every time: without it Orca starts from the repo's default branch, whatever you have checked out. Start a waiting task yourself once the one before it has been through steps 3 and 4, rather than with `--deps`, which releases it on the worker's word alone.

> You own one task from start to finish, in this worktree. Work only here.
>
> **Task:** `<what must be true when it is done, with each requirement in its source's words>`
> **Sources:** `<tickets, spec, files, wiki pages to read>`
> **Bounds:** `<what other tasks are doing and which files are theirs; names and numbers handed to you; the user's constraints>`
> **Planner and reviewer model:** `<model id>`. Set it on your explorer and every reviewer; your own model is for building.
> **Base:** `<the branch this task starts from>`. Check first that `git log -1` shows `<its commit>`.
>
> 1. **Prepare.** Run the `prepare-agent` skill with the task as its argument, so it runs in plan mode. Put the plan in the branch's log, as its step 0 says, instead of relaying it. This brief is the user's request to implement it: carry straight on.
> 2. **Build** the plan, step 0 included.
> 3. **Check your own work.** Run the `post-development` skill with the base above, and follow it to **Pass**. `<Delivery: "Open the pull request into <branch>; don't merge it." or "In its step 7, commit on your branch; don't push or open a pull request.">` Skip its step 8, the agent-text audit: the conductor runs that once for all tasks.
>
> **Your client.** Both skills name Claude Code's tools. In another client use its own equivalent: its way of loading a skill, or reading the skill's `SKILL.md` if it has none, and its own subagents, each started fresh, for the explorer and every reviewer. Where a skill says Opus or names a Claude Code setting, the planner and reviewer model above wins. If your client can't set it on a subagent, say so as failed, unless you are running on that model yourself. Name the models you used when you report. If a skill is missing or refuses to load, or you can't start subagents, report the exact error as failed. Reviewing your own work is not a substitute.
>
> **Questions.** Settle what the sources or the code can settle, and small choices that are easy to change later, and log each choice. Ask the conductor only about the rest (a requirement that contradicts another, a permission, a rule you would have to break), with the options and the one you'd pick.
>
> **Report** once, after post-development's verdict and with no subagent still running: the verdict; branch, last commit and worktree path; pull request link; the post-development folder `$P`; what you did, what you chose and why, what failed; and what is left open.

Tell the user which workers are running and how often they will get a status, start the status timer, then end your turn: Orca wakes you.

**Status updates.** The user wants to see progress while workers run: every 10 minutes if any running task is large (several modules, or likely over 300 changed lines), otherwise every 5. An interval the user names wins.

- The timer is your client's background shell command running only `sleep 300` or `sleep 600`, one that wakes you when it exits. Run no Orca command inside it: that could take your mail. It is the one exception to the guide's rule against polling.
- When it fires, read `task-list` and `worker-list`, and `worker-read` for each running worker. Don't steer a worker just because a status is due.
- Post one line per task (task, waiting / running / passed / blocked, what it is doing now, what changed since the last status), even when nothing changed. Say when you can't tell; don't guess progress.
- Then start the next timer and end your turn. Keep only one timer running, so don't start another when a worker's message wakes you. Once no worker is running, start no more.
- If your client has no background command that wakes you, tell the user once that timed updates aren't available, and report only when Orca wakes you. Never sleep in the foreground: it holds up the workers' messages.

## 3. When a worker reports

Its message is a claim. Check it before you believe it:

1. In its worktree, `python3 <post-development's folder>/scripts/review_packet.py --check <its $P>` prints `"done": true`.
2. `git status --short` there prints nothing, and its branch holds only its own task's commits.
3. The branch's file in `docs/wiki/log/` has the plan's steps ticked and a `result | Pass` entry.
4. The pull request, if it was to open one, is open against the right base.

Then:

- **All four hold:** it passed. Do step 4 for it now, then start each task that was waiting only for it, naming its log in the brief's sources.
- **Something is missing:** send the same worker back, saying what is missing. It still has its context; a new worker would explore again. A worker that skipped a skill goes back to run it, however good its code looks.
- **It has a question:** answer it yourself, from the sources or by judging the worker's recommendation. Pass it to the user only if it meets the rule in **When to ask the user**.
- **It came back twice with the same gap:** start a new worker in the same worktree, told to read the branch's log and carry on from the first open step. If that one fails too, tell the user.

Tell the user in one or two lines each time a task passes or blocks.

## 4. Merge it or hold it

Do this for each pull request as its task passes, one at a time. Judge the level yourself from the whole diff against its base, not from the worker's report.

**Major** if any of these is true, or you can't tell:
- it changes how something already in use handles money, stored data, login, permissions, secrets or concurrency, or adds a migration
- it changes what others rely on: a public API, a file or message format, a setting, behaviour the task didn't ask to change
- it adds or upgrades a dependency, or changes CI, build or deployment
- it changes what agents are told: `AGENTS.md`, `CLAUDE.md` or a skill
- it changes more than 300 lines outside tests, docs and generated files
- it rests on a guess about an unclear requirement, or leaves a deferred finding
- merging it sets off a production deployment

Everything else is **minor**. Judge what could break for someone today, not the subject: a new, tested function that nothing calls yet is minor even when it adds up money.

**Minor: merge it** when all of these hold, and hold it otherwise:
1. In a throwaway worktree (`git worktree add --detach <temp folder> <the base, freshly fetched>`), with the pull request's branch merged in, the full test suite, opt-in tests included, ends with none failed and none skipped, and lint is clean. The worker's own run doesn't count: the base may have moved since.
2. Every CI check on it has finished and passed. No CI is fine; say so.
3. It goes into the base, not into a held branch, and nobody has asked for changes on it.

Then `gh pr merge <number> --match-head-commit <the commit you tested>`, with the merge method the repo's history shows (`--merge` when another pull request is stacked on it and the repo allows it, since a squash makes that one conflict), and confirm that it reads as merged. If the host, a branch protection or a permission check refuses, hold it and tell the user why; never work around it (`--admin`, a direct push). A failing test goes back to the worker, then this step starts again.

**Hold it** when it is major, or minor and not mergeable under 1 to 3. Leave it open and ask the user to review it, right away rather than at the end, with all of this for every held pull request, whatever its level:

```markdown
**Review needed: <title>** <link>
**Why held:** <which rule above, in plain words>
**Recommendation:** <merge, merge after <what>, or don't merge, with the reason>
**Focus on:**
1. `path:line` `<function>`: <what could go wrong there, and the question to answer>
**Can skim:** <the parts that are mechanical or fully tested>
**Tests:** <the worker's passed / failed / skipped; what no test covers. Don't run them here: step 5 runs held branches once, merged>
```

List at most five places, riskiest first, each read by you in the diff. When the user approves it, check 1 to 3 again and merge it. When they ask for changes, send them to its worker. Once it is merged, point any pull request stacked on it at the base (`gh pr edit <number> --base <base>`) and do this step for that one.

If the user says to merge nothing, hold every pull request, with the same summary.

## 5. Check the held ones together

Branches that pass alone can break each other. When no task is running and any branch is still unmerged, merge them all in a throwaway worktree from the current base, run the full test suite and lint there, and remove it. Send a conflict or a failure to the worker whose task should give way, with the other branch's name, and have it run `post-development` again on its fix. With none, skip this.

Then do step 8 of the `post-development` skill (the agent-text audit, if due) once, unless the user said not to.

**One branch.** Make the merge real: on an integration branch cut from the base, merge the passed branches in order. Then give one new worker that branch, with the brief from its step 3 on and all the requirements as its task: it settles conflicts and failures, runs `post-development` on the whole, and opens the single pull request if one is wanted, which then goes through step 4. The tasks before it only commit on their own branches.

## 6. Report

```markdown
# <Work>: <N of M tasks passed>
<one or two sentences: what now works>

| Task | Client, implementer / reviewer model | Verdict | Level | Pull request or branch | Merged or held, and why |
|---|---|---|---|---|---|

**Waiting for your review:** <each held pull request, its recommendation and first place to look, in the order to merge them>
**Together:** <the held branches merged: tests passed / failed / skipped, lint, conflicts>
**Needs you:** <questions, permissions, blocked tasks>
**Decided for you:** <each choice you or a worker made that the sources didn't settle, and why>
**Left open:** <each worker's deferred findings and follow-ups>
```

Approving a major pull request, closing tickets and removing the workers' worktrees stay the user's.
