---
name: midjourney-workflow
description: Use Midjourney images as design evidence and as the final look without breaking the model: no automation, parse the filename, geometry-first retexture for consistent views, V8 parameters, orthographic prompting.
disable-model-invocation: true
---

# Midjourney workflow

Midjourney has no API, and its terms forbid automated access. The person generates and downloads. The agent reads the files, never drives Midjourney or Discord.

## Midjourney image in (image to model)

1. `wise_midjourney_parse` on each file: version, aspect, chaos, stylize, job id. Ask for the seed and the full prompt if the person has them.
2. Treat the image as **inferred** evidence. High `--chaos` or `--weird` means concept only. Nothing read off it is `measured`.
3. Scale from standard objects in the picture (chair seat 0.45 m, table 0.75 m, door 2.1 m), two or more that agree.
4. One-point or two-point? Find the vanishing points before the camera match. Symmetric one-point interiors are the easiest to match.
5. Model in Rhino by stages. Compare from the matched camera at the gate.

## Midjourney look out (model to image)

Geometry first, then look. This is the only reliable way to get consistent views:

1. Build the model in Rhino. Save named views.
2. Capture clay or white-model views (or D5 Lite clay renders) from each named view.
3. In the Midjourney web Editor, **Retexture** each capture with the same prompt, the same `--sref` code and `--sv`, `--raw`, a fixed `--seed` and low `--chaos`. The geometry stays consistent because it came from the model.
4. The V8.2 edit model can take the hero image plus up to 3 references for "same room, other view", but it will drift on geometry. Check it against the clay view.
5. Log each output with `wise_record_generation` (job id, seed, sref, reference hashes).

## V8.2 notes (late 2026)

- `--raw` for literal architecture, otherwise V8.2 applies its house style.
- `--hd` gives 2048 px natively. Editing an HD image drops it to SD.
- `--oref` is V7 only, and adding it to a V8 prompt silently renders on V7. `--cref` is gone.
- Seeds are close, not exact ("99% identical"). Do not promise pixel-identical reruns.

## Prompting views

Elevations and plans from Midjourney are never to scale. If you need them, prompt "orthographic front elevation, parallel projection, straight-on, flat facade" with `--raw --stylize 50 --chaos 0 --no perspective, people, text`, and use them as mood only. The real elevation comes from the Rhino model.

## Reading a generated interior

- Generated images aren't true perspective. Elements drawn nearly frontal (a bookcase, art) can belong to a side wall or the back wall. Ask the person for the reading of the exterior wall before building it. In the demo it was "all curtain wall, a curtain at each end".
- Cross-check scale on standard furniture (chair back, table height). In the demo both gave eye height 1.50 to 1.55 m, so the scale was right and the plan, not the scale, was too tight.
- A wider room spends its width outside the camera's view and can push key wall elements out of frame. Name that as the person's decision.
