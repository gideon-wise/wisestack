### Scan to model. "Treat the scan as your survey, not your model."

Scans, splats, phone videos and AI meshes hold size, shape and colour. They cannot be lit, cut, scheduled or edited. Take the three things and rebuild the rest.

1. Preflight. Import the scan or mesh to `WISE::REF_scan`. It never leaves that layer.
2. **Level and orient.** Level to plumb walls, not to sloping ground. Check north against a map or the sun if the capture time is known. Log the rotation you applied.
3. **Scale from two or more references** (`scale-from-evidence`). Tape lines, brick courses, a door, a car, a mapped footprint. Reject outliers with the reason. Use references on different faces of the building where you can.
4. **Read the building off slices**: horizontal sections for plans and floor levels, vertical sections for heights and roof pitch. Every value read off a slice is `measured` with the slice named in `from`.
5. **Gate S1_scale**: show the scale verdict and the slice measurements.
6. Rebuild as closed NURBS by stage: walls, floors, roof, openings. Tag every part.
7. **Fit check**: `snapshot_with_deviation` pairs the scan mesh with the rebuilt parts, then `wise_check` on the fit stage. Worst deviations go in the report with their location.
8. **Overlay check** from the original capture cameras where you have them.
9. Handover. The scan stays on the reference layer and is listed as evidence, not deliverable.
