# -*- coding: utf-8 -*-
"""S6_assets: replace furniture proxies with downloaded 3D Warehouse SketchUp models, as blocks.

For each item folder in assets/3dwarehouse/<NN_item>/ the first .skp (or the file named in pick.txt)
is imported once, turned into a block definition with its base point at the bottom centre, and
inserted at every proxy it replaces: same bottom centre, rotated to the proxy's facing.
Products keep their real size (mode "real"). Soft or linear things are fitted to the proxy (mode "fit").
Proxies are hidden, never deleted, so the layout can be compared and restored.
Real-size differences are reported, not hidden: the checks then show what the real products do to the plan.

Rev 7: per-item finishes. After import (and isolate), nested blocks are flattened and every piece gets a WISE_
material chosen from its original material name and colour (FINISH), before the block is made. Plant pieces are
deleted from the coffee table. Decor without proxies is inserted from the PLACE table.
"""
from __future__ import print_function
import json, os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402
import Rhino  # noqa: E402
import scriptcontext as sc  # noqa: E402
import System  # noqa: E402
import System.Drawing  # noqa: E402

G = Rhino.Geometry
doc = sc.doc
W_ROOM = k.params()["room_w"]
ASSETS = os.path.join(os.environ["WISE_PROJECT"], "assets", "3dwarehouse")
STAGE = "S6_assets"

# item folder: (proxy names, role, mode, rotation in degrees per proxy name prefix)
# SketchUp models face -Y by convention. Rotations turn that front to the proxy's facing.
ITEMS = [   # (folder, proxy names (a trailing * is a prefix), role, mode, rotations, one instance for the whole group?)
    ("01_sofa",            ["sofa_L"],                       "sofa",         "real", {"": 0},   False),   # right-hand chaise sectional: seat faces -y, chaise at the right
    ("02_coffee_table",    ["coffee_table"],                 "coffee_table", "real", {"": 0},   False),
    ("03_barrel_chair",    ["barrel_chair_*"],               "armchair",     "real", {"": 90},  False),   # rev 7: +180, face -x towards the sofa
    ("04_lounge_armchair", ["lounge_chair_*"],               "armchair",     "real", {"": 0},   False),
    ("05_side_table",      ["drum_side_table", "drum_side_table_2", "side_table"], "coffee_table", "real", {"": 0}, False),
    ("06_dining_table",    ["dining_table"],                 "table",        "real", {"": 90},  False),
    ("07_dining_chair",    ["chair_L*", "chair_R*"],         "chair",        "real", {"chair_L": 90, "chair_R": -90}, False),
    ("08_linear_pendant",  ["pendant"],                      "light",        "bar",  {"": 0},   False),   # rev 8: real bar, rods stay as suspension
    ("09_globe_lamp",      ["globe_lamp*"],                  "lamp",         "real", {"": 0},   True),    # globe and its base, on the 0.70 table
    ("10_planter_palm",    ["palm_*"],                       "plant",        "real", {"": 0},   True),
    ("11_rug",             ["rug"],                          "rug",          "fit",  {"": 90},  False),   # rev 7: source turned 90 so its long side runs along x
    ("12_sideboard_console", ["sideboard_R"],                "sideboard",    "real", {"": -90}, False),
    ("16_console_open",    ["console"],                      "sideboard",    "real", {"": 0},   False),   # D02, open to -y
]
FALLBACK = {"16_console_open": "12_sideboard_console"}   # an empty folder borrows this folder's file
# mode "bar": (centre x, centre y, lowest z, length along y). Only the long axis is scaled; height and thickness stay real.
BAR = {"08_linear_pendant": (7.95, 5.60, 1.60, 1.80)}
KEEP_LOW = {"08_linear_pendant": 0.12}   # keep only pieces lying within 0.12 m of the bottom: no wires, no square canopies
Z_OFFSET = {"11_rug": 0.002}             # rug underside 2 mm above the board tops, so it does not z-fight them
GEOM_DROP = {"02_coffee_table": 0.45}    # delete pieces reaching higher than this above the model base (the plant)
GEOM_DROP_FRAC = {"02_coffee_table": 0.45}   # ...and pieces whose bottom sits above this fraction of the model's height
PREFER = {"02_coffee_table": "32_coffee_table"}   # use this folder's file for the same proxies when it has one

# Per-item finishes: (rgb, roughness, metallic, emission rgb or None). Keys say how pieces are sorted:
#   all                 every piece
#   upholstery / frame  by original material name, then piece names, then colour (darker than 30% -> frame)
#   top / base          the largest flat piece (and pieces level with it) is the top, the rest the base
#   body / diffuser     light-emitting pieces by name (for the globe lamp, else the largest round piece), the rest the body
# A finish of None keeps the imported material; "PARENT" makes the pieces take the instance's material, so each
# instance can have its own colour (cushions). An optional 5th value is the opacity.
FINISH = {
    "01_sofa":            {"upholstery": ((200, 186, 165), 0.9, 0.0, None), "frame": ((40, 34, 30), 0.5, 0.0, None)},
    "02_coffee_table":    {"all": ((92, 60, 40), 0.35, 0.0, None)},
    "03_barrel_chair":    {"upholstery": ((128, 108, 90), 0.9, 0.0, None), "frame": ((60, 40, 28), 0.45, 0.0, None)},
    "04_lounge_armchair": {"upholstery": ((150, 126, 100), 0.85, 0.0, None), "frame": ((58, 40, 28), 0.4, 0.0, None)},
    "05_side_table":      {"all": ((72, 48, 32), 0.4, 0.0, None)},
    "06_dining_table":    {"top": ((110, 72, 48), 0.35, 0.0, None), "base": ((50, 42, 35), 0.45, 1.0, None)},
    "07_dining_chair":    {"upholstery": ((210, 198, 180), 0.9, 0.0, None), "frame": ((58, 40, 28), 0.4, 0.0, None)},
    "08_linear_pendant":  {"body": ((60, 48, 38), 0.35, 1.0, None), "diffuser": ((255, 244, 228), 0.5, 0.0, (255, 220, 170))},
    "11_rug":             {"all": ((124, 96, 70), 0.95, 0.0, None)},
    "12_sideboard_console": {"all": ((92, 60, 40), 0.4, 0.0, None)},
    "16_console_open":    {"all": ((92, 60, 40), 0.4, 0.0, None)},
    "09_globe_lamp":      {"body": None, "diffuser": ((250, 244, 232), 0.6, 0.0, (255, 220, 170), 0.5)},   # opal, light shows through
    "17_cushions":        {"all": "PARENT"},
    "20_vases_bronze":    {"all": ((150, 110, 65), 0.3, 1.0, None)},     # brass
    "21_lotus":           {"all": ((160, 120, 70), 0.3, 1.0, None)},     # brass
    "26_glass_vases":     {"all": ((150, 95, 45), 0.05, 0.0, None, 0.45)},   # D10 amber glass
    "28_bowl":            {"all": ((45, 38, 33), 0.5, 0.0, None)},       # D13 dark bowl
    "29_pebble":          {"all": ((225, 220, 212), 0.4, 0.0, None)},    # D16 white stone
    "30_wood_vessels":    {"all": ((60, 42, 30), 0.5, 0.0, None)},       # D14 turned dark wood
    "31_tray":            {"all": ((92, 60, 40), 0.35, 0.0, None)},      # D15 walnut tray
    "32_coffee_table":    {"all": ((92, 60, 40), 0.35, 0.0, None)},      # wood, real size
}
CUSHION = {"chocolate": ((78, 58, 45), 0.9, 0.0, None), "taupe": ((150, 128, 105), 0.9, 0.0, None),
           "sage": ((125, 122, 104), 0.9, 0.0, None)}
WHITE_BOX = ((238, 234, 226), 0.8, 0.0, None)
PLANT_DELETE = set(["02_coffee_table", "32_coffee_table"])
KW = {
    "upholstery": ("fabric", "velvet", "boucle", "cloth", "linen", "leather", "textile", "cushion", "seat"),
    "wood": ("wood", "walnut", "oak", "timber", "leg", "veneer"),
    "metal": ("metal", "steel", "brass", "chrome", "iron", "aluminium"),
    "plant": ("plant", "leaf", "pot", "cactus", "succulent", "green"),
    "diffuser": ("diffuser", "light", "lamp", "led", "bulb", "opal", "acrylic", "glass", "lens", "emit"),
}

# Decor with no proxy: inserted at these points (bottom centre). z None = rest on the asset below
# (or the proxy below if that item was not placed). Positions from DETAIL_SCHEDULE.md and the rev 8 review.
# rotation: degrees, or "auto" (thin side along y, facing -y). scale: None, a factor, ("h", height) or ("w", plan width).
# An optional 7th value names a CUSHION colour for that instance (the block's pieces take it "by parent").
CUSHION_X = [0.30 + i * 2.50 / 6 for i in range(7)]        # 7 along the sofa back, x 0.30-2.80, centres
CUSHION_W = (2.50 / 6) - 0.05                               # each scaled so neighbours are 0.05 m apart
# z may also be "low:<folder>": the top of that console's lower shelf, found from the block's flat pieces.
PLACE = {   # folder: [(name, x, y, z, rotation_deg, scale, colour)]
    "17_cushions": [("cushion_sofa_%d" % i, x, 7.0, 0.45, "auto", ("w", CUSHION_W), c) for i, (x, c) in
                    enumerate(zip(CUSHION_X, ["chocolate", "taupe", "sage", "taupe", "chocolate", "sage", "taupe"]))]
                   + [("cushion_lounge_0", 3.225, 8.55, 0.45, "auto", None, "taupe"),
                      ("cushion_lounge_1", 4.465, 8.55, 0.45, "auto", None, "taupe")],
    "18_book_stacks": [("books_coffee", 4.30, 6.85, None, 12, None),                          # D07, on the table top
                       ("books_console_top_0", 0.90, 4.68, None, 0, None), ("books_console_top_1", 2.30, 4.64, None, 8, None),
                       ("books_console_low_0", 1.05, 4.66, "low:16_console_open", 0, None),
                       ("books_console_low_1", 1.45, 4.66, "low:16_console_open", 4, None)],
    "21_lotus": [("lotus", 0.90, 4.68, None, 0, ("w", 0.30))],                    # D12, on the console book stack
    "22_coffee_table_decor": [("cactus", 3.85, 7.10, None, 0, ("h", 0.12))],      # D14, on the coffee table top
    "23_centrepiece": [("centrepiece", 7.95, 6.40, None, 0, None)],               # D15, on the tray on the dining table
    "28_bowl": [("bowl", 2.20, 4.70, "low:16_console_open", 0, ("w", 0.38))],     # D13, console lower shelf
    "29_pebble": [("pebble_drum", 5.55, 5.60, None, 20, ("w", 0.12))],            # D16, on drum_side_table_2
    "30_wood_vessels": [("wood_vessels", 3.75, 6.88, None, 0, ("h", 0.16))],      # D14b, with the cactus
    "31_tray": [("tray", 7.95, 6.40, None, 0, ("w", 0.45))],                      # D15, under the centrepiece
}
# Placement order: supports before what rests on them (books before the lotus, the tray before the centrepiece).
PLACE_ORDER = ["17_cushions", "18_book_stacks", "28_bowl", "29_pebble", "22_coffee_table_decor", "30_wood_vessels",
               "31_tray", "21_lotus", "23_centrepiece"]
# Art (D04, D05): fitted, uniform scale, into the given width x height on the panel face, facing into the room.
# (side, centre y, centre z, width, height, S2 proxies hidden when the file exists)
ART = {"24_art_left": ("L", 5.5, 1.70, 1.6, 1.5, ["art_L_*"]), "25_art_right": ("R", 3.6, 1.75, 1.3, 1.6, ["art_R_*"])}
ART_FACE, PANEL = 0.04, 0.018   # art face this far off the wall; panel face (art never cuts into it)

# Shelf dressing (D07-D11): read from the S2 boards in the document (names and boxes), so the z values are the
# real board tops. On every board: a row of upright books (R, spines to the room) or a horizontal stack (S),
# plus an object: V brass vase, G glass vase, C sculpture, P pebble, W wood vessel. About 1 in 4 boards holds one
# thing only. No two neighbouring boards match. Objects stand 0.03 back from the front edge, 0.03 clear of uprights.
KIND = {"R": "19_book_rows", "S": "18_book_stacks", "V": "20_vases_bronze", "G": "26_glass_vases",
        "C": "27_sculptures", "P": "29_pebble", "W": "30_wood_vessels"}
SUBST = {"R": ["R", "S"], "S": ["S", "R"], "V": ["V", "G", "C", "W"], "G": ["G", "V", "C", "W"],
         "C": ["C", "V", "W", "G"], "P": ["P", "C", "W", "V"], "W": ["W", "C", "V", "G"]}
# M05: (bay, shelf level from the bottom) -> (books or None, [objects], books at the low-y end "L" or high-y end "R")
M05_PLAN = {
    (0, 0): ("R", ["V"], "L"), (1, 0): ("S", ["W"], "R"), (2, 0): ("R", ["C"], "R"),
    (0, 1): ("S", ["G"], "R"), (1, 1): (None, ["C"], "-"), (2, 1): ("S", ["P"], "L"),
    (0, 2): ("R", ["W"], "L"), (1, 2): ("R", ["G"], "R"), (2, 2): (None, ["V"], "-"),
    (0, 3): (None, ["G"], "-"), (1, 3): ("S", ["V"], "L"), (2, 3): ("R", ["P"], "R"),
    (0, 4): ("S", ["C"], "R"), (1, 4): ("R", ["P"], "L"), (2, 4): ("S", ["G"], "L"),
    (0, 5): ("R", ["W"], "R"), (1, 5): ("R", [], "-"),   # (2, 5) is the closed step-back cubby
}
# M07 (one 1.78 m bay): level -> (books, [objects], order of the items along y)
M07_PLAN = {
    "stone": ("S", ["V"], "L"),
    0: ("R", ["V", "P"], "L"), 1: ("S", ["G"], "R"), 2: ("R", ["C", "W"], "R"), 3: (None, ["V"], "-"),
}
CLEAR, GAP, SETBACK = 0.03, 0.03, 0.03
SUPPORT_ROLES = ("table", "coffee_table", "sideboard", "decor")


def tag(attrs, role, source):
    for key, val in (("wise.stage", STAGE), ("wise.role", role), ("wise.basis", "assumed"), ("wise.source", source)):
        attrs.SetUserString(key, val)


def find_proxies(names):
    out = []
    es = Rhino.DocObjects.ObjectEnumeratorSettings()
    es.HiddenObjects = True   # proxies hidden by an earlier run must be found again
    for o in doc.Objects.GetObjectList(es):
        n = o.Attributes.Name or ""
        if o.Attributes.GetUserString("wise.stage") not in ("S2_joinery", "S3_furniture"):
            continue
        if any(n == x or (x.endswith("*") and n.startswith(x[:-1])) for x in names):
            out.append(o)
    return out


class Group(object):
    """Several proxies standing in for one object (a palm, a pendant with its rods)."""
    def __init__(self, objs):
        self.objs = objs
        self.Attributes = objs[0].Attributes
        self.bb = bbox_of(objs)


def bbox_of(objs):
    bb = G.BoundingBox.Empty
    for o in objs:
        bb.Union(o.Geometry.GetBoundingBox(True))
    return bb


def pick_file(folder):
    p = os.path.join(folder, "pick.txt")
    if os.path.exists(p):
        name = open(p).read().strip()
        if name and os.path.exists(os.path.join(folder, name)):
            return os.path.join(folder, name)
    skps = sorted(f for f in os.listdir(folder) if f.lower().endswith(".skp"))
    return os.path.join(folder, skps[0]) if skps else None


# Files that carry more than the product (a table sold with its chairs, a sheet of chair variants):
# keep only the piece whose size is closest to the target (length, width, height in metres).
ISOLATE = {"06_dining_table": (2.6, 1.0, 0.76), "07_dining_chair": (0.55, 0.5, 0.85),
           "17_cushions": (0.50, 0.18, 0.48),      # one cushion out of the set
           "20_vases_bronze": (0.18, 0.18, 0.28)}  # one vase out of the set


def _dims(bb):
    return sorted([bb.Max.X - bb.Min.X, bb.Max.Y - bb.Min.Y]) + [bb.Max.Z - bb.Min.Z]


def isolate(objs, target):
    """Explode up to three levels until the candidates are separate pieces, keep the best match, delete the rest."""
    want = sorted(target[:2]) + [target[2]]
    for _ in range(3):
        if len(objs) > 1:
            break
        o = objs[0]
        if not isinstance(o, Rhino.DocObjects.InstanceObject):
            break
        pieces = []
        for g in o.GetSubObjects():   # one level down, transformed into world space
            gid = doc.Objects.Add(g.Geometry, g.Attributes) if hasattr(g, "Geometry") else None
            if gid:
                pieces.append(doc.Objects.FindId(gid))
        if not pieces:
            break
        doc.Objects.Delete(o, True)
        objs = pieces
    def err_bb(bb):
        d = _dims(bb)
        return sum(abs(x - y) / y for x, y in zip(d, want))
    # Candidates: every single piece, and clusters of pieces that sit together along the sheet's long axis
    # (a chair split into seat, back and legs is a cluster; a sheet of chair variants is several clusters).
    allbb = bbox_of(objs)
    ax = 0 if (allbb.Max.X - allbb.Min.X) >= (allbb.Max.Y - allbb.Min.Y) else 1
    lo = lambda o: (o.Geometry.GetBoundingBox(True).Min.X if ax == 0 else o.Geometry.GetBoundingBox(True).Min.Y)
    hi = lambda o: (o.Geometry.GetBoundingBox(True).Max.X if ax == 0 else o.Geometry.GetBoundingBox(True).Max.Y)
    clusters, cur, end = [], [], None
    for o in sorted(objs, key=lo):
        if cur and lo(o) > end + 0.05:
            clusters.append(cur)
            cur, end = [], None
        cur.append(o)
        end = hi(o) if end is None else max(end, hi(o))
    if cur:
        clusters.append(cur)
    cands = [[o] for o in objs] + [c for c in clusters if len(c) > 1]
    best = min(cands, key=lambda c: err_bb(bbox_of(c)))
    keep_ids = set(o.Id for o in best)
    drop = [o for o in objs if o.Id not in keep_ids]
    for o in drop:
        doc.Objects.Delete(o, True)
    return best, len(drop)


MS = Rhino.DocObjects.ObjectMaterialSource
_MATS = {}


def c4(rgb):
    return Rhino.Display.Color4f(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0, 1.0)


def purge():
    """Once per run, before any import: drop our old block definitions, then our old WISE_S6_ materials."""
    for folder in [i[0] for i in ITEMS] + list(PREFER.values()) + list(PLACE) + list(ART) + [KIND[c] for c in KIND]:
        d = doc.InstanceDefinitions.Find("WISE_" + folder)
        if d is not None:
            doc.InstanceDefinitions.Delete(d.Index, True, True)
    gone = 0
    for rm in [r for r in doc.RenderMaterials if (r.Name or "").startswith("WISE_S6_")]:
        try:
            if doc.RenderMaterials.Remove(rm):
                gone += 1
        except Exception:
            pass
    return gone


def wise_material(name, spec):
    """WISE_ render material, made once per run and reused (stale ones were purged at the start)."""
    if name in _MATS:
        return _MATS[name]
    rgb, rough, metal, emit = spec[:4]
    opacity = spec[4] if len(spec) > 4 else 1.0
    m = Rhino.DocObjects.Material()
    m.Name = name
    m.DiffuseColor = System.Drawing.Color.FromArgb(int(rgb[0]), int(rgb[1]), int(rgb[2]))
    m.ToPhysicallyBased()
    pb = m.PhysicallyBased
    pb.BaseColor = c4(rgb)
    pb.Roughness = rough
    pb.Metallic = metal
    if emit:
        pb.Emission = c4(emit)
    if opacity < 1.0:
        pb.Opacity = opacity
    rm = Rhino.Render.RenderMaterial.FromMaterial(m, doc)
    rm.Name = name
    doc.RenderMaterials.Add(rm)
    _MATS[name] = (rm, m)
    return _MATS[name]


def assign(attrs, mat):
    if mat == "PARENT":
        attrs.MaterialSource = MS.MaterialFromParent
        return
    rm, m = mat
    try:
        attrs.RenderMaterial = rm
    except Exception:
        attrs.MaterialIndex = doc.Materials.Add(m)
    attrs.MaterialSource = MS.MaterialFromObject


def orig_material(o, inherited):
    """(material name, (r, g, b) or None) as imported; by-parent pieces inherit their block's."""
    a = o.Attributes
    if a.MaterialSource == MS.MaterialFromParent:
        return inherited
    name, col = "", None
    try:
        idx = a.MaterialIndex if a.MaterialSource == MS.MaterialFromObject else doc.Layers[a.LayerIndex].RenderMaterialIndex
        if idx >= 0:
            m = doc.Materials[idx]
            name = m.Name or ""
            c = m.DiffuseColor
            col = (c.R, c.G, c.B)
    except Exception:
        pass
    if not name:
        try:
            rm = o.RenderMaterial
            name = rm.Name if rm is not None else ""
        except Exception:
            pass
    return (name, col) if (name or col) else inherited


def flatten(objs, limit=20000):
    """Explode nested blocks into plain pieces: [(object, (material name, colour), [names])]."""
    out, todo, n = [], [(o, ("", None), []) for o in objs], 0
    while todo and n < limit:
        n += 1
        o, inh, names = todo.pop()
        if isinstance(o, Rhino.DocObjects.InstanceObject):
            here = orig_material(o, inh)
            d = o.InstanceDefinition
            dn = (d.Name or "") if d is not None else ""
            for g in (o.GetSubObjects() or []):
                gid = doc.Objects.Add(g.Geometry, g.Attributes)
                q = doc.Objects.FindId(gid) if gid != System.Guid.Empty else None
                if q is not None:
                    todo.append((q, here, names + [dn, g.Attributes.Name or ""]))
            doc.Objects.Delete(o, True)
        else:
            try:
                lname = doc.Layers[o.Attributes.LayerIndex].FullPath
            except Exception:
                lname = ""
            out.append((o, orig_material(o, inh), names + [o.Attributes.Name or "", lname]))
    return out


def _has(words, texts):
    texts = [t.lower() for t in texts if t]
    return any(w in t for w in words for t in texts)


def _lum(col):
    if col is None:
        return 0.5
    return (0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2]) / 255.0


def _green(col):
    return col is not None and col[1] > 50 and col[1] > 1.15 * col[0] and col[1] > 1.15 * col[2]


def recolour(pieces, folder):
    """Give each piece a WISE_ material by FINISH[folder]. Returns (geometries, attributes, counts)."""
    fin = FINISH.get(folder)
    counts = {}
    keep = []
    bball = G.BoundingBox.Empty
    for o, _, _ in pieces:
        bball.Union(o.Geometry.GetBoundingBox(True))
    z0all = bball.Min.Z
    area_all = max((bball.Max.X - bball.Min.X) * (bball.Max.Y - bball.Min.Y), 1e-9)
    for o, (mname, col), names in pieces:
        b = o.Geometry.GetBoundingBox(True)
        if folder in PLANT_DELETE and (_has(KW["plant"], [mname] + names) or _green(col)):
            counts["deleted_plant"] = counts.get("deleted_plant", 0) + 1
            continue
        small = (b.Max.X - b.Min.X) * (b.Max.Y - b.Min.Y) < 0.5 * area_all   # never the table itself
        if folder in GEOM_DROP and small and b.Max.Z - z0all > GEOM_DROP[folder]:
            counts["deleted_tall"] = counts.get("deleted_tall", 0) + 1
            continue
        if folder in GEOM_DROP_FRAC and small and b.Min.Z - z0all > GEOM_DROP_FRAC[folder] * (bball.Max.Z - z0all):
            counts["deleted_high"] = counts.get("deleted_high", 0) + 1
            continue
        if folder in KEEP_LOW and b.Max.Z - z0all > KEEP_LOW[folder]:   # wires and canopies reach higher than the bar
            counts["deleted_above_bar"] = counts.get("deleted_above_bar", 0) + 1
            continue
        keep.append((o, mname, col, names))
    cats = {}
    if fin is not None and "top" in fin and keep:
        bbs = [o.Geometry.GetBoundingBox(True) for o, _, _, _ in keep]
        area = [(b.Max.X - b.Min.X) * (b.Max.Y - b.Min.Y) for b in bbs]
        flat = [i for i, b in enumerate(bbs) if b.Max.Z - b.Min.Z < 0.1]
        ti = max(flat or range(len(keep)), key=lambda i: area[i])
        tz0, tz1 = bbs[ti].Min.Z - 0.01, bbs[ti].Max.Z + 0.01
        for i, b in enumerate(bbs):
            cats[i] = "top" if (b.Min.Z >= tz0 and b.Max.Z <= tz1) else "base"
    if fin is not None and "body" in fin and keep:
        for i, (o, mname, col, names) in enumerate(keep):
            cats[i] = "diffuser" if _has(KW["diffuser"], [mname] + names) else "body"
        if folder == "09_globe_lamp" and "diffuser" not in cats.values():
            # no piece named like a shade: the largest roughly round piece is the globe
            def roundness(i):
                b = keep[i][0].Geometry.GetBoundingBox(True)
                d = sorted([b.Max.X - b.Min.X, b.Max.Y - b.Min.Y, b.Max.Z - b.Min.Z])
                return (d[0] / d[2] if d[2] > 0 else 0) > 0.7, d[0] * d[1] * d[2]
            gi = max(range(len(keep)), key=roundness)
            cats[gi] = "diffuser"
    geoms, attrs = [], []
    for i, (o, mname, col, names) in enumerate(keep):
        a = o.Attributes.Duplicate()
        if fin is not None:
            if "all" in fin:
                cat = "all"
            elif "top" in fin or "body" in fin:
                cat = cats[i]
            else:
                if _has(KW["upholstery"], [mname]):
                    cat = "upholstery"
                elif _has(KW["wood"] + KW["metal"], [mname]):
                    cat = "frame"
                elif _has(KW["upholstery"], names):
                    cat = "upholstery"
                elif _has(KW["wood"] + KW["metal"], names):
                    cat = "frame"
                else:
                    cat = "frame" if _lum(col) < 0.30 else "upholstery"
            if fin[cat] == "PARENT":
                assign(a, "PARENT")
            elif fin[cat] is not None:
                assign(a, wise_material("WISE_S6_%s_%s" % (folder, cat), fin[cat]))
            counts[cat] = counts.get(cat, 0) + 1
        geoms.append(o.Geometry.Duplicate())
        attrs.append(a)
    for o, _, _ in pieces:
        doc.Objects.Delete(o, True)
    return geoms, attrs, counts


def import_as_block(path, block_name, target=None, folder=None):
    old = doc.InstanceDefinitions.Find(block_name)
    if old is not None:
        doc.InstanceDefinitions.Delete(old.Index, True, True)
    before = set(o.Id for o in doc.Objects)
    ok = False
    try:
        ok = doc.Import(path)
    except Exception:
        ok = Rhino.RhinoApp.RunScript('_-Import "%s" _Enter' % path, False)
    new = [o for o in doc.Objects if o.Id not in before]
    if not new:
        return None, None, "import returned nothing (%s)" % ok, None, {}
    dropped = 0
    if target:
        new, dropped = isolate(new, target)
    counts = {}
    if folder in FINISH or folder in PLANT_DELETE or folder in KEEP_LOW or folder in GEOM_DROP or folder in GEOM_DROP_FRAC:
        geoms, attrs, counts = recolour(flatten(new), folder)      # per-item finish before the block is made
    else:
        geoms = [o.Geometry.Duplicate() for o in new]
        attrs = [o.Attributes.Duplicate() for o in new]
        for o in new:
            doc.Objects.Delete(o, True)
    if not geoms:
        return None, None, "nothing left after recolour", None, counts
    bb = G.BoundingBox.Empty
    for g in geoms:
        bb.Union(g.GetBoundingBox(True))
    base = G.Point3d((bb.Min.X + bb.Max.X) / 2.0, (bb.Min.Y + bb.Max.Y) / 2.0, bb.Min.Z)
    idx = doc.InstanceDefinitions.Add(block_name, "WiseStack asset from " + os.path.basename(path), base, geoms, attrs)
    # Surface to rest things on: the top of the large flat-ish pieces (a table top, not the plant on it), and every
    # piece's box, for finding a console's lower shelf. All relative to the base point.
    area_all = max((bb.Max.X - bb.Min.X) * (bb.Max.Y - bb.Min.Y), 1e-9)
    pieces = []
    for g in geoms:
        gb = g.GetBoundingBox(True)
        pieces.append((gb.Min.X - base.X, gb.Min.Y - base.Y, gb.Min.Z - base.Z, gb.Max.X - base.X, gb.Max.Y - base.Y, gb.Max.Z - base.Z))
    big = [pc[5] for pc in pieces if (pc[3] - pc[0]) * (pc[4] - pc[1]) >= 0.3 * area_all]
    BLOCK_INFO[block_name] = {"surface": max(big) if big else bb.Max.Z - base.Z, "pieces": pieces}
    size = [round(bb.Max.X - bb.Min.X, 3), round(bb.Max.Y - bb.Min.Y, 3), round(bb.Max.Z - bb.Min.Z, 3)]
    local = (bb.Min.X - base.X, bb.Min.Y - base.Y, bb.Min.Z - base.Z, bb.Max.X - base.X, bb.Max.Y - base.Y, bb.Max.Z - base.Z)
    if dropped:
        print("%s: kept the best-matching piece, removed %d others" % (block_name, dropped))
    return idx, size, None, local, counts


def world_box(local, xform):
    """Plan box and top of an inserted block: (x0, y0, x1, y1, z0, z1)."""
    x0, y0, z0, x1, y1, z1 = local
    pts = [xform * G.Point3d(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return (min(p.X for p in pts), min(p.Y for p in pts), max(p.X for p in pts), max(p.Y for p in pts),
            min(p.Z for p in pts), max(p.Z for p in pts))


SUPPORTS = []   # (x0, y0, x1, y1, z0, z1, surface z) of placed tables, consoles and decor, for z None in PLACE
BLOCK_INFO = {}  # block name -> {"surface": z, "pieces": [boxes]}, relative to the base point
LOW_SHELF = {}   # folder -> world z of its lower shelf top (consoles)


def surface_z(block_name, xform):
    info = BLOCK_INFO.get(block_name)
    if info is None:
        return None
    return (xform * G.Point3d(0, 0, info["surface"])).Z


def lower_shelf(block_name, xform):
    """Top of the lowest large flat piece above the floor and below the surface (a console's lower shelf)."""
    info = BLOCK_INFO.get(block_name)
    if info is None:
        return None
    area = [(pc[3] - pc[0]) * (pc[4] - pc[1]) for pc in info["pieces"]]
    cands = [pc[5] for pc, a in zip(info["pieces"], area)
             if pc[5] - pc[2] < 0.06 and a > 0.15 and 0.03 < pc[5] < info["surface"] - 0.15]
    return (xform * G.Point3d(0, 0, min(cands))).Z if cands else None


def rest_z(x, y):
    """Top of the highest support under (x, y): placed assets first, then visible proxies."""
    tops = [(b[6] if len(b) > 6 and b[6] is not None else b[5]) for b in SUPPORTS
            if b[0] <= x <= b[2] and b[1] <= y <= b[3] and b[4] < 1.0]
    if tops:
        return max(tops), "asset surface"
    es = Rhino.DocObjects.ObjectEnumeratorSettings()
    for o in doc.Objects.GetObjectList(es):
        if o.Attributes.GetUserString("wise.stage") != "S3_furniture":
            continue
        if o.Attributes.GetUserString("wise.role") not in ("table", "coffee_table", "sideboard"):
            continue
        b = o.Geometry.GetBoundingBox(True)
        if b.Min.X <= x <= b.Max.X and b.Min.Y <= y <= b.Max.Y:
            tops.append(b.Max.Z)
    if tops:
        return max(tops), "proxy"
    return 0.0, "floor (nothing found below)"


s = k.Stage(STAGE)   # clears earlier asset instances only
stale = purge()
for p in find_proxies(["pendant_rod_*", "pendant_canopy_*"]):   # the pendant's suspension stays visible (rev 8)
    doc.Objects.Show(p, True)
report = []
BLOCKS = {}   # folder -> (definition index, size, local box, file), each folder imported once per run


def get_block(folder):
    if folder in BLOCKS:
        return BLOCKS[folder]
    path_dir = os.path.join(ASSETS, folder)
    f = pick_file(path_dir) if os.path.isdir(path_dir) else None
    if not f:
        BLOCKS[folder] = (None, None, None, None, "no .skp in folder")
        return BLOCKS[folder]
    idx, size, err, local, counts = import_as_block(f, "WISE_" + folder, ISOLATE.get(folder), folder)
    BLOCKS[folder] = (idx, size, local, os.path.basename(f), err)
    return BLOCKS[folder]


def insert(folder, name, xform, role="decor", colour=None, layer_sub=None):
    idx, size, local, fname, err = BLOCKS[folder]
    a = Rhino.DocObjects.ObjectAttributes()
    a.LayerIndex = k.w.stage_layer(STAGE, layer_sub or folder)
    a.Name = "asset_" + name
    tag(a, role, fname)
    if colour is not None:
        assign(a, wise_material("WISE_S6_%s_%s" % (folder, colour), CUSHION[colour]))
    doc.Objects.AddInstanceObject(idx, xform, a)
    return world_box(local, xform) + (surface_z("WISE_" + folder, xform),)


def place_xf(x, y, z, deg, fx=1.0, fy=1.0, fz=1.0):
    """Bottom centre to (x, y, z), turned deg about z, scaled in the model's own axes first."""
    return (G.Transform.Translation(G.Vector3d(x, y, z))
            * G.Transform.Rotation(System.Math.PI * deg / 180.0, G.Vector3d.ZAxis, G.Point3d.Origin)
            * G.Transform.Scale(G.Plane.WorldXY, fx, fy, fz))
for item_folder, names, role, mode, rot, grouped in ITEMS:
    folder = item_folder
    pf = PREFER.get(item_folder)
    if pf and os.path.isdir(os.path.join(ASSETS, pf)) and pick_file(os.path.join(ASSETS, pf)):
        folder = pf          # e.g. 32_coffee_table stands in for 02 when it has a file
    path_dir = os.path.join(ASSETS, folder)
    entry = {"item": item_folder, "source_folder": folder}
    proxies = find_proxies(names)
    entry["proxies"] = [p.Attributes.Name for p in proxies]
    for p in proxies:
        doc.Objects.Show(p, True)   # start from visible proxies; only placed items hide them again
    f = pick_file(path_dir) if os.path.isdir(path_dir) else None
    if not f and folder in FALLBACK:
        fb = os.path.join(ASSETS, FALLBACK[folder])
        f = pick_file(fb) if os.path.isdir(fb) else None
        if f:
            entry["fallback"] = FALLBACK[folder]
    if not f:
        entry["status"] = "no .skp in folder, proxies kept"
        report.append(entry)
        continue
    if not proxies:
        entry["status"] = "no proxies found for " + ", ".join(names)
        report.append(entry)
        continue
    idx, size, err, local, counts = import_as_block(f, "WISE_" + folder, ISOLATE.get(folder), folder)
    BLOCKS[folder] = (idx, size, local, os.path.basename(f), err)
    entry.update({"file": os.path.basename(f), "model_size_m": size, "finish": counts})
    if err:
        entry["status"] = err
        report.append(entry)
        continue
    placed = []
    targets = [Group(proxies)] if grouped else proxies
    for p in targets:
        pb = p.bb if grouped else p.Geometry.GetBoundingBox(True)
        name = p.Attributes.Name
        deg = 0
        for prefix, d in rot.items():
            if name.startswith(prefix):
                deg = d
        target = G.Point3d((pb.Min.X + pb.Max.X) / 2.0, (pb.Min.Y + pb.Max.Y) / 2.0, pb.Min.Z + Z_OFFSET.get(folder, 0.0))
        xf = G.Transform.Translation(G.Vector3d(target))
        r = G.Transform.Rotation(System.Math.PI * deg / 180.0, G.Vector3d.ZAxis, G.Point3d.Origin)
        if mode == "bar":
            # only the long axis is scaled (to the bar length), height and thickness stay real; laid along y
            bx, by, bz, blen = BAR[folder]
            if size[0] >= size[1]:
                xform = (G.Transform.Translation(G.Vector3d(bx, by, bz))
                         * G.Transform.Rotation(System.Math.PI / 2.0, G.Vector3d.ZAxis, G.Point3d.Origin)
                         * G.Transform.Scale(G.Plane.WorldXY, blen / size[0], 1.0, 1.0))
            else:
                xform = (G.Transform.Translation(G.Vector3d(bx, by, bz))
                         * G.Transform.Scale(G.Plane.WorldXY, 1.0, blen / size[1], 1.0))
        elif mode == "fit":
            px, py, pz = pb.Max.X - pb.Min.X, pb.Max.Y - pb.Min.Y, max(pb.Max.Z - pb.Min.Z, 0.01)
            # scale in the model's own axes, before rotation: a 90 degree turn swaps which proxy side each model axis must fill
            fx, fy = (px, py) if deg % 180 == 0 else (py, px)
            sc_xf = G.Transform.Scale(G.Plane.WorldXY, fx / size[0] if size[0] else 1.0, fy / size[1] if size[1] else 1.0,
                                      1.0 if role == "rug" else pz / size[2])
            xform = xf * r * sc_xf
        elif mode == "real":
            xform = xf * r
        a = Rhino.DocObjects.ObjectAttributes()
        a.LayerIndex = k.w.stage_layer(STAGE, folder)
        a.Name = "asset_" + name
        tag(a, role, os.path.basename(f))
        doc.Objects.AddInstanceObject(idx, xform, a)
        if role in SUPPORT_ROLES:
            SUPPORTS.append(world_box(local, xform) + (surface_z("WISE_" + folder, xform),))
        if item_folder == "16_console_open":
            LOW_SHELF[item_folder] = lower_shelf("WISE_" + folder, xform)
        for hid in (p.objs if grouped else [p]):
            doc.Objects.Hide(hid, True)   # keep the proxy, hidden, as the layout reference
        placed.append(name)
    proxy_size = [round(v, 3) for v in (pb.Max.X - pb.Min.X, pb.Max.Y - pb.Min.Y, pb.Max.Z - pb.Min.Z)]
    entry.update({"status": "placed", "mode": mode, "replaced": placed, "proxy_size_m": proxy_size})
    report.append(entry)
# Decor without proxies, from PLACE, in PLACE_ORDER so later pieces can rest on earlier ones (lotus on books,
# centrepiece on the tray). Folders that turn out empty are skipped.
for folder in PLACE_ORDER + sorted(f for f in PLACE if f not in PLACE_ORDER):
    rows = PLACE[folder]
    entry = {"item": folder, "mode": "place"}
    if not rows:
        entry["status"] = "skipped: no placements"
        report.append(entry)
        continue
    idx, size, local, fname, err = get_block(folder)
    entry.update({"file": fname, "model_size_m": size})
    if idx is None or err:
        entry["status"] = "skipped: " + (err or "no block")
        report.append(entry)
        continue
    placed = []
    for row in rows:
        name, x, y, z, deg, scale = row[:6]
        colour = row[6] if len(row) > 6 else None
        if deg == "auto":                      # thin side along y, so the cushion faces -y
            deg = 0 if size[1] <= size[0] else 90
        f = 1.0
        if isinstance(scale, tuple):
            f = scale[1] / (size[2] if scale[0] == "h" else max(size[0], size[1]))
        elif scale:
            f = float(scale)
        if isinstance(z, str) and z.startswith("low:"):
            zz = LOW_SHELF.get(z[4:])
            zz, how = (zz, "lower shelf of " + z[4:]) if zz is not None else (0.12, "schedule z (no lower shelf found)")
        elif z is None:
            zz, how = rest_z(x, y)
        else:
            zz, how = z, "given"
        SUPPORTS.append(insert(folder, name, place_xf(x, y, zz, deg, f, f, f), colour=colour))
        placed.append({"name": name, "at": [x, y, round(zz, 3)], "z_from": how, "scale": round(f, 3), "colour": colour})
    entry.update({"status": "placed", "placed": placed})
    report.append(entry)

# Art: each file fitted (uniform scale) into its width x height on the panel face, facing into the room.
for folder in sorted(ART):
    side, yc, zc, wid, hgt, proxy_names = ART[folder]
    proxies = find_proxies(proxy_names)
    for p in proxies:
        doc.Objects.Show(p, True)
    entry = {"item": folder, "mode": "art"}
    idx, size, local, fname, err = get_block(folder)
    if idx is None or err:
        entry["status"] = "skipped: " + (err or "no block") + ", S2 art kept"
        report.append(entry)
        continue
    thin_y = size[1] <= size[0]                        # canvas in the model's x-z plane, front -y (SketchUp)
    cw, cd, ch = (size[0], size[1], size[2]) if thin_y else (size[1], size[0], size[2])
    f = min(wid / cw, hgt / ch)
    d = cd * f
    if side == "L":
        back = max(PANEL, ART_FACE - d)                # face at x 0.04 unless the frame is deeper than that
        xc, deg = back + d / 2.0, (90 if thin_y else 180)
    else:
        back = min(W_ROOM - PANEL, W_ROOM - ART_FACE + d)
        xc, deg = back - d / 2.0, (-90 if thin_y else 0)
    insert(folder, folder[3:], place_xf(xc, yc, zc - ch * f / 2.0, deg, f, f, f), role="artwork")
    for p in proxies:
        doc.Objects.Hide(p, True)
    entry.update({"status": "placed", "file": fname, "model_size_m": size, "scale": round(f, 3),
                  "fitted_m": [round(cw * f, 3), round(ch * f, 3)], "face_x": round(xc + (d / 2.0 if side == "L" else -d / 2.0), 3),
                  "hidden_proxies": len(proxies)})
    report.append(entry)


def boards():
    """Shelf boards from the S2 objects in the document: one dict per board top that can take objects."""
    named = {}
    es = Rhino.DocObjects.ObjectEnumeratorSettings()
    es.HiddenObjects = True
    for o in doc.Objects.GetObjectList(es):
        if o.Attributes.GetUserString("wise.stage") == "S2_joinery":
            b = o.Geometry.GetBoundingBox(True)
            named[o.Attributes.Name or ""] = (b.Min.X, b.Min.Y, b.Min.Z, b.Max.X, b.Max.Y, b.Max.Z)
    out = []
    step = named.get("bookshelf_step_face")
    for bay in range(3):                               # M05, open to +x
        shelves = sorted([v for n, v in named.items() if n.startswith("bookshelf_shelf_%d_" % bay)], key=lambda v: v[2])
        top = named.get("bookshelf_top_%d" % bay)
        for j, sh in enumerate(shelves):
            above = shelves[j + 1][2] if j + 1 < len(shelves) else (top[2] if top else sh[5] + 0.35)
            closed = step is not None and bay == 2 and abs(step[2] - sh[5]) < 0.005
            if not closed:
                out.append({"unit": "M05", "key": (bay, j), "y0": sh[1], "y1": sh[4], "front": sh[3], "back": sh[0],
                            "z": sh[5], "h": above - sh[5], "rot": 90, "dir": -1})
    rs = sorted([v for n, v in named.items() if n.startswith("shelving_R_shelf_")], key=lambda v: v[2])
    stone, rtop = named.get("cabinet_R_stone_top"), named.get("shelving_R_top")
    if rs and stone:                                   # M07, open to -x; the stone top sits below the uprights
        out.append({"unit": "M07", "key": "stone", "y0": rs[0][1], "y1": rs[0][4], "front": stone[0], "back": rs[0][3],
                    "z": stone[5], "h": rs[0][2] - stone[5], "rot": -90, "dir": 1})
    for j, sh in enumerate(rs):
        above = rs[j + 1][2] if j + 1 < len(rs) else (rtop[2] if rtop else sh[5] + 0.38)
        out.append({"unit": "M07", "key": j, "y0": sh[1], "y1": sh[4], "front": sh[0], "back": sh[3],
                    "z": sh[5], "h": above - sh[5], "rot": -90, "dir": 1})
    return out


def pick_kind(code):
    for c in SUBST.get(code, [code]):
        idx = get_block(KIND[c])[0]
        if idx is not None:
            return c
    return None


def dress(bd, plan):
    """Lay one board: books and objects along y, 0.03 clear of the uprights, 0.03 back from the front edge."""
    books, objs, order = plan
    codes = ([books] if books else []) + list(objs)
    if order == "R" and books:
        codes = list(objs) + [books]
    parts = []
    for code in codes:
        c = pick_kind(code)
        if c is None:
            continue
        idx, size, local, fname, err = get_block(KIND[c])
        # turned +-90: the model's x runs along the shelf (y), its y is the depth, its front (-y) faces the room
        parts.append({"c": c, "folder": KIND[c], "w": size[0], "d": size[1], "h": size[2], "len": 1.0})
    if not parts:
        return []
    ya, yb = bd["y0"] + CLEAR, bd["y1"] - CLEAR
    avail = yb - ya
    depth = abs(bd["front"] - bd["back"]) - SETBACK - 0.01
    hmax = bd["h"] - 0.03                              # under the LED strip
    for p in parts:                                    # fit depth and height first, uniform scale
        p["s"] = min(1.0, depth / p["d"], hmax / p["h"])
    gaps = GAP * (len(parts) - 1)
    need = lambda: sum(p["w"] * p["len"] * p["s"] for p in parts) + gaps
    for p in parts:                                    # fewer books before smaller objects
        if p["c"] == "R" and need() > avail:
            p["len"] = max(0.55, 1.0 - (need() - avail) / (p["w"] * p["s"]))
    if need() > avail:                                 # still too wide: everything a little smaller
        k_w = (avail - gaps) / max(need() - gaps, 1e-9)
        for p in parts:
            p["s"] *= k_w
    spare = max(0.0, avail - need())
    if len(parts) == 1:                                # a single object: off-centre by the plan, never centred dead
        y = ya + spare * {"L": 0.15, "R": 0.85, "-": 0.5}.get(order, 0.5)
        step = 0.0
    else:                                              # spread the spare room between the objects
        y, step = ya + spare * 0.1, spare * 0.8 / (len(parts) - 1)
    front_x = bd["front"] + bd["dir"] * SETBACK        # M05 front is +x (dir -1 steps back), M07 front is -x
    out = []
    for p in parts:
        w, d = p["w"] * p["len"] * p["s"], p["d"] * p["s"]
        xc = front_x + bd["dir"] * d / 2.0
        yc = y + w / 2.0
        # rotation +90 (M05) or -90 (M07) maps model x to world y, so the length factor goes on model x
        name = "%s_%s_%s" % (bd["unit"], bd["key"] if not isinstance(bd["key"], tuple) else "b%d_l%d" % bd["key"], p["c"])
        insert(p["folder"], name, place_xf(xc, yc, bd["z"], bd["rot"], p["len"] * p["s"], p["s"], p["s"]), layer_sub=p["folder"])
        out.append({"folder": p["folder"], "y": [round(y, 3), round(y + w, 3)], "x_c": round(xc, 3), "scale": round(p["s"], 2)})
        y += w + GAP + step
    return out


shelf_log, shelf_count, folder_count = [], {}, {}
for bd in boards():
    plan = M05_PLAN.get(bd["key"]) if bd["unit"] == "M05" else M07_PLAN.get(bd["key"])
    if plan is None:
        continue
    got = dress(bd, plan)
    shelf_log.append({"board": "%s %s" % (bd["unit"], bd["key"]), "z": round(bd["z"], 3), "items": got})
    shelf_count[bd["unit"]] = shelf_count.get(bd["unit"], 0) + len(got)
    for g in got:
        folder_count[g["folder"]] = folder_count.get(g["folder"], 0) + 1
report.append({"item": "shelf_dressing", "status": "placed", "per_unit": shelf_count, "per_folder": folder_count, "boards": shelf_log})

doc.Views.Redraw()
out = os.path.join(os.environ["WISE_PROJECT"], ".wise", "assets_report.json")
with open(out, "w") as fh:
    json.dump(report, fh, indent=1)
print(json.dumps({"stage": STAGE, "placed": sum(1 for e in report if e.get("status") == "placed"), "stale_materials_removed": stale, "report": out}))
