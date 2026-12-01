# What WiseStack learnt, and what changed because of it

From the first build (v0.1) through a full live run in Rhino 8 on Windows: one Midjourney living-dining room taken to a scaled, camera-matched, furnished and rendered model over nine rounds, with the architect reviewing each round. 46 lessons were logged as they happened (`examples/midjourney-interior/sample_run/.wise/lessons.jsonl`, grouped in `LESSONS.md`). This page is the summary.

## The short version

1. **Numbers are necessary, not sufficient.** Every numeric check passed models that were visibly wrong. A blind verifier comparing the model with the reference, element by element, caught them. It now runs every gate.
2. **The person's eye beats every threshold.** The four biggest corrections came from the architect in one sentence each: "too tight", "all curtain wall", "the red chair is out of place", "the wall detailing is missing".
3. **Scale was right, the plan was wrong.** Furniture in the image confirmed the scale. The room was still too small, because one image cannot fix the plan outside its view.
4. **Real products change the plan.** Downloaded models came in larger than the proxies, carried extra pieces and the wrong colours. The plan checks now run again on the real models.
5. **Rendering needs real light and one dial.** Glowing discs give a black frame. Many lights tuned one by one give an orange one. One `BASE` constant fixed it.
6. **The machine is part of the workflow.** A locked screen, a clipboard shared with the person, a busy Rhino and a crash each cost a round. Checkpoints, one-command stage chains and saving before rendering made them cheap.

## Lessons by part of WiseStack, and what changed

| Part | What happened | What changed | Version |
|---|---|---|---|
| Orchestration | Numeric gates passed a mullion grid 0.18 m off, a 2.8 m deep sofa, frames twice too thick and five missing items. A threshold passed by 0.004 with heavy frames across the focal area | `wise-orchestrator` agent and `playbooks/orchestration.md`: element-by-element verification, neutral fixes relayed as revision requests, builders and scouts never learn a verifier exists. A numeric pass is not a design pass | 0.3 |
| Orchestration | Wall detailing was missing and nobody had listed it | The orchestrator writes a detail schedule: what to model and what to download, with positions, finishes, search terms and priority | 0.3 |
| Orchestration | A dark first render | The orchestrator measures renders against the reference (image median, key surfaces) and writes a render brief and checklist before anyone tunes by eye | 0.3 |
| Checks | Interior silhouettes always passed from inside the room | Camera match compares the see-through area of the glazing | 0.2 |
| Checks | The room was hard to move through | New `clearance` check (0.9 m routes and chair pull-out), with `max_z0` so palm fronds and pendants overhead don't count | 0.2, 0.3 |
| Checks | Change budget failed after an earlier stage was rebuilt | The runner snapshots just before each build and compares with that | 0.2 |
| Checks | Textures rendered black in D5 | `textures` check: local files, white base on textured materials | 0.2 |
| Scale and camera | Everything sat 0.15 m to one side | Measure image offsets from the image centre, store features once in pixels | 0.2 |
| Scale and camera | Space too tight while the camera and glazing were right | Cross-check scale on standard furniture, then widen the plan, labelled `assumed`. Room width outside the camera's view is the person's decision | 0.2 |
| Reading the image | Bookcase and art drawn frontal, so they read as back-wall elements | Ask the person how to read the exterior wall before building it. Here it was "all curtain wall, a curtain at each end" | 0.3 |
| Assets | Downloads went where no agent could see them | Ask once for the Downloads folder, copy with `cp -n`, check `.tmp` files by their SketchUp header | 0.3 |
| Assets | A table file came with 8 chairs, a chair file was a 4 m sheet of variants | Isolate the piece or cluster of pieces closest to the target size | 0.3 |
| Assets | Red velvet, grey stone and white fronts broke the palette | Recolour by material keywords on import, before the block is made | 0.3 |
| Assets | A 3.4 m sofa against a 2.5 m proxy, chairs into the table | One block per product at the proxy's bottom centre, proxies hidden not deleted, plan checks re-run on real sizes | 0.3 |
| Assets | One search per object found generic models | Search 4 to 6 ways (generic, trade terms, real products, colour and material) and record faces, size, dimensions and licence. A separate `wise-asset-scout` agent does it | 0.2 |
| Rendering | Emissive discs only: black. Strength 2.0: burnt out. 2700 K as (255,180,110): orange | Real lights with strengths relative to one downlight, one `BASE` (0.2 here), softened 2700 K (255,205,160) | 0.3 |
| Rendering | A lamp inside an opaque globe and an area light inside the slab did nothing. The fill reflected in the glass | Keep emitters clear of solids, make globes translucent, point the fill up as a bounce | 0.3 |
| Rendering | Downlights hung below the ceiling | Flush trims: a dark baffle ring and a 38 mm lens in the ceiling plane, with the spot just below | 0.3 |
| Rhino connection | Pasted paths with spaces never ran. A result window stole focus | Launchers in a folder without spaces. Click the command line before typing | 0.2 |
| Rhino connection | A new document had 0.01 m tolerance | The preflight `units` check catches it. It is fixed only on an empty untitled document | 0.2 |
| Rhino connection | Rhino closed mid-render and the untitled document was lost | Stage checkpoints kept the work. Now the model is saved as its own project file before any render | 0.3 |
| Rhino connection | The person's clipboard pasted into Rhino, the screen locked three times, and Rhino showed "Not responding" during heavy stages | Short typed commands. One script chains the stages (`run_rest.py`) and one renders everything to files (`render_all.py`), so a single command finishes even if the screen locks. Wait on the stage report file, not the screen | 0.3 |
| Rhino connection | While recording the demo, typing through the clipboard failed silently, and a Start Recording click straight after Stop was lost along with a clip | Type key by key and read the command line before Enter. Confirm the recording timer after every start. Rhino offers the last script as the default, so a repeat run is the command plus Enter | 0.3 |
| Determinism | Concept images vary, geometry must not | Fixed, seeded and free classes. Generated images are frozen with a sidecar before anything is built from them | 0.2 |
| Learning | Lessons were getting lost between rounds | `wise_lesson_add` logs each one as it happens. `wise_lessons_review` groups them by the part they would change, and the person approves changes at handover | 0.3 |

## What WiseStack is now (v0.3)

- **Agents:**
  - `wise-builder`
  - `wise-checker`
  - `wise-critic`
  - `wise-asset-scout`
  - `wise-orchestrator`
- **Playbooks:**
  - preflight
  - image-to-model
  - text-to-model
  - scan-to-model
  - model-to-better-model
  - interior-from-midjourney
  - orchestration
  - gate-review
  - pause-and-pickup
  - handover
- **Skills:** 18 leaf skills, including:
  - rhino-connection
  - asset-hunt
  - d5-workflow (with Rhino Render quick looks)
  - midjourney-workflow
  - higgsfield-workflow
  - determinism
  - learn-from-run
- **Checks (20):** units, envelope, count, levels, closed_solids, nurbs_only, supported, clashes, clearance, layers, tagged, area, height, parameters, change_budget, invariants, deviation, render_ready, silhouette, textures.
- **MCP tools (20):** spec, Rhino snippets, checks, scale, compare, ledger, report, asset search and download, UV repeat, Midjourney parsing, generation records, determinism plan, lessons.
- **Worked example:** `examples/midjourney-interior`, the live run with every stage script, the asset importer, the render setup, the detail schedule, the ledger and the lessons.

## Still open

- The room width (11 m, against about 7.5 m read from the image) is the architect's call. At 11 m most of the side-wall detailing sits outside the hero camera view.
- Some downloads are outstanding: bowl, pebble, wood vessels, tray, a smooth walnut coffee table and a shelf decor set.
- D5 Render handover, and Midjourney retexture on clay renders, are written up but were not run in this demo.
