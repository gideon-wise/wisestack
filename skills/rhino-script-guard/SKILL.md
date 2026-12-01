---
name: rhino-script-guard
description: Rules for writing Rhino Python that works first time through an MCP: Rhino 8 and 9 CPython vs IronPython, RhinoCommon vs rhinoscriptsyntax, units, tolerance, idempotent stage scripts, and the known traps.
disable-model-invocation: true
---

# Rhino script guard

## Before writing code

- Ask Rhino which Python runs the code: Rhino 8 ScriptEditor runs CPython 3 and IronPython 2.7. Rhino 9 runs CPython 3.13. Old IronPython examples (print statements, `rs.` on Rhino 7 behaviour) are the most common source of errors.
- Prefer RhinoCommon (`Rhino.Geometry`) for geometry you need to measure. `rhinoscriptsyntax` is fine for quick calls but hides failures.
- Check that a command or method exists before using it. LLMs invent Rhino commands that sound right. If unsure, look it up in the API docs your Rhino MCP provides.
- Read units and tolerance from the document. Never assume millimetres.

## Writing stage scripts

- One script per stage. It starts with `clear_stage(stage)` and ends with `tag(...)` on everything it made.
- Read numbers from `spec.json`. No literals for dimensions.
- Build solids as closed polysurfaces: extrude closed planar curves with caps, or `Brep.CreateFromBox`, and check `IsSolid` before adding to the document.
- Add objects with attributes that set the layer and name at creation (`ObjectAttributes`), not afterwards.
- Booleans fail silently. Check the result is not None and is a valid solid, and keep the inputs until it is.
- Never call save, SaveAs or anything that changes the document path. Use `checkpoint()`.
- Never use `-_Command` strings for things RhinoCommon can do directly. Command strings depend on language and settings (a missing `_` prefix fails on non-English Rhino).
- Print a JSON result at the end: counts by role, ids, warnings. An empty output is a failure, not a success.

## Known traps

- C# scripts with only a class and `Main` never run. Put statements at the top level.
- `rs.ObjectLayout` and similar "read" helpers can change objects. Prefer RhinoCommon reads.
- Extrusions are not Breps. Convert with `ToBrep(True)` before measuring.
- SubD to NURBS on dense meshes can hang. Remesh to a modest face count first, or rebuild instead.
- Long operations through an MCP can time out the socket. Split them into steps.
