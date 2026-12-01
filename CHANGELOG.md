# Changelog

## 0.3.0 (1 Dec 2026)
Built during a full live run in Rhino 8: one Midjourney interior taken to a scaled, camera-matched, furnished and rendered model over nine reviewed rounds. Details in `docs/WHAT_WE_LEARNT.md`.

- **Blind orchestration.** New `wise-orchestrator` agent checks each stage against the reference element by element. Builders and scouts never see it. Fixes reach them as neutral revision requests.
- **Detail schedule and render brief** written by the orchestrator: what to model, what to download, and how to light it.
- **Assets.** New `wise-asset-scout` agent and S6 asset stage: import real SketchUp products as blocks, isolate the product, recolour by material, re-run plan checks on real sizes.
- **Checks.** `clearance` (with `max_z0` for overhead items) and glazing see-through for interiors. The change budget now compares with a snapshot taken just before each build.
- **Rendering.** Real lights on one `BASE` strength, flush downlight trims, a bounce fill. The model is saved as its own file before any render.
- **Learning.** `wise_lesson_add` and `wise_lessons_review`, and the learn-from-run skill. 46 lessons logged in the worked example.
- **Setup.** `wise doctor`, `wise setup <app>`, `wise status`, install scripts, slash commands, a Claude Code marketplace entry and a Cursor / Grok Build plugin manifest.
- **Rhino connection.** WiseRhino MCP recommended (separate repo, works offline).

## 0.2.0
Tools for Higgsfield, asset search, D5 and Midjourney workflows. Determinism classes. Camera match and texture checks.

## 0.1.0
First release: spec, stages, checks, ledger and report for hierarchical, verifiable Rhino workflows.
