# Midjourney interior to Rhino (live run, 1 December 2026)

A real run in Rhino 8.18 on Windows: one Midjourney living-dining room in, a scaled and camera-matched Rhino model out, every stage measured inside Rhino.

The Midjourney image is not included (it belongs to its author). Put your own at `refs/E1_midjourney.png` and redraw `refs/E1_window_mask.png` (the see-through area of the glazing) for your image.

## What happened

| Stage | Verdict | Notes |
|---|---|---|
| S0 preflight | FAIL, then PASS | The new document's tolerance was 0.01 m. Fixed to 0.001 m only because the document was empty and untitled, logged as a correction |
| S1 shell | PASS | Floor, walls, glazing opening, ceiling at the inferred size. Gate left open for a person |
| S2 joinery | PASS | Frames, column, panelling, shelving, art |
| S3 furniture | PASS | 8 chairs counted, nothing floating, no chair in the table |
| S4 camera | FAIL (IoU 0.742, then 0.749 against 0.75) | One correction from the overlay (camera 0.25 m right). The rest is terrace furniture outside the glass and mullion positions. Not tuned again to clear a threshold: the gate goes to the person |

Full trail in `sample_run/ledger.jsonl`, report in `sample_run/REPORT.md`.

## Run it

1. Open an empty Rhino 8 document in metres.
2. Copy WiseStack's `wise/` and `rhino/` folders into `wisestack/` next to these files.
3. Run each `run_S*.py` with `_-RunPythonScript`. If your path has spaces, put a one-line launcher in a folder without spaces (Rhino's command line treats a pasted space as Enter).
4. After `run_S4_camera.py`, run `python gate_compare.py` outside Rhino (needs numpy and Pillow), then `show_gate.py` in Rhino.

## Why a glazing mask, not a silhouette

From inside a room everything is foreground, so a whole-frame silhouette always scores high and proves nothing. The see-through area of the glazing is sharp, sits at a known depth and moves with every camera error, so it is the honest camera-match test for interiors.
