---
name: overlay-check
description: Match a Rhino camera to a reference image, capture from that named view, and score the model's silhouette and edges against the reference, with an overlay image for the person.
disable-model-invocation: true
---

# Overlay check

A model can look right before it is right. Laying it over the reference from the same camera catches the dome that is too wide, the wall skewed 0.8 degrees, the roof that is smooth where the real one is faceted.

## Steps

1. **Match the camera.** Use known points: building corners, floor lines, openings. Rhino's PerspectiveMatch works with 6 or more points. fSpy or a vanishing-point solve is fine. Save it as a named view `WISE_<name>`. Record lens and camera position in the ledger as `measured` or `inferred`.
2. **Make a reference mask** when the photo has a busy background: the building outline filled, background clear. Save as `refs/<name>_mask.png`.
3. **Capture** with `wise_rhino_snippet(action="capture", view="WISE_<name>")`. Transparent background, shaded or pen display mode, same aspect ratio as the reference.
4. **Score** with `wise_compare` and make the overlay. Red is reference only, cyan is model only.
5. The silhouette check in the spec sets the pass mark (IoU 0.85 and edge F1 0.55 are reasonable starts for a matched photo, and 0.95 for before-and-after of the same model).
6. Show the overlay at the gate. Cyan where the model sticks out tells you what to fix.

## Limits

It checks the outline from one camera, not depth along the view. Use two or more views for anything that matters. A wrong camera match makes a good model fail and a bad model pass, so check the match itself on a known edge first.

## Field rules from the interior demo

- **Measure image offsets from the image centre,** the axis of a straight-ahead camera, not from a guessed vanishing point. A 16 px error put every element 0.15 m to one side.
- **Store features read off the image once, in image pixels,** and convert with the camera. Re-offsetting by hand at each revision drifted 0.18 m.
- **Interiors: compare the see-through area of the glazing,** not the whole-frame silhouette, which always passes from inside a room. Read the head height from the image too: the glass ran to 2.81 m under a 2.9 m ceiling.
- Content outside the model (a terrace, a city) caps the score. Say so and send the gate to the person rather than tuning.
