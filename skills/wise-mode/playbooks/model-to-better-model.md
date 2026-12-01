### Model to better model. "Keep the outline. Upgrade detail only."

An agent asked to "fix the model" will often change the design. This playbook stops that.

1. Preflight. Snapshot the file as `S0_baseline` and capture 3 fixed named views (front, side, aerial) as the before images. Checkpoint a copy.
2. **Audit, change nothing.** Snapshot checks on the original: closed solids, meshes, layers, naming, units, floating objects, overlaps. Rank problems by impact. Stage S0_audit must pass `change_budget` with zero changes.
3. **Rules** (`keep-the-outline`): list what stays fixed (outline, heights, openings positions, origin) and what may change (detail, layer structure, solids, materials). **Gate S1_rules**: the person approves the list.
4. **Upgrade on new layers.** Rebuild weak parts as tagged NURBS on `WISE::` layers. Hide, never delete, the originals. `change_budget` allows only `WISE::*`.
5. `invariants` against the baseline after every stage. Any outline change fails, however good it looks.
6. **Before and after from the same cameras.** Capture the 3 named views, run the silhouette check against the before images, make overlays. **Gate**.
7. Handover with a change list: every original object, what replaced it, and why.
