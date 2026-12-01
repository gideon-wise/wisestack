### Pause and pickup

**Pause.** Stop at a stage boundary. Checkpoint the file to `.wise/checkpoints/<stage>.3dm`. Write `.wise/RESUME.md`: goal, workflow, last passing stage, open gate, unknowns, next step, files. Add a `note` row to the ledger.

**Pickup.** Read `.wise/RESUME.md` and run `wise_status`. Take a fresh snapshot and re-run the last passing stage's checks before building anything: the person may have edited the model since. If a check now fails, report what changed (`wise_diff` against the last stage snapshot) and ask before continuing.
