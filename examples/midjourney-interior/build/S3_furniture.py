# -*- coding: utf-8 -*-
"""S3_furniture: proxies at standard sizes. Positions read from E1 relative to the camera axis,
nudged where needed to keep a route_min clear route (rev 2). Sizes 'assumed', positions 'inferred'.
Rev 3: L sectional, side tables, globe lamp, barrel-chair proxies and an indoor palm at absolute room x/y."""
from __future__ import print_function
import math
import os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402

P = k.params()
C = P["cam_x"]
G = k.G
s = k.Stage("S3_furniture")
FAB, WOOD, RUG = (205, 196, 182), (92, 64, 44), (176, 160, 136)
LAMP, LEAF, POT = (250, 236, 210), (74, 92, 58), (120, 104, 88)


def X(off):
    return C + off


def solid(out, name):
    """One closed solid from a Rhino boolean result. Fails loudly rather than keeping a partial piece."""
    if out and len(out) == 1 and out[0].IsSolid:
        return out[0]
    raise RuntimeError("Could not make one closed solid for " + name)


# Rug under the living group
s.add(k.box(X(-3.4), 4.45, 0, X(1.25), 8.4, 0.01), "rug", "rug", "inferred", "E1", "rug", RUG)

# Right-hand chaise sectional (D01), facing the camera (-y): footprint x 0.05-3.05, y 5.35-7.25, bottom centre
# (1.55, 6.30). Back section y 6.25-7.25 with the back rising to 0.80 along its rear face, arm on the left,
# chaise on the right running forward to y 5.35.
sh = P["sofa_seat_h"]
SX0, SX1, SY0, SY1 = 0.10, 3.40, 5.35, 7.25   # rev 9: sized to the Reade sectional (3.28 m) so it clears the panelling
sofa = solid(G.Brep.CreateBooleanUnion([
    k.box(SX0, SY1 - 1.0, 0, SX1, SY1, sh),            # back-section seat
    k.box(SX0, SY1 - 0.20, 0, SX1, SY1, 0.80),         # back, rear face
    k.box(SX0, SY1 - 1.0, 0, SX0 + 0.25, SY1, 0.60),   # left arm
    k.box(SX1 - 1.0, SY0, 0, SX1, SY1, sh),            # chaise
], k.TOL), "sofa_L")
s.add(sofa, "sofa_L", "sofa", "assumed", "standard L sectional, position from E1", "seating", FAB)
s.add(k.box(X(-4.4), 4.4, 0, X(-2.2), 4.85, 0.55), "console", "sideboard", "assumed", "E1 front left", "tables", WOOD)
s.add(k.cyl(4.05, 6.9, 0, 0.55, 0.38), "coffee_table", "coffee_table", "assumed", "1.1 m round, E1", "tables", WOOD)
# Lounge chairs by the glazing, with a drum side table between them
for i, x0 in enumerate([-2.1, -0.86]):
    a = k.union([k.box(X(x0), 8.05, 0, X(x0 + 0.75), 8.8, 0.42), k.box(X(x0), 8.6, 0, X(x0 + 0.75), 8.8, 0.75)])
    s.add(a, "lounge_chair_%d" % i, "armchair", "assumed", "E1 back", "seating", FAB)
s.add(k.cyl(3.84, 8.50, 0, 0.20, 0.50), "drum_side_table", "coffee_table", "assumed", "0.40 dia x 0.50, E1 between lounge chairs", "tables", WOOD)
s.add(k.cyl(5.55, 5.60, 0, 0.20, 0.50), "drum_side_table_2", "coffee_table", "assumed", "0.40 dia x 0.50, schedule D16 drum table", "tables", WOOD)
# Side table by the sofa corner, 0.70 high (rev 8) so the globe clears the sofa back, with a globe lamp on it:
# a short base 0.70-0.76 and a 0.40 globe centred at z 0.95. S6 replaces both with the lamp model as one group.
s.add(k.box(2.10 - 0.225, 8.40 - 0.225, 0, 2.10 + 0.225, 8.40 + 0.225, 0.70), "side_table", "coffee_table", "assumed", "0.45 x 0.45 x 0.70, E1 left", "tables", WOOD)
s.add(k.cyl(2.10, 8.40, 0.70, 0.06, 0.06), "globe_lamp_base", "lamp", "assumed", "lamp base", "lighting", LAMP)
globe = G.Brep.CreateFromSphere(G.Sphere(G.Point3d(2.10, 8.40, 0.95), 0.20))
s.add(globe, "globe_lamp", "lamp", "assumed", "0.40 globe, E1 left", "lighting", LAMP)
# Barrel-chair proxies, 0.80 x 0.80: seat block to 0.42, back to 0.75 wrapping +x and both y ends, open to -x.
# One block minus the seat well; the well runs out through the open side and the top, so no faces coincide.
for i, (cx, cy) in enumerate([(5.30, 7.44), (5.30, 6.45)]):   # rev 7: 0.15-0.2 m towards the sofa (D03)
    x0, y0, x1, y1, bt = cx - 0.4, cy - 0.4, cx + 0.4, cy + 0.4, 0.15
    shell = k.box(x0, y0, 0, x1, y1, 0.75)
    well = k.box(x0 - 0.05, y0 + bt, 0.42, x1 - bt, y1 - bt, 0.80)
    chair = solid(G.Brep.CreateBooleanDifference(shell, well, k.TOL), "barrel_chair_%d" % i)
    s.add(chair, "barrel_chair_%d" % i, "armchair", "assumed", "0.80 x 0.80 barrel chair, E1 centre", "seating", FAB)

# Dining: table along the room, 4 chairs each side. Moved 0.5 m right of E1 to keep a route_min route.
# Rev 3: 0.3 m towards the camera (ty0 4.6 -> 4.3) for the column at y 8.2, and chairs at a 0.58 m pitch
# from ty0 + 0.10 so the back pair keeps route_min to the palm pot.
tl, th = P["table_l"], P["table_h"]
tx0, tx1, ty0 = X(2.5), X(3.5), 4.3
table = k.union([k.box(tx0, ty0, th - 0.05, tx1, ty0 + tl, th), k.box(tx0 + 0.3, ty0 + 0.3, 0, tx1 - 0.3, ty0 + tl - 0.3, th - 0.05)])
s.add(table, "dining_table", "table", "assumed", "2.6 x 1.0 x 0.75", "tables", WOOD)
n = 0
for side, x0 in (("L", tx0 - 0.64), ("R", tx1 + 0.14)):   # rev 7: rows 0.06 m further out for the real chairs
    for j in range(int(P["chairs"]) // 2):
        y = ty0 + 0.10 + j * 0.58
        bx = (x0, x0 + 0.08) if side == "L" else (x0 + 0.42, x0 + 0.5)
        chair = k.union([k.box(x0, y, 0, x0 + 0.5, y + 0.5, 0.46), k.box(bx[0], y, 0, bx[1], y + 0.5, 0.9)])
        s.add(chair, "chair_%s%d" % (side, j), "chair", "assumed", "seat 0.46, back 0.9", "seating", FAB)
        n += 1
s.add(k.box(P["room_w"] - 0.48, 2.0, 0, P["room_w"] - 0.03, 5.0, 0.8), "sideboard_R", "sideboard", "assumed", "E1 right", "tables", WOOD)

# Indoor palm between the dining table and the column. E1 reads the pot at (7.60, 7.40); it moves to y 7.80
# (the +y limit) so the pot keeps route_min to the back dining chairs.
PX, PY = 7.60, 7.80
s.add(k.cyl(PX, PY, 0, 0.225, 0.50), "palm_pot", "plant", "assumed", "0.45 dia x 0.50 pot, E1", "planting", POT)
for i, (dx, dy) in enumerate([(-0.05, 0.02), (0.04, 0.04), (0.01, -0.05)]):
    s.add(k.box(PX + dx - 0.015, PY + dy - 0.015, 0.50, PX + dx + 0.015, PY + dy + 0.015, 1.30), "palm_stem_%d" % i, "plant", "assumed", "stem to z 1.3", "planting", LEAF)
s.add(k.cyl(PX, PY, 1.25, 0.10, 0.12), "palm_hub", "plant", "assumed", "crown hub on the stems", "planting", LEAF)
# Crown: 12 arching fronds from the stem tops (hub, z 1.30), together roughly a sphere about 1.5 m tall centred
# near z 1.6 and about 1.8 m across. Each frond is three tapered slabs (0.03 thick, each its own closed solid),
# widening from 0.10 at the hub to about 0.27 near mid-length and narrowing to 0.04 at the tip, with a slight
# twist on the tip segment. Segments overlap 0.03 at each joint so the arch reads without gaps.
#   upper: climbs steeply and arches over at the tip, peak z 2.30-2.40
#   mid:   rises gently and dips, tip about z 1.5
#   low:   rises a little then droops, tip z 0.80-0.90 (low_short: the same droop with a shorter reach)
# Low fronds (below z 1.0) are aimed at +y and -x, where they stay 0.9 m or more in plan from every dining
# chair. Nothing is aimed into the column (about 32 degrees from the pot, 0.26 m off the pot axis), and every
# frond stays at least 0.03 m from it in plan and inside y 8.6.
ARCH = {  # segments: (length m, pitch deg above horizontal)
    "upper": [(0.62, 75), (0.55, 45), (0.35, -15)],
    "mid":   [(0.45, 50), (0.40, 15), (0.35, -30)],
    "low":   [(0.35, 25), (0.40, -30), (0.45, -60)],
    "low_short": [(0.30, 25), (0.35, -35), (0.40, -70)],   # towards +y: shorter reach for y 8.6, same droop
}
WID = [0.10, 0.27, 0.22, 0.04]          # widths at the hub, the two joints and the tip
# (heading deg, kind, length scale, tip twist deg)
FRONDS = [(130, "upper", 1.00, 6), (190, "upper", 1.00, -8), (250, "upper", 1.00, 7), (318, "upper", 1.00, -6),
          (160, "mid", 1.00, -7), (220, "mid", 1.05, 8), (277, "mid", 1.00, -9), (326, "mid", 0.95, 6),
          (96, "low_short", 1.00, 8), (125, "low", 0.98, -6), (158, "low", 1.00, 7), (188, "low", 1.00, -8)]
TH = 0.03


def taper(x0, x1, w0, w1):
    """Closed tapered slab along local x, centred on y=0 and z=0: w0 wide at x0, w1 wide at x1, TH thick."""
    pts = [G.Point3d(x0, -w0 / 2.0, -TH / 2.0), G.Point3d(x1, -w1 / 2.0, -TH / 2.0),
           G.Point3d(x1, w1 / 2.0, -TH / 2.0), G.Point3d(x0, w0 / 2.0, -TH / 2.0),
           G.Point3d(x0, -w0 / 2.0, TH / 2.0), G.Point3d(x1, -w1 / 2.0, TH / 2.0),
           G.Point3d(x1, w1 / 2.0, TH / 2.0), G.Point3d(x0, w0 / 2.0, TH / 2.0)]
    b = G.Brep.CreateFromBox(pts)
    if b is None or not b.IsValid or not b.IsSolid:   # fall back to a plain slab of the mean width
        wm = (w0 + w1) / 4.0
        b = k.box(x0, -wm, -TH / 2.0, x1, wm, TH / 2.0)
    return b


def rot(deg, axis):
    return G.Transform.Rotation(math.radians(deg), axis, G.Point3d.Origin)


def frond(head, kind, scale, twist):
    """Closed solids for one frond, in world position. Built in the frond's vertical plane (local x outward, z up)."""
    out = []
    px = pz = 0.0
    segs = ARCH[kind]
    for j, (ln, pitch) in enumerate(segs):
        ln = ln * scale
        x0 = 0.0 if j == 0 else -0.03                                   # overlap the previous segment
        b = taper(x0, ln, WID[j], WID[j + 1])
        if j == len(segs) - 1:
            b.Transform(rot(twist, G.Vector3d.XAxis))                   # slight twist on the tip
        b.Transform(rot(-pitch, G.Vector3d.YAxis))                      # negative about Y tilts +x upwards
        b.Transform(G.Transform.Translation(px, 0, pz))
        r = math.radians(pitch)
        px, pz = px + ln * math.cos(r), pz + ln * math.sin(r)
        out.append(b)
    for b in out:
        b.Transform(rot(head, G.Vector3d.ZAxis))
        b.Transform(G.Transform.Translation(PX, PY, 1.30))
    return out


for i, (head, kind, scale, twist) in enumerate(FRONDS):
    for j, b in enumerate(frond(head, kind, scale, twist)):
        s.add(b, "palm_frond_%02d_%d" % (i, j), "plant", "assumed", "crown proxy (%s frond), E1" % kind, "planting", LEAF)
s.done(chairs=n, palm_pot=[PX, PY])
