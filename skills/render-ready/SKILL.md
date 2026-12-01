---
name: render-ready
description: Prepare a WiseStack model for D5, Enscape or V-Ray: materials by layer, normals, mesh budget, mapping scale checked on a known size, and a verification loop instead of hoping.
disable-model-invocation: true
---

# Render ready

1. Run `render_ready` on the final snapshot: every object has a material, meshes have normals, total mesh faces under budget.
2. Materials by layer where possible, so a renderer's material swap stays consistent.
3. **Mapping scale.** Put a 1 m test cube with each texture on `WISE::TEST`. Render it once in D5 or Enscape. Measure the texture repeat on the render. Fix the mapping in Rhino, not in the renderer, so the next sync keeps it.
4. **Normal maps.** Renderers differ (OpenGL vs DirectX green channel). Test one material with an obvious relief, lit from one side, and flip the green channel if bumps read as dents.
5. Keep the furniture and planting from libraries as blocks, not imported meshes on building layers.
6. LiveSync or export only after the stage checks pass. A render of a wrong model is the most expensive way to find the error.
