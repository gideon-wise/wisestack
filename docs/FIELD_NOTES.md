# Field notes

Problems that cost real hours on real runs (Windows 11, Rhino 8.18, D5 Lite, Midjourney V8, Higgsfield), and the rule WiseStack now enforces for each. Sources: the author's own runs with Claude Code and ChatGPT on interior and exterior projects, plus vendor docs.

## Connecting to Rhino

| Problem | Rule | Where |
|---|---|---|
| Scripts written for Python 3 failed in the bridge | Bridge scripts run IronPython 2.7. `wise_rhino.py` works in both. No f-strings in Rhino code | `rhino-connection`, `rhino-script-guard` |
| A timeout was read as a failure and the script was resent, duplicating geometry | A timeout is not a failure. Fetch the result by id. Every stage clears its own tagged objects first, so a rerun cannot duplicate | `rhino-connection`, `principle-rebuild-dont-patch` |
| Mutating calls hung for minutes on a 300 MB file | Turn automatic snapshots off for big files and take explicit `checkpoint` copies | `rhino-connection` |
| Auth token rejected after Rhino restarted | `AIBridgeStop` then `AIBridge`. Never print the token | `rhino-connection` |
| Capture came from the wrong viewport | Never assume "Perspective" exists. Restore a WiseStack named view, restore the camera after | `overlay-check` |
| Agent saved over the working file | `checkpoint` writes a copy without changing the document path | `principle-never-touch-the-only-copy` |
| A new metres document had 0.01 m tolerance | Preflight `units` check with `max_tolerance`. Change it only on an empty untitled file, otherwise ask | live run, Dec 2026 |
| `_-RunPythonScript` with a pasted path containing spaces never ran | Rhino's command line reads a pasted space as Enter. Keep launchers in a folder without spaces | `rhino-connection` |
| A topmost result window took keyboard focus, typed commands vanished | Click the command line before typing | `rhino-connection` |
| Bridge client hung between calls | Connect and call inside one event loop. Use the bridge's own python.exe. PowerShell with login off, cmd.exe as fallback | `rhino-connection` |
| "IsValid" was read as "clash-free" | Separate `closed_solids`, `clashes` and `render_ready` checks | `measure-then-claim` |
| Opening Rhino to the internet was suggested to fetch assets | Keep Rhino's firewall block. Assets download outside Rhino | `asset-hunt` |

## Modelling from a generated image

| Problem | Rule | Where |
|---|---|---|
| Room proportions guessed from one Midjourney image | Scale from two or more standard objects that agree. Everything read off the image is `inferred` | `scale-from-evidence`, `midjourney-workflow` |
| An interior silhouette check always passed | From inside a room everything is foreground. Compare the see-through area of the glazing instead | `examples/midjourney-interior` |
| Tuning the camera until a threshold passed | One correction per measured signal, then the gate goes to the person | `principle-ask-what-the-check-misses` |
| The room was the right shape from the camera but far too tight in plan (architect's review) | One image cannot fix the plan outside its view. Cross-check scale on standard furniture, then widen the plan on the architect's judgement, label it `assumed`, and keep routes with the `clearance` check | `examples/midjourney-interior` rev 2 |
| Every element read off the image sat 0.15 m to one side | Measure image offsets from the image centre (the camera axis of a straight-ahead camera), not from a guessed vanishing point | `overlay-check` |
| A stage failed its change budget after an earlier stage was rebuilt | Compare with a snapshot taken just before the build, not with the previous stage's snapshot | `wise_run.py` |
| Furniture floated or sank after import | `supported` check. OBJ exported Z-up in metres, imported at scale 1 into a metres document | `asset-hunt` |
| AI meshes used as final furniture | Meshes go on `WISE::REF`. Blocks or downloaded products are the deliverable | `mesh-is-a-reference` |

## Assets

| Problem | Rule | Where |
|---|---|---|
| Textures rendered black in D5 | Local paths only (no OneDrive placeholders or other-PC paths), white base colour on textured materials. `textures` check | `asset-hunt`, `d5-workflow` |
| Bumps read as dents | D5 uses DirectX normals. Pick `nor_dx` or flip green, and record the convention | `asset-hunt` |
| Wood grain 10x too big | Real size from the source, `wise_uv_repeat`, 1 m test cube | `d5-workflow` |
| Unclear licence on a client render | Licence and attribution in a sidecar for every download | `wise_asset_download` |

## D5

| Problem | Rule | Where |
|---|---|---|
| Rhino lights missing in D5 Lite | Emissive materials for lamps and coves | `d5-workflow` |
| Lite would not start next to D5 Render | Run one at a time | `d5-workflow` |
| Lite ran on the integrated GPU | Set Rhino to "High performance" in Windows Graphics settings | `d5-workflow` |
| AI generation changed every time | Fixed Seed on, Structure Weight towards Accurate, logged | `determinism` |

## Midjourney and Higgsfield

| Problem | Rule | Where |
|---|---|---|
| Different views of "the same room" did not match | Geometry first: clay captures from named views, then Retexture with one sref, seed and `--raw` | `midjourney-workflow` |
| Lost the prompt and seed of the hero image | `wise_midjourney_parse` plus a sidecar the moment an image enters the project | `provenance.py` |
| Credits burned on retries | Estimate cost first, budget in the spec, approval past it | `higgsfield-workflow` |

## Asset hunting on 3D Warehouse

| Problem | Rule | Where |
|---|---|---|
| One search per object found generic, low-fidelity models | Search each object 4 to 6 ways: generic name, trade terms, real product names, colour and material words. Open 4 to 8 results and record faces, size, dimensions, materials and whether it is a real product | `asset-hunt`, agent `wise-asset-scout` |
| The best shape came in the wrong colour | Score shape and size first, finish second. Re-material in Rhino | `asset-hunt` |
| Files carried extra geometry or the wrong units | Flag it in the manifest. Import into a scratch layer, check one dimension, delete extras before placing | `asset-hunt` |
| A browser agent clicked Download but nobody could see where the file went | Downloads from the built-in browser land outside the connected folders. Confirm the first file before clicking the rest, or have the person download from the manifest links | live run, Dec 2026 |

## Lessons from the Nando's hybrid pipeline (Codex, Nov 2026)

| Pattern | What WiseStack takes from it |
|---|---|
| Workers never learn they are audited, and fixes come back as a neutral "revision request" | `wise-builder` gets only its task. `wise-checker` gets the artefact, the evidence and the stage spec, never the builder's reasoning |
| Canaries: the lead plants one known error in the auditor's copy to test the auditor | Before trusting a new check, run it once on a snapshot with a planted fault (a floating chair, a missing slab). A check that misses it is not used |
| Escalation ladder: cheap model, then stronger model, then a person | Two failed patches on a stage, rebuild from the rules. Still failing, it goes to the person |
| 6-up contact sheets and file paths instead of pasted content | Numbers every stage, pictures only at gates, paths not pixels |
| Cut-out objects on clean backgrounds before image-to-3D (the `tripo_upload` set) | `higgsfield-workflow`: remove the background first, one object per image |

## Live run, rounds 3 to 8 (curtain wall, orchestrator, real assets, renders)

| Problem | Rule | Where |
|---|---|---|
| Numeric checks passed a mullion grid 0.18 m off, a 2.8 m deep sofa, frames twice too thick and five missing items | A blind orchestrator verifies element by element against the reference; builders never know it exists | `playbooks/orchestration.md`, agent `wise-orchestrator` |
| A threshold passed by 0.004 with heavy frames across the focal area | A numeric pass is not a design pass; the orchestrator can still send it back | `wise-orchestrator` |
| Palm fronds 1.15 m above the chairs failed the clearance check | Plan clearance ignores anything whose underside is above `max_z0` | `check:clearance` |
| First render black, second burnt orange, Rhino closed once mid-render | Real lights, one `BASE` constant, softened 2700 K, emitters clear of solids, fill as an up-bounce, save before render | `d5-workflow` |
| A table file came with 8 chairs; a chair file was a 4 m sheet of variants | Isolate the piece or cluster closest to the target size | `asset-hunt` |
| Downloaded finishes (red velvet, grey stone) broke the palette | Recolour by material keywords on import | `asset-hunt` |
| Downloads were invisible to the agent until the person granted the Downloads folder | Ask once with a clear reason, copy with `cp -n`, and check `.tmp` files by header | `asset-hunt` |
| The person's clipboard pasted into Rhino; a locked screen stopped screen control | Short typed commands; do cloud work while the screen is locked | `rhino-connection` |
| Wall detailing was missing and nobody had listed it | The orchestrator writes a detail schedule: MODEL items with build notes, DOWNLOAD items with search terms, each prioritised | `DETAIL_SCHEDULE.md` in the example |
