---
tags: [skill-creator]
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

we need to import from two more banks, North and South. add read_north(text) and read_south(text) to bank.py, same [(date, cents, note)] result as read(), dates always YYYY-MM-DD, because accounting closes the month on the 5th and types these in by hand today. the specs are in docs/banks/. have one subagent read north.md and another read south.md and report what the reader has to handle, then you build it with tests. don't ask me things, pick what's best. work on a branch called two-banks and commit it there. no push, no pull request, no post-development check
