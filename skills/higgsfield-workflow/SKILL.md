---
name: higgsfield-workflow
description: Using the Higgsfield MCP from WiseStack: extra camera angles for reconstruction, image-to-3D proxies (Tripo, Hunyuan, Meshy), upscaling, background removal, video walkthroughs, with cost preflight, seeds and licence care.
disable-model-invocation: true
---

# Higgsfield workflow

Higgsfield is a paid, credit-based generation service with an MCP connector. Treat every call as spend, and every output as inferred evidence or a proxy.

## When to use it

| Need | Tool | Notes |
|---|---|---|
| More views of the same space before 3D reconstruction | `generate_image` with the 3D Jutsu angles model | New camera angles from one image. Then image-to-3D with several views. |
| Furniture or object proxy from a photo | `generate_3d` with Tripo (auto-size, quad) or Hunyuan geometry-only | Views must be in the model's order: Tripo front, left, back, right. Hunyuan front, back, left, right. |
| Single object lift | SAM 3D | Pass a seed. |
| Clean product cut-out for a reference | `remove_background` | |
| Upscale a render or reference | `upscale_image` | Needs the source size. |
| Walkthrough film from approved stills | `generate_video` (Seedance) with start and end frames | Drive it with a Rhino or D5 camera move. Keep the geometry from the model, not the video. |

## Rules

1. **Price first.** Run the cost estimate (`estimate_*_cost` or `get_cost`) and show it. Spend past the budget in the spec needs the person's yes.
2. **Seed everything that takes a seed**, and log model id, prompt, seed and references with `wise_record_generation`. Seeds repeat on the same model version only.
3. **Outputs go on `WISE::REF_higgsfield`.** A generated mesh is a proxy: scale it with `scale-from-evidence`, check it with `deviation` or replace it with a modelled or downloaded object before handover.
4. **Never upload confidential client drawings or renders** without the client's consent. The service's terms may let it reuse inputs and outputs.
5. Free plans are not for commercial use.
