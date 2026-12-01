# Reuse London 01, Royal Docks mill

Workflow: image-to-model · Units: Meters

**Goal.** A Rhino NURBS model of the existing mill, at real scale, ready to test an adaptive reuse scheme.

## Stages

| Stage | Goal | Verdict | Gate | Not tested |
| --- | --- | --- | --- | --- |
| S0_preflight | Document units, tolerance and layer tree are right before modelling | PASS |  | Whether numbers typed into scripts used the same units. |
| S1_rules | Every value has a basis and a range; unknowns decided or accepted | PASS | yes | Whether the measured values were measured correctly. |
| S2_massing | One closed solid per volume, at the measured footprint and inferred height | PASS | yes | Rotated footprints unless orient_free is set.; Self-intersections inside a closed solid.; Shape inside the box, only its extents. |
| S3_floors | Slabs at every level, nothing floating | PASS |  | Slab thickness and soffit levels.; Structural adequacy.; Support for objects whose box overlaps but whose surfaces do not touch. |
| S4_openings | Openings cut in rows that match the photo, NURBS only | PASS |  | Changes to document settings, views and materials.; Quality of the NURBS surfaces themselves.; Self-intersections inside a closed solid. |
| S5_compare | The model seen from the photo's camera matches the photo's outline | PASS | yes | Anything the reference does not show.; Depth along the view direction.; Whether the camera match itself is right. |
| S6_handover | Clean, tagged and ready for design work and rendering | PASS |  | Normal-map convention of the renderer.; Quality of the NURBS surfaces themselves.; Texture mapping scale. Check it with a test render at a known size. |

## Every number and how it is known

| Parameter | Value | Basis | Range | From |
| --- | --- | --- | --- | --- |
| footprint_w | 48.2 m | measured |  | E3 OSM footprint |
| footprint_d | 18.5 m | measured |  | E3 OSM footprint |
| storeys | 10  | inferred | [9, 11] | E1 window rows |
| floor_to_floor | 3.4 m | inferred | [3.0, 3.8] | E1 window pitch, scaled |
| ground_floor | 4.2 m | assumed | [3.6, 5.0] |  |
| parapet | 1.1 m | assumed | [0.9, 1.5] |  |
| roof_plant | 0.0 m | assumed | [0.0, 3.0] |  |

## What it can't do

- It is a study model, not a measured survey. Nobody has checked it with a tape.
- The rear and the roof are not visible in the evidence, so they follow the footprint and stated assumptions.
- Assumed, inside a stated range, not measured: ground_floor, parapet, roof_plant.

## Approvals

- 2026-12-01T13:02:12 · S1_rules · Gideon: rules approved, leave the roof plant out for now
- 2026-12-01T13:02:12 · S2_massing · Gideon: massing approved
- 2026-12-01T13:02:12 · S5_compare · Gideon: outline matches the photo

Recorded cost: $0.00 over 1 entries.

Full trail: `.wise/ledger.jsonl`. Every object in Rhino carries `wise.stage`, `wise.role` and `wise.basis` user text.
