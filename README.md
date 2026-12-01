# WiseStack

**Hierarchical, verifiable agent workflows for architects in Rhino.**

Give an agent an image, a brief, a scan or an existing model. WiseStack makes it write the rules before the geometry, build the building in small stages, measure every stage inside Rhino before it may say "done", and stop at gates where an architect decides. Every number in the model says how it is known: measured, inferred, assumed or unknown.

It is a plugin for Claude Code, Cursor (Grok Build) and Claude Desktop, in the shape of [pstack](https://github.com/cursor/plugins/tree/main/pstack): one router skill, playbooks, leaf skills, principles and subagents. It adds a small MCP server with the checks, and a Rhino script that measures the model. It works with whichever Rhino MCP you already use (McNeel RhinoAI or rhinomcp).

## Why

Architects using AI agents with Rhino keep reporting the same failures (sources in [docs/EVIDENCE.md](docs/EVIDENCE.md)):

- **"Done" when it isn't.** Agents report success when a script ran, not when the model is right. A 2026 study of CAD agents found 14% of "done" claims were silent failures. Making the agent read measurements before claiming cut that to about 3%.
- **The 70% problem.** Long builds drift, and fixing the last 30% breaks the first 70%.
- **Guesses become design.** One image in, one model out: wherever the image is silent, the agent fills the gap with the most typical answer, and nobody can tell which parts were seen and which were invented.
- **Image-to-3D gives triangle soup.** Unscaled, closed meshes with guessed backs. Useful as a reference, unusable as a deliverable.
- **No scale.** Images, videos and AI meshes have no units.
- **Cost.** Screenshot-heavy loops burn a day's quota in one conversation.
- **Lost work.** Agents that save over files, edit objects they did not create, or freeze the document.

WiseStack turns each of these into a rule that the tools enforce.

## How it works

```
evidence ──► rules (spec) ──► stage plan ──► build stage ──► snapshot ──► checks ──► PASS? ──► gate ──► next stage
 images        every value      site, mass,     idempotent      Rhino       measured     no: fix     person     ...
 brief         has a basis      floors, ...     script from     document    in Rhino     script,    approves       │
 scan          and a range                      the spec        as JSON                  rebuild                   ▼
 model                                                                                                    report + "what it can't do"
```

1. **Rules first.** The agent fills `wise.spec.yaml`: every parameter with a basis (`measured` from a named source, `inferred` or `assumed` with a range, or `unknown`). Unknowns block the rules gate until a person decides.
2. **Scale from evidence.** Two or more references that agree (tape lines, a mapped footprint, brick courses, a door). Outliers are rejected with the reason.
3. **Stages.** Site, massing, floors, envelope, openings, detail. Each stage has its own `WISE::` layer, an idempotent script that rebuilds it from the spec, and its own checks.
4. **Measure, then claim.** After each build the agent snapshots the Rhino document and runs the stage checks. Only PASS counts. INCONCLUSIVE is not a pass.
5. **Gates.** At the gates in the spec, the agent shows the checks, the assumptions, a same-camera overlay against the reference and an architect-critic's notes, then waits for the person.
6. **Report.** Every stage, every number and how it is known, open problems, approvals, cost, and a "what it can't do" section.

## Four workflows

| Workflow | Starts from | Ends with |
|---|---|---|
| `image-to-model` | Photos, sketches, renders | A scaled NURBS model, compared with the photo from its own camera |
| `text-to-model` | A written brief and a site boundary | Massing and floor plates that meet the brief's areas and heights |
| `scan-to-model` | A splat, a scan, a phone video or an AI mesh | A clean rebuild, with its deviation from the scan measured |
| `model-to-better-model` | An existing model | The same design, cleaner: closed solids, layers, tags, render-ready, outline unchanged |

## Checks

| Check | Fails when |
|---|---|
| `units` | Document units or tolerance differ from the spec |
| `parameters` | A value is outside its range, or an unknown is still open at a gate |
| `envelope` | The bounding box misses the measured footprint or height |
| `height` | The building is taller than the limit |
| `levels` | Slab levels are missing, or the floor-to-floor is off |
| `area` | Floor areas miss the brief's target |
| `closed_solids` | Open or invalid polysurfaces, naked or non-manifold edges |
| `supported` | Something floats |
| `clashes` | Box-against-box overlaps between selections |
| `nurbs_only` | A mesh sits outside the reference layers |
| `tagged` | An object has no stage, role or basis |
| `layers` | An object is off the layer standard |
| `change_budget` | A stage touched layers it was not allowed to touch |
| `invariants` | An upgrade moved the original outline |
| `deviation` | A rebuild sits too far from its reference scan |
| `silhouette` | The capture from the matched camera does not match the reference outline |
| `render_ready` | Missing materials or normals, or the mesh budget is blown |
| `clearance` | Two groups sit closer in plan than a route or pull-out space needs (default 0.9 m) |
| `textures` | A texture file is missing, sits in a cloud-only folder, or a textured material has a dark base (D5 renders it black) |

Every result also says what it does **not** test.

## Orchestration and learning (v0.3)

Everything the live run taught WiseStack, and what changed because of it: [docs/WHAT_WE_LEARNT.md](docs/WHAT_WE_LEARNT.md).


- **Blind verification.** `wise-orchestrator` checks every stage against the reference images, element by element, and writes the fixes, detail schedules and render briefs. Builders and asset scouts never learn it exists, the lead relays its fixes as plain revision requests (`playbooks/orchestration.md`). In the live run it caught what every numeric check had passed.
- **Real assets.** The asset stage imports downloaded SketchUp models as blocks in place of the proxies, isolates the product from files that carry extras, recolours to the reference palette and re-runs the plan checks on real sizes.
- **Learning.** `wise_lesson_add` logs every failure, fix, win and piece of the person's feedback as it happens, `wise_lessons_review` groups them by the part of WiseStack they would change, for the person to approve at handover (`learn-from-run`).
- **Clearance** ignores overhead elements with `max_z0`, so palm fronds and pendants don't block a floor route.

## Generators, assets and renderers (v0.2)

WiseStack now covers the steps around the model, where most hours were lost in real runs ([docs/FIELD_NOTES.md](docs/FIELD_NOTES.md)):

| Tool or skill | Does |
|---|---|
| `wise_asset_search`, `wise_texture_files`, `wise_asset_download` | CC0 textures, HDRIs and models from Poly Haven and ambientCG, Sketchfab with your token. Licence, hash and DirectX or OpenGL normals recorded. Manufacturer portals listed for manual download |
| `wise_uv_repeat` | Texture tile size from the real size, in model units |
| `wise_midjourney_parse`, `wise_record_generation` | Provenance sidecars for Midjourney, Higgsfield and D5 AI outputs: prompt, parameters, seed, references, cost |
| `wise_determinism_plan` | What is fixed, seeded or free in a run |
| `d5-workflow` | Rhino to D5 Lite without black textures or lost lights, and D5's agent CLI with plan, approval and receipt |
| `midjourney-workflow` | Images in as evidence, the final look out by geometry-first retexture. No automation of Midjourney |
| `higgsfield-workflow` | Extra camera angles, image-to-3D proxies, upscales and walkthroughs through the Higgsfield MCP, priced first |
| `interior-from-midjourney` playbook | A Midjourney room to a camera-matched Rhino model, then a render |

**Determinism, used on purpose.** Geometry, checks, cameras, materials and downloads are fixed: same spec in, same model out. Generators that take a seed are seeded and logged. Concept images vary freely, then the chosen one is frozen with a sidecar before anything is built from it.

## Install

You need Python 3.10+, Rhino 8 or 9, and an AI app that speaks MCP (Claude Code, Claude Desktop, Cursor).

### Quick setup

| Step | What | Command |
|---|---|---|
| 1 | Get WiseStack | `git clone https://github.com/gideon-wise/wisestack && cd wisestack` |
| 2 | Install (macOS, Linux) | `./install.sh` |
| 2 | Install (Windows) | `.\install.ps1` |
| 3 | Check everything | `wise doctor` (prints OK or FIX per line, with the fix) |
| 4 | Connect your AI app | `wise setup claude-code`, `wise setup claude-desktop` or `wise setup cursor` (prints the exact command or config to paste) |
| 5 | Connect Rhino | [WiseRhino MCP](https://github.com/gideon-wise/wise-rhino-mcp) (works offline), or one of the other options below |
| 6 | First run | open a saved working copy of a Rhino file, then `/wise-setup` in your AI app |

If `wise` isn't found after install, use `.venv/bin/python -m wise.cli` (macOS, Linux) or `.venv\Scripts\python -m wise.cli` (Windows).

### Claude Code as a plugin (skills, agents, commands and the MCP server in one)

| Step | Command |
|---|---|
| Add the marketplace | `/plugin marketplace add gideon-wise/wisestack` |
| Install | `/plugin install wisestack@wisestack` |
| Check | `/wise-setup` |

The plugin starts the `wisestack` MCP server with [uv](https://docs.astral.sh/uv/). Without uv, run `wise setup claude-code` and use the plain-Python command it prints.

### Connect Rhino (pick one)

| Option | Works with | Internet for Rhino | Set up |
|---|---|---|---|
| **WiseRhino MCP** (recommended) | Rhino 8 or newer, Windows or Mac | Not needed | [github.com/gideon-wise/wise-rhino-mcp](https://github.com/gideon-wise/wise-rhino-mcp): unzip, `_-RunPythonScript <folder>\rhino\start_listener.py` in Rhino, then `claude mcp add wise-rhino -- python <folder>\server\wise_rhino_mcp.py` |
| McNeel RhinoAI | Rhino 9 (built in), Rhino 8 with the "Rhino-MCP-Platform" plug-in | Check McNeel's docs | Install from the Package Manager, start its server, add it to your AI app |
| rhinomcp | Rhino 7 or 8 | Needs `uvx` to download it once | `uvx rhinomcp`, plus its Rhino plug-in |
| No MCP | Rhino 8 | Not needed | Run the stage scripts with `_-RunPythonScript <path>`. Keep script paths free of spaces |

WiseStack's Rhino snippets run through whichever you choose. With WiseRhino MCP they go through `rhino_run_python` or `rhino_run_file`.

## Commands

### In your AI app (Claude Code slash commands)

| Task | Command |
|---|---|
| Start or resume a run | `/wise <what to model>` |
| Check the install and Rhino, then preflight | `/wise-setup` |
| Preflight the open Rhino file | `/wise-preflight` |
| Where the run is | `/wise-status` |
| Build or rebuild one stage | `/wise-build <stage>` |
| Verify against the reference images | `/wise-verify [stage or render]` |
| Present a gate for your decision | `/wise-gate` |
| Find and place real furniture and decor | `/wise-assets [items]` |
| Render and verify | `/wise-render [views]` |
| Write the report | `/wise-report` |
| Review lessons and improve WiseStack | `/wise-learn` |

If another plugin uses the same name, prefix it: `/wisestack:wise-status`. In Cursor and Claude Desktop, ask in plain words ("run the WiseStack preflight"). The same skills and MCP tools are used.

### In a terminal (`wise` CLI)

| Task | Command |
|---|---|
| Check the install | `wise doctor` |
| Print the connection config | `wise setup <claude-code / claude-desktop / cursor>` |
| Start a project | `wise init <folder> --workflow <image-to-model / text-to-model / scan-to-model / model-to-better-model / interior-from-image>` |
| Check the spec | `wise validate <spec>` |
| Make spec.json for Rhino scripts | `wise compile <spec>` |
| Check a stage | `wise check <spec> <stage> <snapshot> --project <folder>` |
| What changed between snapshots | `wise diff <before> <after>` |
| Combine scale references | `wise scale <refs.json>` |
| Compare a capture with a reference | `wise compare <reference.png> <capture.png> --overlay out.png` |
| Where the run is | `wise status <folder> <spec>` |
| Ledger | `wise ledger <folder> show` or `wise ledger <folder> tsv` |
| Report | `wise report <folder> <spec>` |
| Group lessons | `wise lessons <folder>` |

`wise check` exits 0 only on PASS, so it works in scripts and CI.

## Try it without Rhino

```bash
pip install pyyaml numpy pillow
python -m unittest tests/test_wise.py       # 39 tests
python examples/run_demo.py                 # a full run on synthetic snapshots
```

The demo walks the Royal Docks mill example through every stage: an unknown blocks the rules gate, a 9-storey misread fails the massing, a floating column fails the floors, and the silhouette check passes against the photo outline. Its report is in `examples/royal-docks-mill/.wise/REPORT.md`.

## A live run

`examples/midjourney-interior` is a recorded run in Rhino 8.18: a Midjourney living-dining room to a scaled, camera-matched model in five stages. The preflight failed on a 0.01 m tolerance, the shell, joinery and furniture passed their checks, and the camera match failed by 0.001 IoU after one measured correction, so the gate went to the person instead of being tuned to pass.

## Layout

```
install.sh, install.ps1    one-step install, then `wise doctor`
commands/                  short slash commands (/wise, /wise-setup, /wise-status, ...)
skills/wise-mode/          router skill, worker contract, playbooks
skills/<leaf>/             rules-first, scale-from-evidence, stage-plan, measure-then-claim, ...
skills/principle-*/        eight short principles, cited by name
agents/                    wise-builder, wise-checker, wise-critic
server/wise_server.py      MCP server (18 tools): spec, Rhino snippets, checks, scale, compare, ledger, report, assets, provenance
rhino/wise_rhino.py        runs in Rhino: preflight, snapshot, capture, checkpoint, tag, clear_stage, deviation
wise/                      checks, scale, image comparison, ledger, report, assets, provenance (pure Python, tested)
docs/FIELD_NOTES.md        problems from real runs and the rule each one became
templates/                 one spec per workflow
examples/royal-docks-mill/ a worked example with stage scripts
examples/midjourney-interior/ a live run in Rhino 8: Midjourney room to a camera-matched model
```

## What it can't do

- It does not make the agent better at 3D. It makes the agent's mistakes visible, measured and fixable before they reach you.
- Checks are mostly bounding-box and topology tests. They catch wrong sizes, missing levels, floating parts, open solids and outline drift. They do not test structure, fire, daylight or compliance.
- The silhouette check is only as good as the camera match.
- `wise_rhino.py` targets RhinoCommon in Rhino 8 and 9. It has not been run against every Rhino build or every Rhino MCP. Run the preflight and one snapshot on your setup first.
- A study model is not a measured survey. The report says so, every time.

## Credits

The plugin structure follows pstack by Lauren Tan (poteto), MIT. Several methods are drawn from public posts by architects working with AI agents, especially Chiang Ning (measured checks, scale from known modules, "what it can't do") and June Chow (rules before geometry, labelling what is seen, inferred and unknown, the one-change test). No affiliation or endorsement is implied. Problem evidence comes from the McNeel forum and other public sources listed in [docs/EVIDENCE.md](docs/EVIDENCE.md).

MIT licence. Built by Gideon Wise, with AI agents, the way WiseStack asks agents to work.
