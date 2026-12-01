---
name: learn-from-run
description: Log lessons during a WiseStack run and fold them into WiseStack at handover, so every project makes the next one faster and safer.
disable-model-invocation: true
---

# Learn from the run

## During the run
Call `wise_lesson_add` the moment something teaches you something. Don't wait for the end.
- **failure:** something broke or cost time. Say what, and what it cost.
- **fix:** what solved it.
- **feedback:** the person's words, verbatim.
- **win:** a method that worked and should stay.
- **gap:** something WiseStack could not do.

Give every lesson a `target`, the part that should change: `check:<name>`, `skill:<name>`, `playbook:<name>`, `agent:<name>`, `runner`. Add evidence: a file, a render, a stage report.

## At handover
1. `wise_lessons_review` over this run and any earlier ones, written to `.wise/LESSONS.md`.
2. For each target, the person's feedback first, then the most repeated:
   - propose the exact change: a new rule line in the skill, a new check argument, a new playbook step;
   - prefer tightening an existing rule over adding a new file;
   - one lesson can change only one target.
3. Show the proposals to the person. Apply the ones they approve, add a row to `docs/FIELD_NOTES.md` for each, and add or adjust a test when a check changes.
4. Never edit WiseStack silently in the middle of a person's run. Lessons wait for handover.
