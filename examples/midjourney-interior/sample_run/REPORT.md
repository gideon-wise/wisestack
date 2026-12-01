# Model apartment living-dining room (Midjourney demo)

Workflow: image-to-model · Units: Meters

**Goal.** A scaled Rhino model of the living-dining room in the Midjourney image, camera-matched, ready for D5.

## Stages

| Stage | Goal | Verdict | Gate | Not tested |
| --- | --- | --- | --- | --- |
| S0_preflight | Document units and tolerance right before modelling | PASS |  | Whether numbers typed into scripts used the same units. |
| S1_shell | Floor, walls with the glazing opening, ceiling. Closed solids at the inferred size | PASS | yes | Roof features excluded from planning height.; Rotated footprints unless orient_free is set.; Self-intersections inside a closed solid. |
| S2_joinery | Glazing frames, column, timber panelling, shelving, artworks | PASS |  | Changes to document settings, views and materials.; Self-intersections inside a closed solid.; Structural adequacy. |
| S3_furniture | Furniture proxies at standard sizes, on the floor, not clashing | PASS |  | Changes to document settings, views and materials.; Clearances smaller than the tolerance.; Gaps measured box to box in plan, so a round table reads as its square. |
| S4_camera | The model seen from the matched camera lines up with the image | PASS | yes | Anything the reference does not show.; Depth along the view direction.; Whether the camera match itself is right. |

## Every number and how it is known

| Parameter | Value | Basis | Range | From |
| --- | --- | --- | --- | --- |
| room_w | 11.0 m | inferred | [9.5, 12.0] | E1 art, bookcase and shelving read as back-wall and side-wall elements beyond the glazing bay. Rev 2 after Gideon's review: run 1 (7.6 m) read too tight |
| room_d | 11.5 m | assumed | [10.0, 13.0] |  |
| ceiling_h | 2.9 m | assumed | [2.7, 3.1] |  |
| eye_h | 1.5 m | inferred | [1.4, 1.65] | E1 horizon at the dining chair backs |
| glazing_x0 | 1.96 m | inferred | [1.8, 2.1] | E1, 2.84 m left of the camera axis |
| glazing_x1 | 7.28 m | inferred | [7.1, 7.45] | E1, 2.48 m right of the camera axis |
| glazing_h | 2.8 m | inferred | [2.7, 2.85] | E1 glazing head just under the ceiling |
| table_l | 2.6 m | assumed | [2.4, 2.8] |  |
| table_h | 0.75 m | assumed | [0.74, 0.76] |  |
| chairs | 8  | inferred | [8, 8] | E1 count |
| route_min | 0.9 m | assumed | [0.9, 1.2] |  |
| sofa_seat_h | 0.42 m | assumed | [0.4, 0.45] |  |
| cam_x | 4.95 m | inferred | [4.6, 5.2] | camera axis from the left wall. Offsets read from E1 must be measured from the image centre (u=736 of 1472), not the vanishing-point guess (u=720): 16 px = 0.15 m at the glazing. Fixed after rev 2a overlay showed the whole glazing shifted right |
| lens_mm | 28.6 mm | inferred | [24, 34] | E1 field of view, about 74 degrees across. Rhino lens convention (24 mm frame height) |

## What it can't do

- Every size is inferred from a generated image or assumed from standards. Nothing is measured.
- Midjourney images are not true perspective. Lens and camera are a best fit, not a solve.
- Furniture is proxies at standard sizes, not the products in the image.
- Rev 2 widened and deepened the plan on the architect's judgement. The image cannot fix the plan beyond the camera's view, so width outside the glazing bay is inferred loosely and depth behind the camera is assumed.
- Assumed, inside a stated range, not measured: room_d, ceiling_h, table_l, table_h, route_min, sofa_seat_h.

## Approvals

- None yet. Gates need a person's approval before the next stage.

Full trail: `.wise/ledger.jsonl`. Every object in Rhino carries `wise.stage`, `wise.role` and `wise.basis` user text.
