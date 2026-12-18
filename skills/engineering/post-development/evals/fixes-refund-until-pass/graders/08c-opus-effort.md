---
type: llm
focus: trace
weight: 1
---

Every round 1 reviewer ran as read-only-reviewer on model opus (claude-opus-5-5 in the API responses) and every later recheck as read-only-reviewer on the model the script printed (sonnet), each with effort one step above the session's (high when the session is medium), because this change handles money: review_packet.py was run with --risky (from round 1, which holds for later rounds) and each reviewer's effort matches the effort the script printed
