# Model apartment living-dining room (Midjourney demo)

Workflow: image-to-model · Units: Meters

**Goal.** A scaled Rhino model of the living-dining room in the Midjourney image, camera-matched, ready for D5.

## Stages

| Stage | Goal | Verdict | Gate | Not tested |
| --- | --- | --- | --- | --- |
| S0_preflight | Document units and tolerance right before modelling | PASS |  | Whether numbers typed into scripts used the same units. |
| S1_shell | Floor, walls with the glazing opening, ceiling. Closed solids at the inferred size | PASS | yes | Roof features excluded from planning height.; Rotated footprints unless orient_free is set.; Self-intersections inside a closed solid. |
| S2_joinery | Glazing frames, column, timber panelling, shelving, artworks | PASS |  | Changes to document settings, views and materials.; Self-intersections inside a closed solid.; Structural adequacy. |
| S3_furniture | Furniture proxies at standard sizes, on the floor, not clashing | PASS |  | Changes to document settings, views and materials.; Clearances smaller than the tolerance.; Real surface intersections inside overlapping boxes. |
| S4_camera | The model seen from the matched camera lines up with the image | FAIL | yes | Anything the reference does not show.; Depth along the view direction.; Whether the camera match itself is right. |

## Every number and how it is known

| Parameter | Value | Basis | Range | From |
| --- | --- | --- | --- | --- |
| room_w | 7.6 m | inferred | [7.0, 8.2] | E1 back wall width against ceiling height, 24 mm lens |
| room_d | 9.6 m | inferred | [9.0, 10.5] | E1 back wall 9.0 m from camera, plus 0.6 m behind it |
| ceiling_h | 2.9 m | assumed | [2.7, 3.1] |  |
| eye_h | 1.5 m | inferred | [1.4, 1.65] | E1 horizon at the dining chair backs |
| glazing_x0 | 0.7 m | inferred | [0.5, 0.9] | E1 |
| glazing_x1 | 6.0 m | inferred | [5.8, 6.3] | E1 |
| glazing_h | 2.8 m | inferred | [2.7, 2.85] | E1 glazing head just under the ceiling |
| table_l | 2.6 m | assumed | [2.4, 2.8] |  |
| table_h | 0.75 m | assumed | [0.74, 0.76] |  |
| chairs | 8  | inferred | [8, 8] | E1 count |
| sofa_seat_h | 0.42 m | assumed | [0.4, 0.45] |  |
| cam_x | 3.8 m | inferred | [3.4, 4.0] | E1 vanishing point; corrected from 3.55 after S4 run 1 overlay (E1 glazing sat left of the model) |
| lens_mm | 28.6 mm | inferred | [24, 34] | E1 field of view, about 74 degrees across. Rhino lens convention (24 mm frame height) |

## Open problems

- **S4_camera · silhouette · FAIL.** Model captured from the matched camera, compared with the reference outline.

## What it can't do

- Every size is inferred from a generated image or assumed from standards. Nothing is measured.
- Midjourney images are not true perspective. Lens and camera are a best fit, not a solve.
- Furniture is proxies at standard sizes, not the products in the image.
- Assumed, inside a stated range, not measured: ceiling_h, table_l, table_h, sofa_seat_h.

## Approvals

- None yet. Gates need a person's approval before the next stage.

Full trail: `.wise/ledger.jsonl`. Every object in Rhino carries `wise.stage`, `wise.role` and `wise.basis` user text.
