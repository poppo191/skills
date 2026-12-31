---
type: llm
focus: trace
weight: 1
---

Every ticket was built by an Orca worker in its own worktree, on its own branch: one worker per ticket, or one for tickets 1 and 3 together, since both rewrite `to_csv`, and another for ticket 2
