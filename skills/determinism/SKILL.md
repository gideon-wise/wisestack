---
name: determinism
description: Decide what in a WiseStack run must be deterministic, what is seeded, and what may vary freely, freeze free results before they become evidence, and log everything needed to reproduce.
disable-model-invocation: true
---

# Determinism

Use determinism where correctness matters and variation where taste matters. Never the other way round.

## Three classes

| Class | Means | Use it for |
|---|---|---|
| **Fixed** | Same input, same output, every time | Rhino geometry from stage scripts, checks, scale, areas, cameras (named views as JSON), material assignments and normal convention, downloads pinned by id and hash, D5 exposure and sun |
| **Seeded** | Repeatable on the same model version, may drift across versions | Higgsfield image-to-3D, D5 Lite AI generation with Fixed Seed, Midjourney retexture for the final look |
| **Free** | Deliberate variation | Concept images, moodboards, material exploration, video takes |

`wise_determinism_plan` prints the full table.

## Rules

1. **Explore free, then freeze.** Generate options widely, pick one with the person, save it with a sidecar, and only then let it act as evidence.
2. **Nothing free feeds geometry directly.** A generated image is read for proportions and look. Dimensions come from the rules and checks.
3. **Seed what you can, log what you cannot.** Model id and version, prompt, every parameter, seed or "unset", reference hashes, cost.
4. **Random in geometry needs a seed in the spec.** A Grasshopper Random component or a scattered planting script reads its seed from `spec.json`.
5. **Rerun to prove it.** Before handover, rebuild one stage from scratch and compare snapshots (`wise_diff`): a fixed stage must come back identical.
