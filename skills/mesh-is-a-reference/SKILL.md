---
name: mesh-is-a-reference
description: How to use image-to-3D meshes (TRELLIS, Hunyuan3D, Tripo, Rodin, Meshy), splats and scans in a Rhino workflow: as scaled references to rebuild from, never as the deliverable.
disable-model-invocation: true
---

# A mesh is a reference

Better-looking triangle soup is still triangle soup. Generated meshes are unscaled, closed blobs with guessed hidden sides, near-straight edges and no parts. They are useful for proportion and massing, and as a check, never as the model.

1. Import to `WISE::REF_<source>`. Lock the layer.
2. Scale and level it with `scale-from-evidence` before reading anything off it.
3. Read dimensions off slices and log them as `measured (from mesh slice)`. The mesh itself is `inferred` evidence: the generator guessed it.
4. Rebuild architecture as NURBS by stage: planar walls, level slabs, regular openings, straight mullions.
5. Measure the rebuild against the mesh with `deviation`. Large deviation is a question, not an error: either the rebuild is wrong or the generator invented something. Decide which, and log it.
6. Multi-view generation (several views of the same building) beats single-image generation. Generate the extra views first if you can.

## Licences

Check the generator's licence before using its output commercially. Hunyuan3D 2.x open weights exclude the UK, EU and South Korea in their licence. TRELLIS.2 is MIT. Hosted APIs (Tripo, Rodin, Meshy) need a paid plan for commercial use.
