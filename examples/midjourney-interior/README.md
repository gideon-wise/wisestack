# Midjourney interior to Rhino (live run, 1 December 2026)

A real run in Rhino 8.18 on Windows: one Midjourney living-dining room in, a scaled and camera-matched Rhino model out, every stage measured inside Rhino.

The Midjourney image is not included (it belongs to its author). Put your own at `refs/E1_midjourney.png` and redraw `refs/E1_window_mask.png` (the see-through area of the glazing) for your image.

## What happened

**Rev 1** (recorded, `2026-12-01 13-49-33.mp4`)

| Stage | Verdict | Notes |
|---|---|---|
| S0 preflight | FAIL, then PASS | The new document's tolerance was 0.01 m. Fixed to 0.001 m only because the document was empty and untitled, logged as a correction |
| S1 to S3 | PASS | Room 7.6 x 9.6 m |
| S4 camera | FAIL (IoU 0.742, then 0.749 against 0.75) | Gate sent to the person |

**Architect's review of rev 1:** camera angle and glazing right, but the room was considerably smaller and tighter than the image and hard to move through.

**Rev 2** (recorded, `2026-12-01 14-10-21.mp4`)

| Stage | Verdict | Notes |
|---|---|---|
| S1 shell | PASS | 11.0 x 11.5 m. Scale cross-checked on furniture in the image (eye height 1.55 m from a chair back, 1.50 m from the table), so the room grew in plan, not in scale |
| S2 joinery | FAIL, then PASS | The change budget compared with a stale snapshot. Runner fixed to snapshot just before each build |
| S3 furniture | PASS | New `clearance` check: 0.94 m route between living and dining, 0.95 m chair pull-out |
| S4 camera | FAIL (IoU 0.736), then PASS (0.755, edge F1 0.418) | The whole glazing sat 16 px right: offsets had been read from a guessed vanishing point instead of the image centre. One systematic fix (camera 0.15 m) |

The pass is narrow. What is left is the terrace furniture and planting outside the glass, which is not modelled.

Full trail in `sample_run/ledger.jsonl`, report in `sample_run/REPORT.md`, gate notes in `sample_run/gate_notes.txt`.

**Rounds 3 to 8** (after more of the architect's review)

| Round | What changed | How it was verified |
|---|---|---|
| 3 | Exterior wall rebuilt as a full curtain wall with a floor-to-ceiling curtain at each end; bookcase and art moved to the side walls | Orchestrator, element by element: mullions 0.18 m off, sofa 2.8 m deep, five visible items missing |
| 3b, 3c | Slim frames on the reference lines, head raised to 2.81 m, standard sofa, palm, globe lamp, side tables, downlights | Glazing IoU 0.742 to 0.792, edge F1 0.40 to 0.62; orchestrator PASS on layout |
| 4 | Rhino Render: black, then burnt orange, then close to the dusk mood with one tuned `BASE` | Orchestrator render brief and 8-point checklist |
| 5 to 7 | 3D Warehouse models imported as blocks in place of the proxies; files with extra pieces isolated; real sizes re-checked | Clearance and clash checks on the real models; orchestrator per-model table |
| 8 | Architect: red chair out of place, downlights must be flush, wall detailing missing. Orchestrator wrote `DETAIL_SCHEDULE.md` (14 to model, 16 to download). Walnut panelling, open shelves with LED strips, curtain pocket with ripplefold sheers, plank floor, flush trims, recoloured assets, dressed shelves | Next verification after the render |

## Run it

1. Open an empty Rhino 8 document in metres.
2. Copy WiseStack's `wise/` and `rhino/` folders into `wisestack/` next to these files.
3. Run each `run_S*.py` with `_-RunPythonScript`. If your path has spaces, put a one-line launcher in a folder without spaces (Rhino's command line treats a pasted space as Enter).
4. After `run_S4_camera.py`, run `python gate_compare.py` outside Rhino (needs numpy and Pillow), then `show_gate.py` in Rhino.

## Why a glazing mask, not a silhouette

From inside a room everything is foreground, so a whole-frame silhouette always scores high and proves nothing. The see-through area of the glazing is sharp, sits at a known depth and moves with every camera error, so it is the honest camera-match test for interiors.
