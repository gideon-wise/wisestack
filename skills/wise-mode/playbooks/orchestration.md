# Orchestration: blind verification against the references

Use it for any run that has reference images and more than one stage. Tested on the Midjourney interior demo (Dec 2026), where it caught problems every numeric check had passed: a mullion grid 0.18 m off, a 2.8 m deep sofa, frames twice too thick, five missing visible items, a red chair in a walnut-and-oatmeal room.

## Roles
| Role | Agent | Knows about verification? |
|---|---|---|
| Lead | you | yes, and relays everything |
| Builder | `wise-builder` (one per stage or one standing modeller) | no |
| Asset scout | `wise-asset-scout` | no |
| Orchestrator (verifier) | `wise-orchestrator` | yes, and the only one besides you |

## Loop
1. Brief the builder with the person's words and the spec. Spawn the orchestrator separately with the references.
2. Build, run the stage checks, capture from the matched camera, and capture a plan.
3. Send the orchestrator the evidence pack: reference, same-camera capture, overlay, plan, stage reports, renders.
4. On REVISE, send the builder `Revision request for <files>:` followed by the fixes as plain instructions. Never say where they came from.
5. One correction per measured signal. When a threshold is missed by a hair and the remaining gap is outside the model, the gate goes to the person, and nobody tunes to clear it.
6. Put the person's feedback into the builder brief in their own words, and log it as `feedback` in the lessons.

## Why blind
A builder that knows a verifier is watching starts writing for the verifier: it reports what passes, not what is right. A verifier that never talks to the builder judges the result, not the explanation.

## Asset rounds
The orchestrator itemises what is missing (detail schedule), the scout downloads to that schedule, the builder places it with the asset stage, and the orchestrator verifies again. Real products keep their real size, so expect the plan to move. Re-run the clearance checks on the real models, not the proxies.
