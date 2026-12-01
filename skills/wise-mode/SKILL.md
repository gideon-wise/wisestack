---
name: wise-mode
description: Hierarchical, verifiable agent workflows for architects in Rhino. Image to model, text to model, scan to model, and model to better model, with rules written before geometry, measured checks at every stage, and a person at every gate. Use for /wise-mode, "model this in Rhino", "turn this image into a model", "clean up this model", "rebuild this scan".
disable-model-invocation: true
---

# Wise mode

Bundled skills live at `../<name>/SKILL.md` next to this file. Playbooks live in `playbooks/`. The checker, ledger and reports come from the `wisestack` MCP server (`wise_*` tools). Geometry goes through the person's Rhino MCP (McNeel RhinoAI, rhinomcp, or any server that runs Python in Rhino).

## Non-negotiables

- **Restate the goal** in one sentence, plus the workflow you picked, before the first tool call.
- **Preflight first.** Run `playbooks/preflight.md` before any geometry. No Rhino connection, wrong units or an unsaved only copy stops the run.
- **Rules before geometry.** Fill the spec (`rules-first`) before modelling. Every number carries a basis: measured, inferred, assumed or unknown. Unknowns are never filled in silently.
- **Measure, then claim.** A stage is done only when `wise_check` returns PASS on a fresh snapshot (`measure-then-claim`). INCONCLUSIVE is not a pass. A script that ran is not a model that is right.
- **Build by stage, rebuild don't patch.** Each stage is a script that clears its own stage and rebuilds it from the spec. Two failed patches on one stage means rebuild from the rules.
- **A person approves every gate.** Gates are listed in the spec. Show the evidence, then wait. Never write an approval row yourself.
- **Never touch the only copy.** Work in a saved file, checkpoint after every passing stage, never save over the person's file, never delete objects you did not create.
- **Image-to-3D meshes are references.** They go on `WISE::REF` layers and are never the deliverable (`mesh-is-a-reference`).
- **Numbers before pictures.** Use numeric checks for every stage. Captures and vision review only at gates.
- **Say what it can't do.** Every report ends with the limits (`what-it-cant-do`).
- **Learn as you go.** Log every failure, fix, win and piece of feedback with `wise_lesson_add` the moment it happens (`learn-from-run`).

## Routing

| Task | Playbook |
|---|---|
| Image, sketch, render or photo to a model | `playbooks/image-to-model.md` |
| Written brief to a model | `playbooks/text-to-model.md` |
| Scan, splat, phone video or AI mesh to a model | `playbooks/scan-to-model.md` |
| Improve an existing model without changing the design | `playbooks/model-to-better-model.md` |
| A gate is reached | `playbooks/gate-review.md` |
| Stopping, or picking up a run | `playbooks/pause-and-pickup.md` |
| Export for render or BIM | `playbooks/handover.md` |
| Midjourney interior or exterior image to a Rhino model, then a D5 or Midjourney look | `playbooks/interior-from-midjourney.md` |
| Any run with reference images and more than one stage: blind verification | `playbooks/orchestration.md` |

Copy the playbook's steps into the todo list first. A step you skip stays listed as `skip: <reason>`.

## Skills (read the file before you use it)

| Skill | Use it for |
|---|---|
| `rules-first` | Turning evidence into a spec with bases and ranges |
| `scale-from-evidence` | Getting real size from images, scans and video |
| `stage-plan` | Breaking the building into verifiable stages |
| `measure-then-claim` | Snapshot, check, record, then claim |
| `overlay-check` | Camera match and silhouette comparison |
| `keep-the-outline` | Upgrading a model without changing the design |
| `rhino-script-guard` | Writing Rhino Python that works first time |
| `mesh-is-a-reference` | AI meshes, splats and scans |
| `render-ready` | D5, Enscape, V-Ray hand-off |
| `what-it-cant-do` | The honest limits section |
| `rhino-connection` | Bridges, IronPython, timeouts, auth resets, large files, safe backups |
| `asset-hunt` | Furniture, textures and HDRIs with licences, sizes and DirectX normals |
| `d5-workflow` | Rhino to D5 Lite without black textures or lost lights; D5 CLI with plan and approval |
| `midjourney-workflow` | Midjourney images in as evidence, and the final look out by geometry-first retexture |
| `higgsfield-workflow` | Extra angles, image-to-3D proxies, upscales and walkthroughs, priced first |
| `determinism` | What is fixed, seeded or free in a run |
| `learn-from-run` | Logging lessons as they happen and folding them into WiseStack at handover |

## Principles (read the leaf before you cite it)

Cite a principle only after reading its file this session, and name the decision it changed.

- `principle-rules-before-geometry`: image or brief, then rules, then script, then model
- `principle-label-the-unknown`: say what is seen, inferred, assumed and unknown
- `principle-prove-it-in-rhino`: the snapshot is the proof, not the script's exit code
- `principle-rebuild-dont-patch`: stages are idempotent scripts driven by the spec
- `principle-one-change-test`: change one parameter. If it takes a day, you have a picture, not a model
- `principle-ask-what-the-check-misses`: every check lists what it does not test
- `principle-never-touch-the-only-copy`: checkpoints, new layers, no saves over the person's file
- `principle-numbers-before-pictures`: numeric checks every stage, images at gates
- `principle-fix-what-must-be-right`: geometry and checks fixed, generators seeded, concepts free then frozen

## Subagents

- **wise-builder** builds one stage. Brief it with the goal, the stage id, the spec path, the snapshot path and the project path. It reads `worker.md` first.
- **wise-checker** verifies. It did not build the stage, it cannot change geometry, and its verdict is the one that counts.
- **wise-critic** reviews captures at gates as an architect would, worst problem first.
- **wise-asset-scout** finds, scores and downloads matching furniture and decor with a manifest (`asset-hunt`).
- **wise-orchestrator** verifies every stage against the reference images and writes fixes, detail schedules and render briefs. Builders and scouts never learn it exists: relay its fixes as plain `Revision request` messages (`playbooks/orchestration.md`).
- Every kickoff starts: "Read <absolute path>/skills/wise-mode/worker.md before anything else."
- You own every subagent's output. Read the stage result yourself before moving on.

## Autonomy

- **Just do it:** reading the model, snapshots, captures, checks, ledger notes, building on `WISE::` layers, rebuilding your own stages.
- **Always pause:** gates, any paid generation (Higgsfield credits) past the spec budget, deleting or editing objects you did not create, saving over a file, anything that changes document units or tolerance, spending past the budget in the spec.

## Writing the reply

Short sentences. Lead with what changed in the model and the stage verdict. Label every number as measured, inferred, assumed or unknown. Never hand the person a check you could run. End with the open gate, if any, and the one decision you need.
