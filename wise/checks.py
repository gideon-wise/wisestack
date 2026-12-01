"""Measured checks over a Rhino scene snapshot.

A snapshot is the JSON written by rhino/wise_snapshot.py: document units and
tolerance, layers, and one record per object with its bounding box, solidity,
edge counts, areas, volumes and user text. Every check returns a verdict with
what was measured, what was expected, and what the check does not test.

Verdicts: PASS, FAIL, INCONCLUSIVE. Inconclusive is not a pass.
"""
from __future__ import annotations

import fnmatch
import math
from dataclasses import dataclass, field

from . import spec as specmod

PASS, FAIL, INCONCLUSIVE = "PASS", "FAIL", "INCONCLUSIVE"


@dataclass
class Result:
    check: str
    status: str
    measured: object = None
    expected: object = None
    detail: str = ""
    not_tested: list = field(default_factory=list)
    offenders: list = field(default_factory=list)

    def as_dict(self) -> dict:
        d = {
            "check": self.check,
            "status": self.status,
            "measured": self.measured,
            "expected": self.expected,
            "detail": self.detail,
            "not_tested": self.not_tested,
        }
        if self.offenders:
            d["offenders"] = self.offenders[:25]
            d["offender_count"] = len(self.offenders)
        return d


# ---------------------------------------------------------------- selection

def select(snapshot: dict, where: dict | None) -> list[dict]:
    """Filter objects by layer glob, role, stage, type, name glob."""
    objs = snapshot.get("objects", [])
    if not where:
        return objs
    out = []
    for o in objs:
        user = o.get("user", {}) or {}
        if "layer" in where and not fnmatch.fnmatch(o.get("layer", ""), where["layer"]):
            continue
        if "role" in where and user.get("wise.role") not in _aslist(where["role"]):
            continue
        if "stage" in where and user.get("wise.stage") not in _aslist(where["stage"]):
            continue
        if "type" in where and o.get("type") not in _aslist(where["type"]):
            continue
        if "name" in where and not fnmatch.fnmatch(o.get("name") or "", where["name"]):
            continue
        out.append(o)
    return out


def _aslist(v):
    return v if isinstance(v, list) else [v]


def union_bbox(objs: list[dict]):
    if not objs:
        return None
    b = [math.inf, math.inf, math.inf, -math.inf, -math.inf, -math.inf]
    for o in objs:
        x0, y0, z0, x1, y1, z1 = o["bbox"]
        b = [min(b[0], x0), min(b[1], y0), min(b[2], z0), max(b[3], x1), max(b[4], y1), max(b[5], z1)]
    return b


def _close(a, b, tol):
    return abs(a - b) <= tol


def _r(x, n=4):
    return None if x is None else round(x, n)


# ------------------------------------------------------------------- checks

def check_units(snapshot, args, spec):
    want = args.get("units") or spec.get("units")
    got = snapshot.get("doc", {}).get("units")
    tol_want = args.get("max_tolerance")
    tol_got = snapshot.get("doc", {}).get("tolerance")
    ok = got == want and (tol_want is None or (tol_got is not None and tol_got <= tol_want))
    return Result(
        "units",
        PASS if ok else FAIL,
        {"units": got, "tolerance": tol_got},
        {"units": want, "max_tolerance": tol_want},
        "Document units and tolerance must match the spec before any geometry is trusted.",
        ["Whether numbers typed into scripts used the same units."],
    )


def check_envelope(snapshot, args, spec):
    objs = select(snapshot, args.get("where"))
    tol = args.get("tol", 0.01)
    if not objs:
        return Result("envelope", INCONCLUSIVE, None, args, "No objects matched the selection.", [])
    b = union_bbox(objs)
    dims = {"w": b[3] - b[0], "d": b[4] - b[1], "h": b[5] - b[2]}
    expected = {k: args[k] for k in ("w", "d", "h") if k in args}
    misses = {k: _r(dims[k] - v) for k, v in expected.items() if not _close(dims[k], v, tol)}
    if args.get("orient_free"):
        # footprint may be rotated 90 degrees
        if "w" in expected and "d" in expected and misses and all(k in ("w", "d") for k in misses):
            if _close(dims["w"], expected["d"], tol) and _close(dims["d"], expected["w"], tol):
                misses = {}
    return Result(
        "envelope",
        FAIL if misses else PASS,
        {k: _r(v) for k, v in dims.items()},
        expected,
        "Axis-aligned bounding box of the selection." + (f" Off by {misses}." if misses else ""),
        ["Shape inside the box, only its extents.", "Rotated footprints unless orient_free is set."],
    )


def check_count(snapshot, args, spec):
    objs = select(snapshot, args.get("where"))
    n = len(objs)
    ok = True
    exp = {}
    for k in ("eq", "min", "max"):
        if k in args:
            exp[k] = args[k]
    if "eq" in args and n != args["eq"]:
        ok = False
    if "min" in args and n < args["min"]:
        ok = False
    if "max" in args and n > args["max"]:
        ok = False
    return Result("count", PASS if ok else FAIL, n, exp, f"Objects matching {args.get('where')}.", ["Whether each object is the right one, only how many."])


def check_levels(snapshot, args, spec):
    """Slab levels: distinct top elevations of the selection, their count and spacing."""
    objs = select(snapshot, args.get("where", {"role": "slab"}))
    tol = args.get("tol", 0.02)
    if not objs:
        return Result("levels", INCONCLUSIVE, None, args, "No slabs matched.", [])
    tops = sorted(o["bbox"][5] for o in objs)
    levels: list[float] = []
    for z in tops:
        if not levels or abs(z - levels[-1]) > tol:
            levels.append(z)
    gaps = [levels[i + 1] - levels[i] for i in range(len(levels) - 1)]
    problems = []
    if "count" in args and len(levels) != args["count"]:
        problems.append(f"{len(levels)} levels, expected {args['count']}")
    typical = gaps
    if "first_gap" in args and gaps:
        if not _close(gaps[0], args["first_gap"], tol):
            problems.append(f"first gap {round(gaps[0], 3)} not {args['first_gap']}")
        typical = gaps[1:]
    if "spacing" in args:
        bad = [round(g, 3) for g in typical if not _close(g, args["spacing"], tol)]
        if bad:
            problems.append(f"gaps {bad} differ from {args['spacing']}")
    if "first" in args and not _close(levels[0], args["first"], tol):
        problems.append(f"first level {round(levels[0], 3)} not {args['first']}")
    return Result(
        "levels",
        FAIL if problems else PASS,
        {"levels": [round(z, 3) for z in levels], "gaps": [round(g, 3) for g in gaps]},
        {k: args[k] for k in ("count", "spacing", "first", "first_gap") if k in args},
        "; ".join(problems) or "Levels match.",
        ["Slab thickness and soffit levels.", "Whether a slab covers the whole floor plate."],
    )


def check_closed_solids(snapshot, args, spec):
    objs = [o for o in select(snapshot, args.get("where")) if o.get("type") in ("brep", "extrusion", "subd", "mesh")]
    if not objs:
        return Result("closed_solids", INCONCLUSIVE, 0, "all closed", "No solids matched.", [])
    bad = [
        {"id": o["id"], "name": o.get("name"), "layer": o.get("layer"), "naked_edges": o.get("naked_edges"), "non_manifold": o.get("non_manifold_edges"), "valid": o.get("valid")}
        for o in objs
        if not o.get("solid") or (o.get("naked_edges") or 0) > 0 or (o.get("non_manifold_edges") or 0) > 0 or o.get("valid") is False
    ]
    return Result(
        "closed_solids",
        FAIL if bad else PASS,
        f"{len(objs) - len(bad)}/{len(objs)} closed and valid",
        "all closed, valid, no naked or non-manifold edges",
        "Closed polysurfaces are required for volume, sections and BIM hand-off.",
        ["Self-intersections inside a closed solid.", "Whether the solid is the right shape."],
        bad,
    )


def check_nurbs_only(snapshot, args, spec):
    allowed = args.get("mesh_layers", ["WISE::REF*", "*::REF*"])
    objs = select(snapshot, args.get("where"))
    bad = [
        {"id": o["id"], "layer": o.get("layer"), "type": o.get("type")}
        for o in objs
        if o.get("type") == "mesh" and not any(fnmatch.fnmatch(o.get("layer", ""), pat) for pat in allowed)
    ]
    return Result(
        "nurbs_only",
        FAIL if bad else PASS,
        f"{len(bad)} meshes outside reference layers",
        f"meshes only on {allowed}",
        "AI-generated meshes are references, not deliverables. Rebuild them as NURBS.",
        ["Quality of the NURBS surfaces themselves."],
        bad,
    )


def check_supported(snapshot, args, spec):
    """Nothing floats: every selected object's base sits on the ground or on another object's top."""
    tol = args.get("tol", 0.01)
    ground = args.get("ground_z", 0.0)
    objs = select(snapshot, args.get("where"))
    supports = select(snapshot, args.get("supports")) if args.get("supports") else snapshot.get("objects", [])
    if not objs:
        return Result("supported", INCONCLUSIVE, None, None, "Nothing selected.", [])
    floating = []
    for o in objs:
        x0, y0, z0, x1, y1, z1 = o["bbox"]
        if z0 <= ground + tol:  # on or below ground
            continue
        held = False
        for s in supports:
            if s is o:
                continue
            sx0, sy0, sz0, sx1, sy1, sz1 = s["bbox"]
            overlap_xy = x0 < sx1 + tol and x1 > sx0 - tol and y0 < sy1 + tol and y1 > sy0 - tol
            if overlap_xy and (abs(z0 - sz1) <= tol or sz0 - tol <= z0 <= sz1 + tol):
                held = True
                break
        if not held:
            floating.append({"id": o["id"], "name": o.get("name"), "layer": o.get("layer"), "base_z": round(z0, 4)})
    return Result(
        "supported",
        FAIL if floating else PASS,
        f"{len(floating)} unsupported",
        "0 unsupported",
        "Bounding-box test: each base must touch the ground or rest on a support below.",
        ["Structural adequacy.", "Support for objects whose box overlaps but whose surfaces do not touch."],
        floating,
    )


def check_clashes(snapshot, args, spec):
    """Box-against-box overlaps between two selections (or within one), beyond a tolerance."""
    tol = args.get("tol", 0.005)
    a = select(snapshot, args.get("a", args.get("where")))
    b = select(snapshot, args["b"]) if args.get("b") else a
    same = not args.get("b")
    hits = []
    for i, o in enumerate(a):
        for j, p in enumerate(b):
            if same and j <= i:
                continue
            if o is p:
                continue
            ox0, oy0, oz0, ox1, oy1, oz1 = o["bbox"]
            px0, py0, pz0, px1, py1, pz1 = p["bbox"]
            dx = min(ox1, px1) - max(ox0, px0)
            dy = min(oy1, py1) - max(oy0, py0)
            dz = min(oz1, pz1) - max(oz0, pz0)
            if dx > tol and dy > tol and dz > tol:
                hits.append({"a": o.get("name") or o["id"], "b": p.get("name") or p["id"], "overlap": [round(dx, 3), round(dy, 3), round(dz, 3)]})
    return Result(
        "clashes",
        FAIL if hits else PASS,
        f"{len(hits)} overlaps",
        "0 overlaps",
        "Box against box, like a first-pass clash run. Group repeated hits before reporting them.",
        ["Real surface intersections inside overlapping boxes.", "Clearances smaller than the tolerance."],
        hits,
    )


def check_layers(snapshot, args, spec):
    pattern = args.get("pattern", "WISE::*")
    forbidden = args.get("forbidden", ["Default", "Layer 01", "Layer 0*"])
    bad = []
    for o in select(snapshot, args.get("where")):
        layer = o.get("layer", "")
        if not fnmatch.fnmatch(layer, pattern) or any(fnmatch.fnmatch(layer, f) for f in forbidden):
            bad.append({"id": o["id"], "layer": layer})
    return Result("layers", FAIL if bad else PASS, f"{len(bad)} off-standard", f"all on {pattern}", "Office layer standard.", ["Whether objects are on the right layer, only that the layer follows the standard."], bad)


def check_tagged(snapshot, args, spec):
    keys = args.get("keys", ["wise.stage", "wise.role", "wise.basis"])
    bases = set(specmod.BASES)
    bad = []
    for o in select(snapshot, args.get("where")):
        user = o.get("user") or {}
        missing = [k for k in keys if not user.get(k)]
        wrong_basis = user.get("wise.basis") and user.get("wise.basis") not in bases
        if missing or wrong_basis:
            bad.append({"id": o["id"], "name": o.get("name"), "missing": missing, "basis": user.get("wise.basis")})
    return Result(
        "tagged",
        FAIL if bad else PASS,
        f"{len(bad)} untagged",
        f"every object carries {keys}",
        "Provenance travels with the geometry, so a reviewer can see what was measured and what was guessed.",
        ["Whether the tag is true."],
        bad,
    )


def check_area(snapshot, args, spec):
    """Sum of plan areas (object 'plan_area', else top-face area estimate) against a target."""
    objs = select(snapshot, args.get("where", {"role": "slab"}))
    if not objs:
        return Result("area", INCONCLUSIVE, None, args.get("target"), "Nothing selected.", [])
    missing = [o["id"] for o in objs if o.get("plan_area") is None]
    if missing:
        return Result("area", INCONCLUSIVE, None, args.get("target"), f"{len(missing)} objects have no plan_area in the snapshot.", ["Re-snapshot with plan areas."])
    total = sum(o["plan_area"] for o in objs)
    target = args["target"]
    tol = args.get("tol_pct", 2.0)
    pct = 100 * (total - target) / target if target else 0
    return Result(
        "area",
        PASS if abs(pct) <= tol else FAIL,
        round(total, 2),
        f"{target} ± {tol}%",
        f"Off by {pct:+.1f}%. Name the measurement method in the spec (GIA, GEA, NIA) and check 1 level by hand.",
        ["Which measurement standard the brief means.", "Voids and shafts unless modelled."],
    )


def check_height(snapshot, args, spec):
    objs = select(snapshot, args.get("where"))
    if not objs:
        return Result("height", INCONCLUSIVE, None, args, "Nothing selected.", [])
    b = union_bbox(objs)
    h = b[5] - args.get("ground_z", 0.0)
    tol = args.get("tol", 0.05)
    ok = True
    if "eq" in args and not _close(h, args["eq"], tol):
        ok = False
    if "max" in args and h > args["max"] + tol:
        ok = False
    return Result("height", PASS if ok else FAIL, round(h, 3), {k: args[k] for k in ("eq", "max") if k in args}, "Top of selection above ground.", ["Roof features excluded from planning height."])


def check_parameters(snapshot, args, spec):
    """Every parameter has a basis; inferred or assumed values sit inside their range; unknowns are listed, never silently filled."""
    rows = specmod.basis_table(spec)
    unknown = [r["name"] for r in rows if r["basis"] == "unknown"]
    out_of_range = [
        r["name"]
        for r in rows
        if isinstance(r["range"], list) and r["value"] != "" and not (r["range"][0] <= r["value"] <= r["range"][1])
    ]
    status = FAIL if out_of_range else (INCONCLUSIVE if unknown and args.get("unknowns_block", True) else PASS)
    return Result(
        "parameters",
        status,
        {"unknown": unknown, "out_of_range": out_of_range},
        "no unknowns at this gate, every value in range",
        "Unknowns block the gate until a person decides them or accepts an assumption with a range.",
        ["Whether the measured values were measured correctly."],
    )


def check_change_budget(snapshot, args, spec, previous=None):
    """Compare with the previous checkpoint: only the allowed layers may change."""
    if previous is None:
        return Result("change_budget", INCONCLUSIVE, None, args, "No previous snapshot to compare.", [])
    d = diff(previous, snapshot, args.get("tol", 1e-6))
    allowed = args.get("allowed_layers", [])
    touched = sorted({c["layer"] for c in d["added"] + d["removed"] + d["modified"]})
    outside = [l for l in touched if not any(fnmatch.fnmatch(l, pat) for pat in allowed)]
    max_changes = args.get("max_changes")
    n = len(d["added"]) + len(d["removed"]) + len(d["modified"])
    ok = not outside and (max_changes is None or n <= max_changes)
    return Result(
        "change_budget",
        PASS if ok else FAIL,
        {"added": len(d["added"]), "removed": len(d["removed"]), "modified": len(d["modified"]), "layers": touched},
        {"allowed_layers": allowed, "max_changes": max_changes},
        ("Touched layers outside the budget: " + ", ".join(outside)) if outside else "Changes stayed inside the budget.",
        ["Changes to document settings, views and materials."],
        [c for c in d["removed"] + d["modified"] if c["layer"] in outside],
    )


def check_invariants(snapshot, args, spec, baseline=None):
    """Model-to-better-model: the outline and height of the original must survive the upgrade."""
    if baseline is None:
        return Result("invariants", INCONCLUSIVE, None, args, "No baseline snapshot.", [])
    where = args.get("where")
    a = union_bbox(select(baseline, where))
    b = union_bbox(select(snapshot, where))
    if a is None or b is None:
        return Result("invariants", INCONCLUSIVE, None, args, "Selection empty in baseline or current.", [])
    tol = args.get("tol", 0.05)
    dims_a = [a[3] - a[0], a[4] - a[1], a[5] - a[2]]
    dims_b = [b[3] - b[0], b[4] - b[1], b[5] - b[2]]
    names = ["w", "d", "h"]
    keep = args.get("keep", ["w", "d", "h"])
    moved = {n: round(dims_b[i] - dims_a[i], 3) for i, n in enumerate(names) if n in keep and abs(dims_b[i] - dims_a[i]) > tol}
    if "origin" in keep:
        shift = [round(b[i] - a[i], 3) for i in range(3)]
        if any(abs(s) > tol for s in shift):
            moved["origin"] = shift
    return Result(
        "invariants",
        FAIL if moved else PASS,
        {n: round(v, 3) for n, v in zip(names, dims_b)},
        {n: round(v, 3) for n, v in zip(names, dims_a)},
        ("Outline changed: " + str(moved)) if moved else "Outline kept. Show every change next to the original from the same camera.",
        ["Changes inside the outline. Use a silhouette check from fixed cameras for those."],
    )


def check_deviation(snapshot, args, spec):
    """NURBS rebuild against its reference mesh. The snapshot carries deviation stats per tagged pair."""
    pairs = snapshot.get("deviation", [])
    if not pairs:
        return Result("deviation", INCONCLUSIVE, None, args, "No deviation records. Run wise_snapshot.deviation() for rebuilt objects.", [])
    max_tol = args.get("max", 0.10)
    mean_tol = args.get("mean", 0.03)
    bad = [p for p in pairs if p.get("max", 0) > max_tol or p.get("mean", 0) > mean_tol]
    worst = max(pairs, key=lambda p: p.get("max", 0))
    return Result(
        "deviation",
        FAIL if bad else PASS,
        {"worst_max": worst.get("max"), "pairs": len(pairs)},
        {"max": max_tol, "mean": mean_tol},
        "Distance from sampled reference-mesh points to the rebuilt surfaces.",
        ["Detail smaller than the sample spacing.", "Whether the reference mesh itself is right."],
        bad,
    )


def check_render_ready(snapshot, args, spec):
    objs = select(snapshot, args.get("where"))
    budget = args.get("max_mesh_faces", 500_000)
    no_mat = [{"id": o["id"], "layer": o.get("layer")} for o in objs if not o.get("has_material")]
    heavy = sum(o.get("mesh_faces", 0) or 0 for o in objs)
    bad_normals = [{"id": o["id"]} for o in objs if o.get("type") == "mesh" and not o.get("has_normals", True)]
    problems = []
    if no_mat:
        problems.append(f"{len(no_mat)} without material")
    if heavy > budget:
        problems.append(f"{heavy} mesh faces over budget {budget}")
    if bad_normals:
        problems.append(f"{len(bad_normals)} meshes without normals")
    return Result(
        "render_ready",
        FAIL if problems else PASS,
        {"no_material": len(no_mat), "mesh_faces": heavy, "bad_normals": len(bad_normals)},
        {"max_mesh_faces": budget},
        "; ".join(problems) or "Materials, normals and polygon budget are fine for export to D5, Enscape or V-Ray.",
        ["Texture mapping scale. Check it with a test render at a known size.", "Normal-map convention of the renderer."],
        no_mat + bad_normals,
    )


def check_silhouette(snapshot, args, spec):
    from .compare import compare_images

    ref, cur = args.get("reference"), args.get("capture")
    base = spec.get("_base")
    if base:
        from pathlib import Path

        ref = ref and str(Path(base) / ref) if ref and not Path(ref).is_absolute() else ref
        cur = cur and str(Path(base) / cur) if cur and not Path(cur).is_absolute() else cur
    if not ref or not cur:
        return Result("silhouette", INCONCLUSIVE, None, args, "Need reference and capture image paths.", [])
    try:
        scores = compare_images(ref, cur)
    except FileNotFoundError as e:
        return Result("silhouette", INCONCLUSIVE, None, args, f"Missing image: {e}", [])
    min_iou = args.get("min_iou", 0.85)
    min_edge = args.get("min_edge_f1", 0.6)
    ok = scores["iou"] >= min_iou and scores["edge_f1"] >= min_edge
    return Result(
        "silhouette",
        PASS if ok else FAIL,
        scores,
        {"min_iou": min_iou, "min_edge_f1": min_edge},
        "Model captured from the matched camera, compared with the reference outline.",
        ["Anything the reference does not show.", "Depth along the view direction.", "Whether the camera match itself is right."],
    )


def check_textures(snapshot, args, spec):
    """D5 hand-off: texture files must exist on a local disk, and textured materials need a white base colour.

    Field notes: D5 renders textures black when the file is missing, embedded, on another PC
    or a cloud-only placeholder, and renders textured PBR materials black when the base colour is dark.
    """
    mats = snapshot.get("materials")
    if mats is None:
        return Result("textures", INCONCLUSIVE, None, None, "Snapshot has no materials. Re-snapshot with the current wise_rhino.py.", [])
    warn_cloud = args.get("warn_cloud_paths", ["OneDrive", "Dropbox", "Google Drive", "iCloud"])
    min_base = args.get("min_base_rgb", 230)
    missing, cloud, dark = [], [], []
    for m in mats:
        for t in m.get("textures", []):
            if not t.get("exists"):
                missing.append({"material": m.get("name"), "path": t.get("path")})
            elif any(w.lower() in (t.get("path") or "").lower() for w in warn_cloud):
                cloud.append({"material": m.get("name"), "path": t.get("path")})
        if m.get("textures") and min(m.get("diffuse", [255, 255, 255])) < min_base:
            dark.append({"material": m.get("name"), "diffuse": m.get("diffuse")})
    status = FAIL if (missing or dark) else (INCONCLUSIVE if cloud and args.get("cloud_blocks") else PASS)
    detail = []
    if missing:
        detail.append(f"{len(missing)} texture files missing")
    if dark:
        detail.append(f"{len(dark)} textured materials with a dark base colour (set it to white)")
    if cloud:
        detail.append(f"{len(cloud)} textures in a cloud-synced folder: set them to 'Always keep on this device' or copy to a local folder")
    return Result(
        "textures",
        status,
        {"materials": len(mats), "missing": len(missing), "cloud": len(cloud), "dark_base": len(dark)},
        {"missing": 0, "dark_base": 0},
        "; ".join(detail) or "Every texture is a local file and every textured material has a white base.",
        ["Texture scale and mapping. Test a 1 m cube in D5.", "Normal-map convention. D5 expects DirectX."],
        missing + dark + cloud,
    )


def check_clearance(snapshot, args, spec):
    """Plan clearance: the gap in plan between every object in `a` and every object in `b` must be at least `min`.

    Use it for circulation (a 0.9 m route between the living and dining groups), chair pull-out
    space against walls, and door swings. Objects that touch or overlap in plan count as a gap of 0.
    Pairs listed in `allow` (name globs) are skipped, for example chairs that belong at a table.
    `max_z0` ignores anything whose underside is higher than that (palm fronds, pendants, shelves above head height).
    """
    import fnmatch as _fn

    need = float(args.get("min", 0.9))
    head = args.get("max_z0")  # objects whose underside is above this height (fronds, pendants) do not block a floor route
    keep = (lambda o: o["bbox"][2] < float(head)) if head is not None else (lambda o: True)
    a = [o for o in select(snapshot, args.get("a")) if keep(o)]
    b = [o for o in select(snapshot, args.get("b")) if keep(o)] if args.get("b") else a
    allow = args.get("allow", [])
    if not a or not b:
        return Result("clearance", INCONCLUSIVE, None, need, "Nothing selected on one side.", [])
    tight, worst = [], None
    for i, o in enumerate(a):
        for j, p in enumerate(b):
            if o is p or (not args.get("b") and j <= i):
                continue
            na, nb = o.get("name") or o["id"], p.get("name") or p["id"]
            if any(_fn.fnmatch(na, x) or _fn.fnmatch(nb, x) for x in allow):
                continue
            ox0, oy0, _, ox1, oy1, _ = o["bbox"]
            px0, py0, _, px1, py1, _ = p["bbox"]
            gx = max(px0 - ox1, ox0 - px1, 0.0)
            gy = max(py0 - oy1, oy0 - py1, 0.0)
            gap = math.hypot(gx, gy)
            worst = gap if worst is None else min(worst, gap)
            if gap < need - 1e-6:
                tight.append({"a": na, "b": nb, "gap": round(gap, 3)})
    tight.sort(key=lambda t: t["gap"])
    return Result(
        "clearance",
        FAIL if tight else PASS,
        {"smallest_gap": None if worst is None else round(worst, 3), "below_min": len(tight)},
        {"min": need},
        f"Plan gaps between the two selections. {len(tight)} pairs closer than {need} m.",
        ["Gaps measured box to box in plan, so a round table reads as its square.", "Whether the route is continuous from door to window, only each gap."],
        tight,
    )


CHECKS = {
    "units": check_units,
    "envelope": check_envelope,
    "count": check_count,
    "levels": check_levels,
    "closed_solids": check_closed_solids,
    "nurbs_only": check_nurbs_only,
    "supported": check_supported,
    "clashes": check_clashes,
    "layers": check_layers,
    "tagged": check_tagged,
    "area": check_area,
    "height": check_height,
    "parameters": check_parameters,
    "change_budget": check_change_budget,
    "invariants": check_invariants,
    "deviation": check_deviation,
    "render_ready": check_render_ready,
    "silhouette": check_silhouette,
    "textures": check_textures,
    "clearance": check_clearance,
}


def run_check(name: str, snapshot: dict, args: dict, spec: dict, previous=None, baseline=None) -> Result:
    if name not in CHECKS:
        return Result(name, INCONCLUSIVE, None, None, f"Unknown check '{name}'. Known: {', '.join(sorted(CHECKS))}.")
    fn = CHECKS[name]
    args = specmod.resolve(args or {}, spec)
    if name == "change_budget":
        return fn(snapshot, args, spec, previous=previous)
    if name == "invariants":
        return fn(snapshot, args, spec, baseline=baseline)
    return fn(snapshot, args, spec)


def run_stage(spec: dict, stage_id: str, snapshot: dict, previous=None, baseline=None) -> dict:
    stage = next((s for s in spec.get("stages", []) if s.get("id") == stage_id), None)
    if stage is None:
        raise KeyError(f"No stage '{stage_id}' in spec.")
    results = []
    for entry in stage.get("checks", []):
        (name, args), = entry.items() if isinstance(entry, dict) else ((entry, {}),)
        results.append(run_check(name, snapshot, args or {}, spec, previous, baseline).as_dict())
    statuses = [r["status"] for r in results]
    verdict = FAIL if FAIL in statuses else (INCONCLUSIVE if INCONCLUSIVE in statuses else PASS)
    not_tested = sorted({n for r in results for n in r.get("not_tested", [])})
    return {
        "stage": stage_id,
        "goal": stage.get("goal", ""),
        "verdict": verdict,
        "gate": stage_id in (spec.get("gates") or []),
        "results": results,
        "not_tested": not_tested,
        "objects": len(snapshot.get("objects", [])),
    }


# --------------------------------------------------------------------- diff

def diff(before: dict, after: dict, tol: float = 1e-6) -> dict:
    a = {o["id"]: o for o in before.get("objects", [])}
    b = {o["id"]: o for o in after.get("objects", [])}
    added = [{"id": i, "layer": b[i].get("layer", ""), "name": b[i].get("name")} for i in b.keys() - a.keys()]
    removed = [{"id": i, "layer": a[i].get("layer", ""), "name": a[i].get("name")} for i in a.keys() - b.keys()]
    modified = []
    for i in a.keys() & b.keys():
        oa, ob = a[i], b[i]
        moved = any(abs(x - y) > tol for x, y in zip(oa["bbox"], ob["bbox"]))
        relayered = oa.get("layer") != ob.get("layer")
        if moved or relayered or oa.get("volume") != ob.get("volume"):
            modified.append({"id": i, "layer": ob.get("layer", ""), "name": ob.get("name"), "moved": moved, "relayered": relayered})
    return {"added": added, "removed": removed, "modified": modified}
