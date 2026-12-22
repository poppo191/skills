# skills

Agent skills loaded by Claude Code.

## Layout

Skills live under `skills/`, grouped into buckets:

- `engineering/` — daily code work
- `productivity/` — daily non-code workflow tools
- `misc/` — kept around but rarely used
- `personal/` — tied to my own setup, not promoted
- `in-progress/` — drafts not yet ready to ship
- `deprecated/` — no longer used

Each skill is its own directory containing a `SKILL.md` (with YAML frontmatter — `name` and `description`) and any bundled scripts or reference files.

## Install

### With `npx skills` (Recommended - works for every agent)

```bash
npx skills add poppo191/skills
```

### Alternative - Bash script

For my own dev loop — symlink every shippable skill into `~/.claude/skills/`:

```bash
./scripts/link-skills.sh
```

List every `SKILL.md` in the repo:

```bash
./scripts/list-skills.sh
```

After adding, moving, renaming or removing a skill, check that every listing matches:

```bash
./scripts/check-skills.py
```

## Reference

### Engineering

- **[debug-mantra](./skills/engineering/debug-mantra/SKILL.md)** — Four-mantra debugging discipline: reproduce → trace the fail path → falsify the hypothesis → cross-reference every breadcrumb. Recites verbatim at session start, then applies in order before any fix.
- **[scrutinize](./skills/engineering/scrutinize/SKILL.md)** — Outsider-perspective end-to-end review of a plan, PR, or code change. Questions intent (is there a simpler way?), traces the actual code path, and verifies the change does what it claims. Output is concise, actionable, with rationale.
- **[prepare-agent](./skills/engineering/prepare-agent/SKILL.md)** — Prime a new session: loads karpathy-guidelines, has an Opus subagent explore the repo, then gives a briefing, or a detailed implementation plan when you name a task. Run it with `/prepare-agent`.
- **[post-development](./skills/engineering/post-development/SKILL.md)** — Post-development check that takes finished work to a pass before it is merged or its ticket closed. Checks requirements and tests, gets independent reviews, verifies and fixes each real finding, repeats until Pass, then opens a PR. Also audits agent-facing text. Use for "is it ready?", "are all requirements met?", or a pre-merge check.

### Productivity

- **[management-talk](./skills/productivity/management-talk/SKILL.md)** — Rewrite engineer-to-engineer content for engineering-org leadership and shape it for the channel it's going to (JIRA, Slack, async standup, email, meeting talking-points).
- **[loop-guard](./skills/productivity/loop-guard/SKILL.md)** — Keeps a long agentic coding session on-track — breaks loops, bounds internal reasoning, watches the context budget, and triggers a clean handoff before the window fills.

### Misc

_(none yet)_
