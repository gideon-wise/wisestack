---
name: scale-from-evidence
description: Get real-world scale for images, photos, splats, scans, phone video and AI meshes from two or more independent references, with outliers rejected and the reason logged.
disable-model-invocation: true
---

# Scale from evidence

Images, videos, splats and AI meshes have no units. One reference is a guess. Two references that agree are evidence.

## Good references, best first

1. Tape or laser measurements on long straight runs (2 or more, on different faces).
2. A mapped footprint (OpenStreetMap, Ordnance Survey) or a survey drawing.
3. Repeating modules: brick courses (UK 75 mm, Victorian about 86 mm), block courses, floor tiles, cladding panels. Count many, not few.
4. Standard objects: doors, stair risers, parking bays, cars. Typical sizes are in `wise/scale.py`. Prefer a measured one.
5. Camera height of a person holding a phone (about 1.4 to 1.6 m) as a sanity check only.

## Steps

1. For each reference record the model length you measured and the real length (or the known item and the count).
2. Run `wise_scale`. It needs 2 or more references within the spread limit (3% by default). It rejects outliers and says why.
3. Use references from different faces. Old buildings are not uniform, so one gable can disagree with the side wall.
4. Apply the factor once, at the start, about a named origin. Log it as a `measured` decision with the references as evidence.
5. Re-check one reference after scaling, in Rhino, by measuring it.

## Never

- Scale from a single reference without blocking the gate.
- Level to sloping ground. Level to plumb walls.
- Rescale again later to make something fit. Find the wrong reference instead.
