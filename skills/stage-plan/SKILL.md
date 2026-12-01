---
name: stage-plan
description: Break a building into an ordered set of verifiable stages, each with its own layer, idempotent build script and checks, so long builds do not drift.
disable-model-invocation: true
---

# Stage plan

Agents get about 70% of a long build right, and patching the rest breaks the 70%. Small stages with their own checks stop the drift.

## The default hierarchy

| Stage | Holds | Typical checks |
|---|---|---|
| S0 preflight | units, tolerance, baseline | units |
| S1 rules | the spec | parameters |
| S2 site and massing | boundary, volumes | envelope, height, closed_solids, tagged |
| S3 floors and structure | slabs, cores, columns | levels, supported, area |
| S4 envelope | walls, roof | closed_solids, clashes |
| S5 openings | windows, doors | count, clashes, nurbs_only |
| S6 detail | ornament, mullions, furniture | change_budget, clashes |
| S7 compare | captures | silhouette |
| S8 handover | everything | tagged, layers, render_ready |

Merge or split stages to fit the project, but keep each stage small enough that one person can judge it from one table and one image.

## Each stage

- One layer: `WISE::<stage id>`.
- One script in `.wise/build/<stage id>.py` that calls `clear_stage`, reads `wise.spec.json`, builds, tags. Copy the pattern in `examples/royal-docks-mill/build/`. Run it with the `run_stage` snippet.
- Its checks in the spec. At least one check that would fail if the stage were wrong.
- A snapshot after building and a checkpoint after PASS.

## Order

Riskiest unknowns first. Anything a later stage depends on (levels, grid, footprint) comes before anything that depends on it. Detail comes last, because detail is cheap to change and expensive to throw away.
