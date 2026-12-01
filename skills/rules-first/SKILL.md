---
name: rules-first
description: Turn images, briefs, scans or models into a WiseStack spec before any geometry: every value with a basis (measured, inferred, assumed, unknown), a range for every guess, and checks for every stage.
disable-model-invocation: true
---

# Rules first

Image, then rules, then script, then model. Where the evidence is silent, an agent fills the gap with the most typical answer and the guess becomes a fixed ridge in the model. Writing the rules first makes every guess visible, bounded and changeable.

## Steps

1. List the evidence in `evidence:` with an id, the file and one line on what it shows and what it hides.
2. Describe the building back in one sentence before writing any numbers. If that sentence is wrong, stop.
3. For every dimension the model needs, add a parameter:
   - `measured`: read from evidence by a stated method. `from` names the evidence and the method ("E3 OSM footprint", "slice at +1.2 m").
   - `inferred`: reasoned from evidence. Give a `range` and say what it was inferred from.
   - `assumed`: a convention or a design choice. Give a `range` and a `note` on why.
   - `unknown`: not visible and not decided. Leave `value` out. It blocks the rules gate until the person decides.
4. Write the dependencies as expressions, not copied numbers: `h: "=ground_floor + (storeys - 1) * floor_to_floor + parapet"`.
5. Say what stays fixed and what may change. Fixed values go under `fixed:` as a list of parameter names.
6. Give every stage at least one check that would fail if the stage were wrong. A stage with no checks cannot be verified, and `wise_validate` rejects it.
7. Write the first `limits:` now. You know some of them already (what the evidence cannot show).
8. `wise_validate`, then `wise_compile` to `spec.json` for the build scripts.

## Rules

- Never promote a basis without new evidence. An inferred value becomes measured only when you measure it.
- Never copy a number into a script. Scripts read `spec.json`.
- A range too wide to build from is a sign the value is really unknown. Mark it so.
