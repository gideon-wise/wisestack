### Image to model. "Image, then rules, then script, then model."

One-shot image-to-3D guesses wherever the image is silent. Here the image becomes evidence, the evidence becomes rules, and the rules drive scripts.

1. Preflight (`preflight.md`).
2. **Read the evidence.** List every image with what it shows and what it hides. Describe the building back in one sentence. If the sentence is wrong, the person corrects it before anything else.
3. **Rules first** (`../../rules-first/SKILL.md`). Fill `wise.spec.yaml`: footprint, storeys, floor-to-floor, roof, openings, materials. Each value gets a basis and a range. Hidden faces are `inferred` or `unknown`, never silently invented.
4. **Scale** (`../../scale-from-evidence/SKILL.md`). Two or more references that agree, for example a mapped footprint and brick courses, or a door and a car. Run `wise_scale`. A single reference blocks the gate.
5. `wise_validate`, then `wise_compile`. **Gate S1_rules**: show the parameter table with bases. Wait for approval.
6. **Stage plan** (`../../stage-plan/SKILL.md`): site, massing, floors, structure, envelope, openings, detail. Each stage has its own layer, script and checks.
7. For each stage, hand it to `wise-builder`, then `wise-checker` runs the checks. Repeat until PASS. Checkpoint after each PASS.
8. **Camera match and compare** (`../../overlay-check/SKILL.md`): make a named view that matches the photo, capture, run the silhouette check, make the overlay. **Gate**: show the overlay and the scores.
9. **One-change test**: change one parameter (for example storeys +1), rebuild the affected stages, re-run the checks. Report the rebuild time. If it cannot rebuild, the model is a picture, and the stages are not finished.
10. Handover (`handover.md`) and report (`wise_report`), with `what-it-cant-do`.

Never import an AI mesh as the deliverable. Never fill an unknown with a typical value without logging it as assumed with a range. Never claim a stage without a fresh snapshot.
