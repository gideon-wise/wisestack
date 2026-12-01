# Interior (or exterior) from a Midjourney image

Goal: a scaled Rhino model of the room in the image, camera-matched, then a render or Midjourney look that keeps the model's geometry.

Determinism plan: the image is **free** evidence, frozen with a sidecar. Geometry, camera, materials and downloads are **fixed**. Any generator after that is **seeded** and logged.

1. **Preflight** (`preflight.md`, `rhino-connection`). Empty or saved working copy. Units metres or millimetres.
2. **Freeze the evidence.** `wise_midjourney_parse` the file, `wise_record_generation` with what the person knows (prompt, seed, job id). High chaos: concept only.
3. **Read the room.** One-point or two-point? Mark the vanishing point. List every object with its standard size and basis: `inferred` from the picture, `assumed` from standards, `unknown` where hidden.
4. **Scale** from two or more standard objects that agree (`scale-from-evidence`): chair seat 0.45 m, dining table 0.75 m, door 2.1 m, sofa seat 0.42 m.
5. **Rules gate.** Room width, depth, height, openings, furniture list. The person approves before any geometry.
6. **Stages**, each an idempotent script with checks:
   - S1 shell: floor, walls, ceiling, glazing opening. Checks: units, envelope, closed_solids, levels.
   - S2 ceiling detail and joinery (coffers, panelling, shelving).
   - S3 furniture proxies as blocks, or downloaded assets (`asset-hunt`). Checks: supported, clashes, tagged.
   - S4 camera: match the image's eye level (about 1.5 to 1.6 m for a standing view) and lens, then save a named view.
7. **Gate: same-camera overlay.** Capture from the named view with a transparent background. Inside a room everything is foreground, so compare the see-through area of the glazing (E1 mask against the capture's empty pixels), not the whole frame. Show E1, the capture and the overlay side by side. One correction per measured signal, then the person decides.
8. **Materials** (`asset-hunt`, `d5-workflow`): CC0 textures, DirectX normals, white base, local paths. `textures` and `render_ready` checks pass.
9. **Look.** Either D5 Lite (fixed exposure, emissive lamps) or Midjourney Retexture on clay captures (`midjourney-workflow`), seeded and logged. Optional Higgsfield walkthrough from approved stills.
10. **Report** with what it can't do: sizes are inferred from a generated image, not measured.
