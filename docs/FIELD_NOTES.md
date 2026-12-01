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
