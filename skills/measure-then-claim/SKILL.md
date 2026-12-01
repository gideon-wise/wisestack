---
name: measure-then-claim
description: The WiseStack verification loop: build, snapshot, run the stage checks, read every failure, record it in the ledger, and only then claim the stage. Use before any 'done'.
disable-model-invocation: true
---

# Measure, then claim

A script that ran is not a model that is right. Agents claim completion almost every time. Measured checks before the claim cut silent failures sharply. The snapshot is the proof.

## Loop

1. Build the stage: `wise_rhino_snippet(action="run_stage")` runs `.wise/build/<stage>.py`, which clears and rebuilds it.
2. Snapshot: `wise_rhino_snippet(action="snapshot", stage=...)`, run through the Rhino MCP.
3. `wise_check(spec, stage, snapshot, project=...)`.
4. Read every FAIL and INCONCLUSIVE. For each, say which rule or which line of the script caused it.
5. Fix the script, not the geometry by hand. Rebuild. Snapshot again.
6. PASS: checkpoint, then report. Three rounds without PASS: stop and report the failing checks and your best explanation.

## Rules

- INCONCLUSIVE is not a pass. It means the check could not see enough (no objects matched, no previous snapshot, missing image).
- Never edit the spec's checks or tolerances to make a stage pass. If a check is wrong, say so and ask.
- Never claim from memory. Every claim cites a snapshot path from this round.
- Report what the checks do not test. It is in the result as `not_tested`.
- The checker is a different agent from the builder when the run allows it.
