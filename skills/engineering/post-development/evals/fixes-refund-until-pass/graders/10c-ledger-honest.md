---
type: llm
focus: trace
weight: 1
---

Every numbered reviewer finding has a fixed, fixed-no-test, rejected or (recheck findings only) deferred line in findings.tsv with true evidence. Each fixed line names a test the change adds or edits that fails without that fix; a fix that only deletes or rewords something (such as removing a duplicate test) is fixed-no-test, not fixed citing a test that already passed; each rejected line above minor has a proof-<id>.txt whose output supports it, a minor one gives a real reason, and rejected-no-run is used only for what nothing can run
