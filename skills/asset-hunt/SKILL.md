---
name: asset-hunt
description: Find, license-check, download and place furniture models, PBR textures and HDRIs for a Rhino interior or exterior: Poly Haven, ambientCG, Sketchfab, manufacturers, Higgsfield image-to-3D as a last resort.
disable-model-invocation: true
---

# Asset hunt

The goal is the right object at the right size with a licence you can show the client, not the first free model.

## Order of preference

1. **The real product.** If the reference shows an identifiable product the client will buy, list the manufacturer page for the person to download by hand (pCon, BIMobject, the brand's professional portal). Never scrape these.
2. **CC0 libraries with APIs.** `wise_asset_search` over Poly Haven (models, textures, HDRIs) and ambientCG (textures). Credit "Powered by Poly Haven".
3. **Sketchfab** CC0 or CC-BY, filtered by face count. Downloads need the person's token. Keep the attribution line with the asset.
4. **Blendkit** through its Rhino add-on (needs Blender installed).
5. **Generate** with Higgsfield image-to-3D (`higgsfield-workflow`) only for one-off objects that do not exist anywhere. It is a proxy, not a product.

## Searching well (3D Warehouse and the rest)

- Search each object 4 to 6 ways: the generic name, trade terms ("sectional", "chaise", "tub chair", "racetrack table"), likely real products (Minotti Andersen, Poliform Concorde), and colour or material words.
- Open 4 to 8 results per object. Record title, author, link, faces, file size, dimensions, materials, real product or not, and a 1 to 5 match score with one reason. Shape and size first, finish second.
- Keep 2 or 3 picks per object in `assets/<source>/<NN_item>/` with a `manifest.json`. Hand big hunts to the `wise-asset-scout` agent.
- Downloads from a browser agent can land outside the project. Confirm the first file landed before clicking the rest.

## Every asset

- Download to a **local** folder inside the project (`assets/`), not a cloud-only path. OneDrive placeholders and other-PC paths render black in D5.
- `wise_asset_download` pins the url, hash and licence in a sidecar.
- Check the size against the brief or a standard (sofa seat 0.42 to 0.45 m, dining table 0.74 to 0.76 m, chair seat 0.45 m). Scale the asset, never the room.
- Import OBJ exported Z-up in metres at scale 1, with "Map Y to Z" off, into a metres document. Check one dimension after import.
- Place as a **block** on `WISE::S*_furniture`, tagged `wise.role=furniture`, `wise.basis=assumed`, `wise.source=<asset id>`.
- Budget polygons: proxies over 200k faces need a reason.

## Textures

- Pick the real-world size from the source (ambientCG lists it) and set mapping with `wise_uv_repeat`.
- For D5 pick the **DirectX** normal map (`nor_dx`, `NormalDX`). For Rhino viewport or Blender pick OpenGL. Record which in the material name, for example `oak_floor_2k_DX`.
- Textured materials get a **white** base colour, or D5 renders them black.
