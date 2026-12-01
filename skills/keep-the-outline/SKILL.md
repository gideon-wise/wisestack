---
name: keep-the-outline
description: For model-to-better-model work: decide what must not change, snapshot a baseline, upgrade only on new layers, and prove the outline survived with invariants and same-camera comparisons.
disable-model-invocation: true
---

# Keep the outline

Asked to improve a model, an agent will often redesign it. Raising a roof to match drawings can make the building look squat. The rule is: keep the outline, upgrade detail only, and show every change next to the original from the same camera.

1. Baseline snapshot and 3 named-view captures before anything changes.
2. Write the fixed list: footprint, heights, roofline, opening positions, origin. Write the free list: solids, layers, names, materials, detail.
3. Every stage runs `invariants` against the baseline and `change_budget` limited to `WISE::*` layers.
4. Original objects are hidden, never deleted, and never edited in place.
5. Changes that the drawings demand but that move the outline are a decision for the person. List them at the gate with the before and after numbers.
