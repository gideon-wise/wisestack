---
name: d5-workflow
description: Rhino to D5 Lite or D5 Render without black textures or lost lights: install rules, what syncs, emissive instead of Rhino lights, DirectX normals, the 1 m test cube, CLI automation with plan and approval, seeded AI generation.
disable-model-invocation: true
---

# D5 workflow

## Set up once

- Install D5 Lite for Rhino from the D5 Launcher. Uninstall any legacy D5 LiveSync or Sync plug-in first. Lite and D5 Render cannot run at the same time.
- Laptops with two GPUs: set Rhino to "High performance" in Windows Graphics settings so Lite runs on the RTX card. On 8 GB VRAM use 2K textures, proxies and HDRIs of 4K or less, and close Rhino's Raytraced viewports.
- Start Lite from Rhino (`D5Lite` or `_D5LiteStart`). Keep the .3dm and every texture on a local disk.

## What carries over, and what does not

| Rhino | In D5 Lite |
|---|---|
| Materials with a D5 template, or Glass, Metal, Emission, Paint, Plastic | Mapped to D5 types |
| Texture mapping set in Rhino | Kept (one mapping channel per material) |
| Point, spot, linear, rectangular lights | Mapped, intensity 1:1 (version dependent) |
| Directional lights, IES profiles | Not supported |
| HDRI, exposure, effects | Only through Scene List, "Send Scenes", not model sync |

Field note: in past runs Rhino lights did not reach D5 Lite at all. Use **emissive materials** for lamps and cove lighting (D5 reads Rhino's emission multiplier live), and an emissive material with intensity 0 renders black.

## Before the first render

1. Run the `textures` check: every texture file exists locally, textured materials have a white base.
2. **1 m test cube** per material on `WISE::TEST`. Render once. Measure the texture repeat. Fix mapping in Rhino, not in D5, so the next sync keeps it.
3. **Normals**: D5 uses DirectX. Download DX maps or flip green. Test one material lit from the side: bumps must not read as dents.
4. Interiors: manual exposure, 2-point perspective, 35 to 50 mm, rectangle fill lights near windows, path tracing. Approve stills before any long render.

## Automation

- D5 ships a local CLI for agents (`D5LiteWorkflowCli.exe`, beta, no MCP needed). Pattern: write a workflow JSON, `workflow plan`, show the plan to the person, then `workflow execute --approve-plan <digest> --receipt <file>`. List operations from the CLI's own help or its bundled skill. Do not assume operation names.
- Camera align and screenshot were safe in past runs. Material patches needed the person's approval and D5's material editor open.
- Modelling operations through the CLI are SketchUp only. On Rhino it drives Lite.

## AI generation in Lite

Seeded, not free: turn on **Fixed Seed**, push **Structure Weight** towards Accurate, keep prompts short, and record seed and settings with `wise_record_generation`. Use it for atmosphere studies, never to change the design.

## Quick looks in Rhino Render (Cycles) before D5

Field-tested on an RTX 5070 laptop, 1472 x 824, 50 samples with denoise, about 13 s a frame:
- **Emissive discs don't light a room.** Small glowing trims made a black frame. Add real lights: spots under each downlight, washers aimed at the walls, points under a pendant, one bounce fill.
- **Light Intensity is not photometric.** Keep every strength relative to one downlight = 1.0, multiplied by a single `BASE`, and tune `BASE` on a 50-sample test. In the run, 2.0 burnt the frame out and 0.2 read like the dusk reference.
- **2700 K as RGB (255,180,110) reads saturated orange.** (255,205,160) read warm without the cast.
- **Lights blocked by geometry:** a point light inside a closed opaque globe, or an area light half inside the ceiling slab, does nothing. Make the globe translucent and keep emitters clear of solids.
- **An area light's emitting face reflects in glass.** Point the fill up at the ceiling as a bounce.
- **Flush downlights:** a dark baffle ring with a 38 mm emissive lens in the ceiling plane, and the spot just below it. Nothing hangs below the ceiling.
- **Pale dusk sky:** about (180,191,204) on the backdrop, not a saturated blue.
- Have the orchestrator measure a render against the reference (median brightness, key surfaces) and write a render checklist before you tune by eye.
