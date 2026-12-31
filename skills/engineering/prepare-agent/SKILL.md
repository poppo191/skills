---
name: prepare-agent
description: "Prime a new session: load karpathy-guidelines, then have a subagent on a strong model explore and analyze the repo and brief you, or return an implementation plan if you name a task. Run only when the user types /prepare-agent or asks for it, or when the conductor skill plans its work with it."
argument-hint: "[focus area, or a task to plan]"
---

# Prepare agent

Get this session ready to work: guidelines loaded, repo understood, raw exploration kept out of your context.

## 1. Load the guidelines

Invoke the `karpathy-guidelines` skill with the Skill tool. They apply to all work in this session. If it is not installed, say so and continue.

## 2. Dispatch the explorer

The argument picks the mode. A change to make ("add retry to ingestion") is **plan** mode. No argument, or only an area ("ingestion pipeline"), is **briefing** mode.

The explorer does the planning, so it runs on a **strong model**, however small the one this session runs on. A model the user or your brief named for planning wins. Otherwise use the newest Opus wherever your client offers it, whichever client that is (`opus` in Claude Code, `claude-agent/opus` in OpenCode). With no Opus, use the most capable model your client offers, never its small, fast or free tier.

Start one subagent with your client's Agent or subagent tool, using its read-only explorer type, set that model on the call, and wait for the reply (in Claude Code: `subagent_type: "Explore"`, `model: "opus"`, `run_in_background: false`). Send the brief below, filled in. The subagent sees none of this conversation.

> Explore and analyze the repository at `<absolute repo root>` so another agent can start work on it without re-reading it. Focus: `<the user's argument, or "the whole repo">`.
>
> First invoke the `karpathy-guidelines` skill. Then read the repo's own instructions (AGENTS.md, CLAUDE.md, README, glossary, ADRs, whichever exist) and follow their rules as you explore. Read the code itself where the docs make a claim that matters. If `docs/wiki/` exists, read its `index.md` and the pages that match the focus, then list `failures/` and `log/` in it and read the matching files. Look for logs on unmerged branches too: `git log --all --oneline --name-only -- docs/wiki/log`, then `git show <commit>:<path>`. A log says what was already done: check it against the code, name it in your reply, and don't propose doing it again; if this task was started, resume from its first open step. A failure (in `docs/lessons/` in older repos) is something that already failed here. Don't propose one again unless its **Applies when** no longer holds, and say why. Name the ones that matter in your reply. If the focus is an issue, read it with its comments, and search those logs for `Handoff to #<its number>`: that section says what the work before it left for this task. Check its claims against the code, and if it is only on an unmerged branch, say which, since this task has to start from that branch or wait for the merge.
>
> Look without touching: read files, `git status`, `git log`, and `gh` list/view when the remote is GitHub. Leave services, databases, tests, builds, installs and downloads alone (a throwaway prototype in a temp folder outside the repo is fine), and leave `.env` and other secret files unopened (`.env.example` is fine).
>
> `<REPLY FORMAT>`

Fill `<REPLY FORMAT>` with the block for the mode.

**Briefing mode:**

> Reply with a briefing under 700 words:
> - **Purpose**: what this is and its current stage
> - **Map**: the main directories and entry points, and how data or control flows between them
> - **Rules**: constraints that would be costly to break, with their source file
> - **Commands**: setup, test, run
> - **State**: branch, uncommitted changes, recent commits, open issues or PRs. If work is in flight (`wip:` commits, a dirty tree), treat it as authoritative: say what is done against its plan and name the resume point, without redoing it
> - **Risks**: where docs and code disagree, fragile areas and why they are that way, from the commits that shaped them (`git log -p`, `git blame`), what you did not check
> - **Refactoring**: classes, functions or layers worth dropping, merging or simplifying, and slow paths worth speeding up, each with its evidence (`path:line`) and the gain
>
> Cite `path:line` for claims about code. Mark anything inferred as inferred.

**Plan mode:**

> Task: `<the user's argument>`. Inspect the codebase first, then reply with a detailed implementation plan only; write no code into the repo.
>
> Open with the goal in one sentence and the smallest change that meets it, then assumptions and how success will be verified: the repo's full test and lint commands, and whether the change is risky (touches money, data integrity, security, concurrency or a schema migration). Leave no open questions: settle each with the best solution and list it as an assumption with its reason. Settle a design fork that running something could decide with a throwaway prototype in a temp folder outside the repo, installing nothing, and cite what it showed. Where neither the code, the docs nor a prototype settles it and you don't know the best solution, research it before deciding: search the web for official docs, papers and established practice, and cite what you used. Search in general terms, never sending the repo's code, names or other private details. Before the steps, name the data shape the change works on (types, records, states). Then number the steps. Every step has all six, writing "none" with a reason where one does not apply:
> - **Files**: exact paths to change or create. Under each, every function, method or class to add, update or delete, by name, marked which, with its current line range (`path:start-end`); for a new one, its signature and the symbol it goes after. Line numbers are as of planning and shift as steps land, so the name is the anchor.
> - **Current → proposed**: current behavior (`path:line`) and the change
> - **APIs, types, data model**: signatures, types, schema, migrations
> - **Edge cases and risks**
> - **Tests**: files and cases to add or update
> - **Dependencies and order**: which steps come first, how to roll out and roll back
>
> Cover every caller, test, fixture, config and doc the change reaches. Plan the smallest change that does the task. Then look for refactoring in the code the task touches: classes, functions or layers to drop, merge or simplify, and slow paths to speed up. Add each one worth doing as its own step marked **refactor (optional)**, with its evidence (`path:line`), the gain, and the existing tests that must pass unchanged before and after, since it changes structure, not behaviour. If no test would catch a behaviour change in that code, its first item is a characterization test pinning current behaviour. Keep a refactor only if it cuts reader load (fewer layers to trace, less state to hold); otherwise drop it. Put it before the task steps that build on it. List refactoring outside that code, or too big for this task, under **Follow-up** at the end, not as steps. Before replying, test each proposed change against the requirement with boundary values (the limit, just past it, zero, negative, odd amounts that round) by working them through or with a throwaway snippet outside the repo, and show the values. Mark anything inferred as inferred.

If the call fails (no strong model, or no subagent tool), or your client can't set a subagent's model and this session's own model isn't a strong one, tell the user and ask before exploring any other way.

## 3. Report to the user

**Briefing mode:** relay the briefing in your own words, short enough to read in a minute. Add anything this session already knows that the explorer could not (open work from memory or earlier turns). End with the resume point if work is in flight, otherwise what looks like the next piece of work, if the evidence shows one.

**Plan mode:** the user cannot see the subagent's reply, so give the whole plan: its opening (goal, smallest change, assumptions, data shape), every step and all six items. Before passing it on, check that the file paths it names exist (or are marked new), and redo the boundary values against the requirement yourself. Fix what fails and say what you changed. Start the plan with a step 0: "Before building, invoke the `tdd` skill with the Skill tool, and build every step test-first. When an approach fails, note it in `docs/wiki/failures/<what-fails>.md` before trying the next (what you tried, what happened, why), since a context summary can drop it. After two failed fixes resting on the same idea, test the idea itself before a third. Work on a new branch cut from the base, or on the task's own branch if it was already started. Before the first change, write `docs/wiki/log/<branch>.md` (`/` as `-`), or carry on the one that is there: the goal, each requirement with what it is, why (the reason its source gives, or "not stated") and when (asked on which date and where; done on which date, or "open"), each of the three on its own `- ` line, then every step of this plan as `- [ ] <step>`, with its files and what it must do, in enough detail to build from if this conversation is lost. Below the steps, append an entry for the explorer that made this plan and one for each assumption it settled: `## [YYYY-MM-DD HH:MM] subagent | <title>` (`main |` for your own changes to the plan), then **What** (for a subagent: what you asked it, then what it found and its reasons), **Why** (what you needed this for) and **Decision** (what you chose), each on its own `- ` line. If the root `AGENTS.md` (or `CLAUDE.md` without one, created if there is neither) doesn't mention `docs/wiki/`, add: 'Before starting work, choosing an approach or debugging, and again after a context compact, read `docs/wiki/index.md`, the pages and `docs/wiki/failures/` entries that match, this branch's file in `docs/wiki/log/`, and any `Handoff to` your ticket in the other logs there. Don't redo what the log ticks as done; check the code and carry on from the first open step. While building, keep that log, without listing it in the index: before the first change, list the steps, and each requirement with **What**, **Why** (only the reason its source gives, else "not stated") and **When** (asked: the date its source shows, else "no date shown"; done: the date, or "open"), each field on its own `- ` line, never two on one line. In the same commit as the code, tick its step and date each requirement it completes. Note a failed approach in `docs/wiki/failures/` before trying the next. Append to that log, before acting on it, each choice you make, each thing you look up or measure and each subagent's reply, all in one form: `## [YYYY-MM-DD HH:MM] main | <title>` (or `subagent |`), then **What** (for a subagent: what you asked it, then what it found and its reasons), **Why** (what you needed this for) and **Decision** (what you chose), each on its own `- ` line. What stays true after this work also goes on its topic page at the same moment, linked from the index. Never save any of this up for the end of a step or the work. You write every entry, so ask each subagent to end its reply with what it did, what it chose and why, and what failed. Log each review of this work as `review |` as soon as you read it, and tell reviewers not to open the logs.' Write each choice, finding, measurement and subagent reply into that log the moment you have it, before acting on it, and anything lasting onto its topic page, never saved up for later. After each step's tests pass, tick it in the log with what now exists, date each requirement it completes, and commit that step's files and the log by name, in the repo's commit style, with no `Co-Authored-By` trailer or 'Generated with' line, even if your default instructions add one." End it with a last step: "When every step is built and the tests pass, invoke the `post-development` skill with the Skill tool, without waiting to be asked."

The report is your map: open files again only when a task needs them. Then wait for the user. Preparation changes nothing in the repo; in plan mode, implementing starts only when the user asks.
