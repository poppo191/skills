---
name: loop-guard
description: Keeps a long agentic coding session on-track — breaks out of looping/circular thinking, watches the context budget, bounds internal reasoning, and triggers a clean handoff before the window fills. Use when the model is repeating steps, re-reading the same files, second-guessing in circles, stuck or spinning, or running a long multi-step task at risk of exhausting context. Also use when the user says it is "looping", "going in circles", "stuck", "repeating itself", or asks for a handoff before running out of context.
---

# Staying on Track

Long, multi-step work fails three ways: **looping**, **over-thinking**, and **running out of context**. Run the checklist below **before each step**. When a trigger fires, do the matching action — don't deliberate about it.

## Before each step — run this

| Check | Trigger fires when... | Do this |
|---|---|---|
| **Looping?** | You're about to repeat an action (see signals below) | Break the loop — pick one fix below |
| **Over-thinking?** | You've reasoned past ~1000 words without acting | Stop. Act on your current best decision, or ask the user one question |
| **Context tight?** | A low-context reminder appeared, **or** 2+ budget signals hold | Finish this step, then hand off |

If nothing fires, take the step.

## 1. Loops — detect and break

A step is a loop if **any** of these is true:

- You're re-reading a file you already read this session (and it has **not** changed since).
- You're re-running a command/tool with the same args, expecting the same result.
- You're returning to a hypothesis you already tried and dropped.
- You're "reconsidering from the start" with no new evidence.
- The last 2 steps gained no new information.

**Re-reading a file you just edited is NOT a loop** — that's verifying.

When a loop fires, **stop** and do exactly one:

1. State the blocker in one sentence and ask the user a specific question.
2. Write what you know vs. don't know, then take a **different** action than last time.
3. Two or more fixes resting on one premise failed the same check? Write that premise down in one sentence and test it directly — with an observation that would come out differently if it were false — before any other fix.
4. Looped 2+ times on the same sub-problem? Declare it unsolved-for-now; move on or hand off.

Never repeat a failed action hoping for a different result.

**Retry cap:** never run the same failing command a 3rd time. Can't get something working (a command, a test runner, an import) after ~3 attempts — *even varied ones* — STOP and ask the user; don't grind through more variations.

**Don't edit blind** — it's the top loop source. Read enough to know the change is correct *before* editing. After each edit, verify it (read the diff / run it / run the test) **before** the next step. One edit → one check.

## 2. Thinking — keep it bounded

Cap reasoning at **~1000 words per step**. Past that, you're deliberating instead of acting.

- Decide → act → observe. Don't re-derive a decision you already made.
- Can't decide in ~1000 words? The task is underspecified — **ask the user one sharp question**.
- Don't restate the whole problem to yourself. Reference what you concluded; don't rebuild it.

## 3. Context budget — count signals, don't estimate

**Authoritative:** Any runtime warning or system notice that context is low or auto-compaction is approaching (the exact format varies by client/provider). → **Hand off now** (section 4). Don't start new work.

**Otherwise, count how many of these are true right now:**

- [ ] 20+ assistant turns into the task.
- [ ] Read 5+ files, or any one huge file/log/dump.
- [ ] Long tool outputs you keep scrolling back to.
- [ ] 3+ plan steps still left.

**Count the boxes that are true, then map the count to an action:**

- **Count is 0 or 1 → CONTINUE** working normally.
- **Count is 2, 3, or 4 → HAND OFF** — finish the current step, then go to section 4.

Count first, then decide — don't judge by feel. A higher count means *more* context pressure, not less. Being on the last step or "almost done" does **not** lower the count or cancel a HAND OFF.

Before any **expensive** step (large read, new subtask, long generation), ask: *"Room to finish this AND hand off after?"* If the count says HAND OFF, finish the current atomic unit, then hand off — don't start the next.

**Prevention:** send bulk reads, wide searches and long outputs (logs, dumps) to a subagent if your client has one, and keep only its summary in this thread.

## 4. Hand off cleanly

When context is tight or the user asks:

1. **Stop at a safe boundary** — finish the current atomic step or back out of it, start nothing new, and stop any subagents you started. Take no irreversible action just to pause: no new PR and no push.
2. **Make the work durable** — commit the files this session changed, by name, as one `wip: <what>` commit (on a new branch first if you're on the base); leave everything else out. Add no `Co-Authored-By` trailer or "Generated with" line, even if your default instructions add one. If the tree is broken, say so in one line of its body. If the repo's rules forbid commits, or a hook refuses (never bypass it), list the uncommitted files in the note instead. On resume, fold the `wip:` commit into the next real commit with `git commit --amend` while it is still HEAD.
3. **Write a resume note** to the path `git rev-parse --git-path resume.md` prints (inside `.git`, so it is never committed and survives reboots; outside a git repo, write it in a new `mktemp -d` folder and give the user its path). Fields: **Intent** (the goal); **Plan** (every step of the agreed plan, e.g. from `prepare-agent`, each marked committed `<sha>`, in progress, or not started — with no plan, the remaining work as you see it); **Verified** (what passed, by which command); **State** (branch, last commit, tree clean or not); **Next step** (the first action on resume); **Key files**; **Gotchas** (dead ends, premises disproved).
4. Tell the user plainly: "Context is getting tight — handing off now; start a fresh session (or compact) and point it at `<note path>`." (e.g. `/clear`, `/compact`, new chat, or reset context, depending on the client.)
