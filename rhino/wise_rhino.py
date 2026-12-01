# -*- coding: utf-8 -*-
"""WiseStack, Rhino side. Runs inside Rhino 8 or 9 (CPython 3 or IronPython 2.7).

Load it through whichever Rhino MCP you use (McNeel RhinoAI, rhinomcp, or the
ScriptEditor) and call the functions below. They only read the document,
except tag(), stage_layer(), clear_stage() and checkpoint(), which say so.

    import sys; sys.path.insert(0, r"<plugin>/rhino")
    import wise_rhino as w
    w.preflight()                                   # units, tolerance, file path, object count
    w.snapshot(r"<project>/.wise/snapshots/S2_massing.json")
    w.capture(r"<project>/.wise/captures/S5_front.png", view="WISE_front")
    w.checkpoint(r"<project>/.wise/checkpoints/S2_massing.3dm")

Every function returns plain JSON-able data and never raises for one bad
object: problems are listed in the result instead.
"""
from __future__ import print_function

import json
import os
import sys
import time

import Rhino
import scriptcontext as sc
import System

try:  # CPython (pythonnet) needs the assemblies imported explicitly
    import clr
    clr.AddReference("System.Drawing")
except Exception:
    pass
try:
    import System.Drawing  # noqa: F401
    import System.Drawing.Imaging  # noqa: F401
except Exception:
    pass

WISE_PREFIX = "WISE"
ROLE_KEY, STAGE_KEY, BASIS_KEY, SOURCE_KEY = "wise.role", "wise.stage", "wise.basis", "wise.source"


def _doc():
    return sc.doc if sc.doc is not None else Rhino.RhinoDoc.ActiveDoc


def _all_objects(doc, hidden=True, lights=False):
    """Live objects incl. locked (and hidden) ones, as a Python list so the doc can be edited while looping.
    doc.Objects' own enumerator skips hidden objects, and ObjectTable.Count includes deleted ones."""
    s = Rhino.DocObjects.ObjectEnumeratorSettings()
    s.NormalObjects = True
    s.LockedObjects = True
    s.HiddenObjects = hidden
    s.DeletedObjects = False
    s.IncludeLights = lights
    s.IncludeGrips = False
    return list(doc.Objects.GetObjectList(s))


def _layer_path(doc, idx):
    try:
        return doc.Layers[idx].FullPath
    except Exception:
        return ""


def _bbox(geo):
    bb = geo.GetBoundingBox(True)
    return [bb.Min.X, bb.Min.Y, bb.Min.Z, bb.Max.X, bb.Max.Y, bb.Max.Z]


def _user(attrs):
    out = {}
    try:
        nvc = attrs.GetUserStrings()
        for k in nvc.AllKeys:
            out[str(k)] = str(nvc[k])
    except Exception:
        pass
    return out


def _as_brep(geo):
    if isinstance(geo, Rhino.Geometry.Brep):
        return geo
    if isinstance(geo, Rhino.Geometry.Extrusion):
        return geo.ToBrep(True)
    if isinstance(geo, Rhino.Geometry.SubD):
        try:
            return geo.ToBrep(Rhino.Geometry.SubDToBrepOptions.Default)
        except Exception:
            return None
    return None


def _type(geo):
    if isinstance(geo, Rhino.Geometry.Brep):
        return "brep"
    if isinstance(geo, Rhino.Geometry.Extrusion):
        return "extrusion"
    if isinstance(geo, Rhino.Geometry.SubD):
        return "subd"
    if isinstance(geo, Rhino.Geometry.Mesh):
        return "mesh"
    if isinstance(geo, Rhino.Geometry.Curve):
        return "curve"
    if isinstance(geo, Rhino.Geometry.Point):
        return "point"
    if isinstance(geo, Rhino.Geometry.InstanceReferenceGeometry):
        return "block"
    return str(geo.ObjectType).lower()


def _plan_area(brep, tol):
    """Area of the upward-facing planar faces whose normal is close to +Z, for slabs."""
    total = 0.0
    try:
        # A solid with inward normals has its top face pointing down; a lone surface has no "up" side.
        flip = brep.IsSolid and brep.SolidOrientation == Rhino.Geometry.BrepSolidOrientation.Inward
        either_side = (not brep.IsSolid) and brep.Faces.Count == 1
        for face in brep.Faces:
            if not face.IsPlanar(tol):
                continue
            u = face.Domain(0).Mid
            v = face.Domain(1).Mid
            nz = face.NormalAt(u, v).Z  # NormalAt is the underlying surface's normal
            if face.OrientationIsReversed:
                nz = -nz
            if flip:
                nz = -nz
            if either_side:
                nz = abs(nz)
            if nz > 0.99:
                amp = Rhino.Geometry.AreaMassProperties.Compute(face.DuplicateFace(False))
                if amp:
                    total += amp.Area
    except Exception:
        return None
    return total


def describe(obj, doc=None):
    doc = doc or _doc()
    geo = obj.Geometry
    tol = doc.ModelAbsoluteTolerance
    rec = {
        "id": str(obj.Id),
        "type": _type(geo),
        "layer": _layer_path(doc, obj.Attributes.LayerIndex),
        "name": obj.Attributes.Name or "",
        "bbox": _bbox(geo),
        "valid": bool(geo.IsValid),
        "user": _user(obj.Attributes),
        "has_material": False,
    }
    try:
        # GetRenderMaterial follows the object's MaterialSource (object, layer, parent);
        # the RenderMaterial property ignores it, so it can report a stale object material.
        rm = obj.GetRenderMaterial(True)
        rec["has_material"] = rm is not None
    except Exception:
        try:
            rm = obj.RenderMaterial
            if rm is None:
                layer = doc.Layers[obj.Attributes.LayerIndex]
                rm = layer.RenderMaterial
            rec["has_material"] = rm is not None
        except Exception:
            pass
    brep = _as_brep(geo)
    if brep is not None:
        rec["solid"] = bool(brep.IsSolid)
        # Count by edge valence: DuplicateNakedEdgeCurves(True, False) skipped naked edges on inner loops (holes).
        naked, non_manifold = 0, 0
        for e in brep.Edges:
            val = e.Valence
            if val == Rhino.Geometry.EdgeAdjacency.Naked:
                naked += 1
            elif val == Rhino.Geometry.EdgeAdjacency.NonManifold:
                non_manifold += 1
        rec["naked_edges"] = naked
        rec["non_manifold_edges"] = non_manifold
        rec["faces"] = brep.Faces.Count
        rec["planar_faces"] = sum(1 for f in brep.Faces if f.IsPlanar(tol))
        try:
            amp = Rhino.Geometry.AreaMassProperties.Compute(brep)
            rec["area"] = amp.Area if amp else None
        except Exception:
            rec["area"] = None
        if brep.IsSolid:
            try:
                vmp = Rhino.Geometry.VolumeMassProperties.Compute(brep)
                rec["volume"] = vmp.Volume if vmp else None
            except Exception:
                rec["volume"] = None
        if rec["user"].get(ROLE_KEY) == "slab":
            rec["plan_area"] = _plan_area(brep, tol)
    elif isinstance(geo, Rhino.Geometry.Mesh):
        # Mesh.IsClosed is true when every edge has two OR MORE faces, so it passes non-manifold meshes.
        # Mesh.IsSolid (Rhino 7.6+) means closed, oriented and manifold.
        try:
            rec["solid"] = bool(geo.IsSolid)
        except Exception:
            rec["solid"] = bool(geo.IsClosed)
        rec["mesh_faces"] = geo.Faces.Count
        rec["has_normals"] = geo.Normals.Count == geo.Vertices.Count
        try:
            rec["naked_edges"] = len(geo.GetNakedEdges() or [])
        except Exception:
            rec["naked_edges"] = None
        try:
            if geo.IsOriented:  # implies manifold
                rec["non_manifold_edges"] = 0
            else:
                te = geo.TopologyEdges
                if te.Count <= 500000:  # keep snapshots of huge scan meshes fast
                    rec["non_manifold_edges"] = sum(1 for i in range(te.Count) if len(te.GetConnectedFaces(i)) > 2)
                else:
                    rec["non_manifold_edges"] = None
        except Exception:
            rec["non_manifold_edges"] = None
    elif isinstance(geo, Rhino.Geometry.Curve):
        rec["curve"] = {"closed": geo.IsClosed, "planar": geo.IsPlanar(tol), "length": geo.GetLength()}
        if geo.IsClosed and geo.IsPlanar(tol):
            amp = Rhino.Geometry.AreaMassProperties.Compute(geo)
            if amp:
                rec["curve"]["area"] = amp.Area
                if rec["user"].get(ROLE_KEY) == "slab":
                    rec["plan_area"] = amp.Area
    return rec


def snapshot(path=None, include_hidden=False):
    """Write the scene as JSON for the checker. Returns a short summary, not the whole file."""
    doc = _doc()
    settings = Rhino.DocObjects.ObjectEnumeratorSettings()
    settings.HiddenObjects = include_hidden
    settings.LockedObjects = True
    settings.IncludeLights = False
    settings.IncludeGrips = False
    objs, problems = [], []
    for obj in doc.Objects.GetObjectList(settings):
        try:
            objs.append(describe(obj, doc))
        except Exception as e:  # keep going; list the problem
            problems.append({"id": str(obj.Id), "error": str(e)})
    layers = {}
    for o in objs:
        layers[o["layer"]] = layers.get(o["layer"], 0) + 1
    data = {
        "doc": {
            "name": doc.Name,
            "path": doc.Path,
            "units": str(doc.ModelUnitSystem),
            "tolerance": doc.ModelAbsoluteTolerance,
            "angle_tolerance_deg": doc.ModelAngleToleranceDegrees,
            "rhino": str(Rhino.RhinoApp.Version),
            "taken": time.strftime("%Y-%m-%dT%H:%M:%S"),
        },
        "layers": [{"path": k, "objects": v} for k, v in sorted(layers.items())],
        "objects": objs,
        "materials": materials(doc),
        "problems": problems,
    }
    if path:
        folder = os.path.dirname(path)
        if folder and not os.path.isdir(folder):
            os.makedirs(folder)
        with open(path, "w") as f:
            json.dump(data, f, indent=1)
    return {"path": path, "objects": len(objs), "layers": len(layers), "units": data["doc"]["units"], "problems": len(problems)}


def materials(doc=None):
    """Materials with their texture files, and whether each file exists locally.

    Missing or cloud-only texture files are the usual cause of black textures in D5.
    """
    doc = doc or _doc()
    out = []
    for i in range(doc.Materials.Count):
        try:
            m = doc.Materials[i]
            if m is None or getattr(m, "IsDeleted", False):
                continue
            tex = []
            try:
                textures = m.GetTextures() or []
            except Exception:
                textures = []
            for t in textures:
                path = ""
                try:
                    path = t.FileReference.FullPath
                except Exception:
                    path = getattr(t, "FileName", "") or ""
                kind = str(getattr(t, "TextureType", ""))
                tex.append({"path": path, "type": kind, "exists": bool(path) and os.path.isfile(path)})
            c = m.DiffuseColor
            out.append({"index": i, "name": m.Name or "", "diffuse": [c.R, c.G, c.B], "textures": tex})
        except Exception as e:
            out.append({"index": i, "error": str(e)})
    return out


def preflight():
    """First call of every run. Reads only."""
    doc = _doc()
    return {
        "rhino": str(Rhino.RhinoApp.Version),
        "python": sys.version.split()[0],
        "dotnet": str(getattr(System.Environment, "Version", "")),
        "doc": doc.Name,
        "path": doc.Path,
        "saved": not doc.Modified,
        "units": str(doc.ModelUnitSystem),
        "tolerance": doc.ModelAbsoluteTolerance,
        "objects": len(_all_objects(doc)),  # ObjectTable.Count also counts deleted (undo) objects
        "wise_layers": [l.FullPath for l in doc.Layers
                        if not l.IsDeleted and l.FullPath
                        and (l.FullPath == WISE_PREFIX or l.FullPath.startswith(WISE_PREFIX + "::"))],
    }


# ------------------------------------------------------------------ writes

def stage_layer(stage, sub=None, color=None):
    """WRITES. Make (or find) WISE::<stage>[::sub] and return its index."""
    doc = _doc()
    path = WISE_PREFIX + "::" + stage + (("::" + sub) if sub else "")
    idx = doc.Layers.FindByFullPath(path, -1)
    if idx >= 0:
        return idx
    parent_idx = -1
    parts = path.split("::")
    for i in range(len(parts)):
        p = "::".join(parts[: i + 1])
        found = doc.Layers.FindByFullPath(p, -1)
        if found < 0:
            layer = Rhino.DocObjects.Layer()
            layer.Name = parts[i]
            if parent_idx >= 0:
                layer.ParentLayerId = doc.Layers[parent_idx].Id
            if color is not None and i == len(parts) - 1:
                # pythonnet 3 will not pass a Python float where .NET wants an int
                layer.Color = System.Drawing.Color.FromArgb(*[int(c) for c in color])
            found = doc.Layers.Add(layer)
            if found < 0:  # do not silently create the rest of the path at the root
                return -1
        parent_idx = found
    return parent_idx


def tag(ids, stage, role, basis, source="", **extra):
    """WRITES. Put provenance on objects so it travels with the geometry."""
    doc = _doc()
    done = 0
    for gid in ids:
        obj = doc.Objects.FindId(System.Guid(str(gid)))
        if obj is None:
            continue
        attrs = obj.Attributes.Duplicate()
        attrs.SetUserString(STAGE_KEY, stage)
        attrs.SetUserString(ROLE_KEY, role)
        attrs.SetUserString(BASIS_KEY, basis)
        if source:
            attrs.SetUserString(SOURCE_KEY, source)
        for k, v in extra.items():
            attrs.SetUserString("wise." + k, str(v))
        if doc.Objects.ModifyAttributes(obj, attrs, True):
            done += 1
    return {"tagged": done}


def clear_stage(stage):
    """WRITES. Delete only objects tagged with this stage, so a stage can be rebuilt from the spec (idempotent)."""
    doc = _doc()
    gone = 0
    # Include hidden, locked and light objects: list(doc.Objects) skips hidden ones and
    # Delete(obj, quiet) refuses hidden/locked ones, which broke idempotency.
    for obj in _all_objects(doc, hidden=True, lights=True):
        if _user(obj.Attributes).get(STAGE_KEY) == stage:
            if doc.Objects.Delete(obj, True, True):  # quiet, ignoreModes
                gone += 1
    doc.Views.Redraw()
    return {"deleted": gone, "stage": stage}


def checkpoint(path):
    """WRITES a copy to path. Never changes the open document's own file path."""
    doc = _doc()
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    opts = Rhino.FileIO.FileWriteOptions()
    opts.SuppressAllInput = True
    opts.UpdateDocumentPath = False
    opts.WriteUserData = True
    ok = doc.WriteFile(path, opts)
    return {"checkpoint": path, "ok": bool(ok)}


# ------------------------------------------------------------------ views

def named_view_from_camera(name, location, target, lens_mm=35.0, up=(0, 0, 1)):
    """WRITES a named view so captures always come from the same camera."""
    doc = _doc()
    if Rhino.RhinoApp.InvokeRequired:
        return {"named_view": name, "index": -1, "why": "not on Rhino's UI thread; views can only be changed there"}
    view = doc.Views.ActiveView
    if view is None:
        return {"named_view": name, "index": -1, "why": "no active view (headless Rhino?)"}
    vp = view.ActiveViewport
    vp.ChangeToPerspectiveProjection(True, lens_mm)
    vp.SetCameraLocations(Rhino.Geometry.Point3d(*target), Rhino.Geometry.Point3d(*location))
    vp.CameraUp = Rhino.Geometry.Vector3d(*up)
    view.Redraw()
    idx = doc.NamedViews.Add(name, vp.Id)
    return {"named_view": name, "index": idx}


def capture(path, view=None, width=1600, height=1000, display_mode="Shaded", transparent=True):
    """Save a capture for comparison. Use a named view so every capture shares the camera."""
    doc = _doc()
    if Rhino.RhinoApp.InvokeRequired:
        return {"path": path, "ok": False, "why": "not on Rhino's UI thread; view capture only works there"}
    rview = doc.Views.ActiveView
    if rview is None:
        return {"path": path, "ok": False, "why": "no active view (headless Rhino?)"}
    if view:
        idx = doc.NamedViews.FindByName(view)
        if idx < 0:  # a missing named view would silently capture whatever camera is current
            return {"path": path, "ok": False, "why": "named view not found: " + str(view)}
        doc.NamedViews.Restore(idx, rview.ActiveViewport)
    old_mode = rview.ActiveViewport.DisplayMode
    mode = Rhino.Display.DisplayModeDescription.FindByName(display_mode)  # English name
    if mode is not None:
        rview.ActiveViewport.DisplayMode = mode
    rview.Redraw()
    cap = Rhino.Display.ViewCapture()
    cap.Width = int(width)
    cap.Height = int(height)
    cap.ScaleScreenItems = False
    cap.DrawAxes = False
    cap.DrawGrid = False
    cap.DrawGridAxes = False
    cap.TransparentBackground = transparent
    try:
        bmp = cap.CaptureToBitmap(rview)
    finally:
        if mode is not None and old_mode is not None:  # leave the person's viewport as it was
            rview.ActiveViewport.DisplayMode = old_mode
            rview.Redraw()
    if bmp is None:
        return {"path": path, "ok": False, "why": "capture returned nothing"}
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    bmp.Save(path, System.Drawing.Imaging.ImageFormat.Png)
    return {"path": path, "ok": True, "view": view or rview.ActiveViewport.Name}


# ------------------------------------------------------------- deviation

def deviation(pairs, samples=2000):
    """For [(reference_mesh_id, [rebuilt_ids...]), ...] measure distances from mesh points to the rebuilt surfaces."""
    doc = _doc()
    out = []
    for mesh_id, rebuilt_ids in pairs:
        mobj = doc.Objects.FindId(System.Guid(str(mesh_id)))
        if mobj is None or not isinstance(mobj.Geometry, Rhino.Geometry.Mesh):
            out.append({"reference": str(mesh_id), "error": "not a mesh"})
            continue
        breps = []
        for rid in rebuilt_ids:
            o = doc.Objects.FindId(System.Guid(str(rid)))
            b = _as_brep(o.Geometry) if o else None
            if b is not None:
                breps.append(b)
        if not breps:
            out.append({"reference": str(mesh_id), "error": "no rebuilt surfaces"})
            continue
        verts = mobj.Geometry.Vertices
        if verts.Count == 0:
            out.append({"reference": str(mesh_id), "error": "mesh has no vertices"})
            continue
        step = max(1, verts.Count // samples)
        dists = []
        for i in range(0, verts.Count, step):
            # Point3dAt keeps double precision; verts[i] is a Point3f (float32 rounds to several cm at OS-grid coordinates)
            p = verts.Point3dAt(i)
            best = None
            for b in breps:
                cp = b.ClosestPoint(p)  # Point3d.Unset on failure
                if not cp.IsValid:
                    continue
                d = p.DistanceTo(cp)
                best = d if best is None or d < best else best
            if best is not None:
                dists.append(best)
        dists.sort()
        n = len(dists)
        if n == 0:
            out.append({"reference": str(mesh_id), "error": "closest point failed for every sample"})
            continue
        out.append({
            "reference": str(mesh_id),
            "rebuilt": [str(r) for r in rebuilt_ids],
            "samples": n,
            "mean": sum(dists) / n,
            "p95": dists[int(0.95 * (n - 1))],
            "max": dists[-1],
        })
    return out


def snapshot_with_deviation(path, pairs, samples=2000):
    info = snapshot(path)
    dev = deviation(pairs, samples)
    with open(path) as f:
        data = json.load(f)
    data["deviation"] = dev
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
    info["deviation_pairs"] = len(dev)
    return info
