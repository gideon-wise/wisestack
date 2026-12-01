# Lessons to fold into WiseStack

46 lessons from 1 run(s), grouped by the part they would change.

## playbook:orchestration  (7 lessons, 2 from the person)
- [feedback, rev2 review] Use an orchestrator that verifies every stage against the reference images; workers must never know a verifier exists.
- [win, rev3a S4] Verifier compared the model with E1 element by element and found a mullion grid 0.18 m off, two missing verticals, a 2.8 m deep sofa and five missing visible items (palm, globe lamp, side table, barrel-chair shape, downlights). Numeric checks had passed all of them.
- [win, rev3b S4] Numeric gate passed (IoU 0.754) but the verifier still sent it back: frames twice the reference width and the head 0.07 m low across the focal area. A bare threshold pass is not ready for render.
- [win, rev3c render] Verifier turned a dark render into a measured brief (image median 32 vs E1 80, sofa 22 vs 116) and an 8-point render checklist before anything was re-rendered.
- [feedback, rev7 review] Gideon: the red barrel chair is out of place in colour and style; downlights must be flush; wall detailing is missing and should be itemised for download or modelling.
- [win, rev7] Orchestrator itemised 14 MODEL and 16 DOWNLOAD details with positions, finishes, search terms and priority (DETAIL_SCHEDULE.md). The schedule fed the modeller and the asset scout directly.
- [win, rev8 render] Verifier scored the render against its own 8-point checklist and image medians (98 vs E1 79; sofa 75 vs 116): numbers, not adjectives, drove the lighting fix.

## skill:midjourney-workflow  (2 lessons, 1 from the person)
- [feedback, rev2 review] The exterior wall is all curtain wall with a floor-to-ceiling curtain on each end. Bookcase, art and timber belong on the side walls.
- [fix, rev3c S2] Read the glazing head from the image (270 px) instead of assuming: glass runs to 2.81 m under a 2.9 m ceiling.

## skill:scale-from-evidence  (2 lessons, 1 from the person)
- [feedback, rev1 review] Space considerably smaller and tighter than the reference and hard to navigate; camera angle and glazing right.
- [gap, rev3a plan] Verifier: the reference room is about 7.5 m wide at the glass. The 11 m width is spent on wide curtain stacks and empty strips, so the frame reads less like E1. Generosity may belong in furniture spacing, not the envelope. Decision for Gideon.

## skill:rhino-connection  (9 lessons)
- [failure, rev1 S0] Rhino command line: a pasted space acts as Enter, so a script path with spaces never ran. Launchers live in a folder without spaces.
- [failure, rev3c render] Rhino 8 closed during the second render after adding 17 spot lights, a linear light, a point light and an 8.5 x 6.5 m rectangular light. The untitled document was lost; the stage checkpoints (S5_look.3dm) kept the work. Evidence: .wise/checkpoints/S5_look.3dm
- [gap, rev8] A heavy model (300 boards, 170 joinery solids) makes Rhino unresponsive for 30-60 s after each stage; the screen-control tool sees an unidentified ghost window. Wait for the stage file to change instead of sending keys.
- [failure, rev8] Pasting a command into Rhino runs it; an extra Return repeats the last command and leaves a pending prompt.
- [gap, rev9] Snapshots and checks of a fully detailed room (300 boards, 180 joinery pieces, 41 decor blocks) take minutes in Rhino. Expect Rhino to show Not responding while a stage runs; wait on the stage report file, not the screen.
- [gap, rev9] The screen locked during long waits and blocked screen control twice. Ask the person to keep the screen unlocked during a recorded run.
- [failure, recording] Typing through the clipboard failed silently while recording: Rhino ran _Paste on an empty clipboard. Typing key by key worked every time. Check the command line after typing, before pressing Enter. Evidence: Rhino printed 'Unable to paste, no Rhino objects, images or text on the clipboard'
- [failure, recording] A Start Recording click straight after Stop did not register, so a whole clip was lost. Confirm the OBS timer is running after every start. Evidence: clip 3 missing from Videos, re-recorded
- [fix, recording] Rhino re-shows the last script as the default, so a repeat run is the command plus Enter. Shorter than typing a path.

## skill:d5-workflow  (7 lessons)
- [failure, rev3c render] First Rhino Render (Cycles, 50 samples, 13 s) with emissive 0.08 m downlights only was far too dark: small emissive discs do not light a room. Evidence: renders/hero_v1.png
- [gap, rev3e S5] Lights inside closed opaque solids (globe lamp) and area lights half inside the ceiling slab are blocked in a ray tracer. Check light placement against geometry before rendering.
- [fix, rev4 render] Rhino Render with the 19-light set did not crash after the model was saved to a file first. Light strength 2.0 per downlight burnt the frame out and the 2700 K RGB read saturated orange. Rhino light Intensity is not photometric: tune one BASE constant on a 50-sample test render, never by eye in the viewport. Evidence: renders/hero_v2.png
- [win, rev4 render] hero_v3 at BASE 0.2 reads close to the E1 dusk mood in one step once the model was saved and the light strengths came from one constant. Evidence: renders/hero_v3.png
- [failure, rev8 S5] Walnut panelling rendered as plaster: the look script deleted and recreated a shared material on every call, so the first layer lost it. Create each material once per run and log every layer-to-material assignment.
- [fix, rev8 render] The ceiling downstand the verifier saw was the column shadow cast by an emissive sky box outside the glass; the same box washed the room. Put the sky in the render background with skylight off.
- [gap, final renders] Final renders (hero, dining) and the flythrough finished from one typed command each. Renders read warmer than E1: the next pass should lower the colour temperature, not the strength. Evidence: renders/hero_2151.png, dining_2151.png

## runner  (6 lessons)
- [failure, rev1] A topmost result window stole keyboard focus; typed commands vanished until the command line was clicked.
- [failure, rev2 S2] Change budget compared with a stale snapshot after an earlier stage was rebuilt.
- [gap, rev3c render] Save the working document as a project file before any render: checkpoints saved the run, but reopening them by hand cost a round trip with the person.
- [fix, rev8 S3] Rebuilding S3 left the S6 asset instances in place, so S3 checks counted 16 chairs. Upstream rebuilds must clear dependent stages (DEPENDENTS in the runner).
- [fix, rev9] Typing a path into Rhino's script prompt with screen control kept colliding with the Windows lock screen and Rhino's busy state. One script that chains several stages (run_rest.py) needs one typed command instead of four.
- [fix, rev9 render] The screen locked within a minute of idle, between typing a command and the render. Rendering now lives in one script (render_all.py: camera capture, plan, hero and dining renders saved to files) so a single typed command finishes even if the screen locks.

## agent:wise-asset-scout  (3 lessons)
- [gap, rev2 assets] 3D Warehouse: multi-name search found real products (Minotti Andersen at near-exact size). Downloads from the built-in browser landed where no agent could see them.
- [gap, rev4 S6] Asset stage ran before the files arrived and returned INCONCLUSIVE (nothing to place, proxies kept) instead of a false pass. Browser-agent downloads must land in the project folder, or the person moves them; the session could not read Downloads.
- [fix, rev5 S6] First asset swap: the checks caught two files carrying more than the product (dining chair sheet 4.0 m wide, Concorde table sold with 8 chairs and a rug) through clashes and zero clearances. Added an isolate step that keeps the piece closest to the target size.

## check:clearance  (3 lessons)
- [fix, rev2 S1/S3] Scale held on furniture (eye 1.55/1.50 m), so the plan was too small, not the scale. Widen the plan and keep routes with a clearance check.
- [gap, rev3b S3] The clearance check ignored planting; a palm in front of the column would have blocked chair pull-out.
- [fix, rev3b S3] Clearance FAILed on palm fronds 1.15 m above the dining chairs. Plan-only gaps must ignore overhead elements: added max_z0 to the check.

## skill:asset-hunt  (2 lessons)
- [failure, rev5 S6] Real products change the plan: the Andersen sofa is 2.9 x 3.4 m against a 2.5 x 2.0 m proxy, barrel chairs 0.99 m. Clearances dropped to 0.81 m. Size the proxies from the chosen products, or choose products to the proxy sizes.
- [fix, rev8 S6] Imported products need a recolour pass by material-name keywords before they become blocks; downloaded finishes (red velvet, grey, white stone) broke the palette.

## skill:overlay-check  (2 lessons)
- [failure, rev2a S4] Offsets read from E1 were measured from a guessed vanishing point instead of the image centre: everything sat 0.15 m off.
- [failure, rev3a S4] Camera-relative offsets drifted when cam_x changed: features read off the image should be stored once in image pixels and converted, not re-offset by hand each revision.

## check:silhouette  (1 lesson)
- [fix, rev1 S4] From inside a room a whole-frame silhouette always passes. The see-through area of the glazing is the honest camera-match test.

## check:units  (1 lesson)
- [win, rev1 S0] A new metres document carried 0.01 m tolerance. Preflight caught it.

## skill:determinism  (1 lesson)
- [failure, rev8 render] A rewrite of the look script by the modeller reset tuned light levels (BASE 0.2 back to 2.0) and the render burnt out again. Tuned values must live in the spec, not as constants in a script that gets rewritten. Evidence: renders/hero_rev8_v1.png
