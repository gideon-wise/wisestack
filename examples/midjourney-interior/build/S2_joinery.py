# -*- coding: utf-8 -*-
"""S2_joinery: curtain wall framing, curtain pocket and curtains, column, panelling, bookshelf, shelving, LEDs, art, pendant.
Positions read from E1 are relative to the camera axis (x = cam_x + offset) unless noted as absolute room x.
Rev 3 (architect's reading of E1): the exterior wall is curtain wall across the full width with a
floor-to-ceiling curtain at each end. Nothing stands against the glass except curtains and frames.
Rev 7 (DETAIL_SCHEDULE.md): M01-M04 panelling and shadow gaps, M05 bookshelf with M06 LEDs, M07 shelving over
a base cabinet, M10 curtain pocket and M11 ripplefold curtains. Schedule heights of 2.86 are taken as 2.90."""
from __future__ import print_function
import math
import os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402

P = k.params()
W, H, C = P["room_w"], P["ceiling_h"], P["cam_x"]
G = k.G
gx0, gx1, gh = P["glazing_x0"], P["glazing_x1"], P["glazing_h"]  # gx0/gx1: inner curtain edges (2.00, 7.25) = clear glass in E1
YB = 9.0
s = k.Stage("S2_joinery")
BR, WAL, ART, LIN = (60, 52, 44), (112, 78, 52), (40, 40, 40), (226, 220, 206)

# Curtain wall framing, full width x 0..W. Frames 0.08 deep at y 8.92-9.0, verticals 0.05 on face.
# The glass runs almost to the ceiling: head frame 0.05 high under glazing_h (2.81-2.86), solid strip above in S1.
# Nothing opaque sits below the head underside between the curtains except the verticals and the flush floor track.
f, FD = 0.05, 0.08
HEAD_U = gh - 0.05             # head frame underside (2.81); top at glazing_h (2.86)
s.add(k.box(0, YB - FD, 0, W, YB, 0.02), "floor_track", "frame", "inferred", "flush floor track, curtain wall full width", "glazing", BR)
s.add(k.box(0, YB - FD, HEAD_U, W, YB, gh), "frame_head", "frame", "inferred", "E1 glass head just under the ceiling", "glazing", BR)
# M12 flush bronze threshold strip in front of the floor track (the track covers y 8.92-9.00), 2 mm proud of the boards
s.add(k.box(0.018, 8.90, 0, W, YB - FD, 0.002), "threshold_strip", "frame", "assumed", "M12 threshold, y 8.90-9.00 with the track; from the panel face", "glazing", BR)
# M13 exterior canopy: soffit slab and fascia, the pale band across the top of every glass panel in E1.
# Outside the room; run_S4_camera.py hides this sublayer so the camera-match capture still looks through the glass.
EXT = (225, 224, 220)
s.add(k.box(-1.0, 9.15, 2.95, W + 1.0, 11.60, 3.05), "canopy_soffit", "exterior", "inferred", "M13 soffit, E1 pale band", "exterior", EXT)
s.add(k.box(-1.0, 11.50, 2.55, W + 1.0, 11.60, 2.95), "canopy_fascia", "exterior", "inferred", "M13 fascia, 0.40 m downstand", "exterior", EXT)
# Verticals visible in E1, by centre line at absolute room x, with face widths. The jambs at the curtain edges
# (x 2.00-2.05 and 7.20-7.25) sit tight to the curtains, so no glass shows beside them.
SEEN = [("jamb_glass_L", 2.025, f), ("mullion_0", 2.455, f), ("mullion_1", 3.565, 0.08), ("mullion_2", 4.635, f),
        ("mullion_3", 6.58, f), ("mullion_4", 6.865, f), ("jamb_glass_R", 7.225, f)]
for name, xc, wd in SEEN:
    s.add(k.box(xc - wd / 2.0, YB - FD, 0, xc + wd / 2.0, YB, gh), name, "frame", "inferred", "E1, centre line at absolute room x", "glazing", BR)


def fill(a, b, bay=1.15):
    """Left edges of mullions between two framing members (left edges a < b), at an even rhythm of about bay."""
    n = max(1, int((b - a) / bay + 0.5))
    step = (b - a) / float(n)
    return [a + i * step for i in range(1, n)]


# Behind the curtains, not visible in E1: jambs at the side walls and a regular rhythm of about 1.0-1.25 m, all 0.05 wide.
s.add(k.box(0, YB - FD, 0, f, YB, gh), "jamb_L", "frame", "inferred", "architect: curtain wall to the left wall", "glazing", BR)
s.add(k.box(W - f, YB - FD, 0, W, YB, gh), "jamb_R", "frame", "inferred", "architect: curtain wall to the right wall", "glazing", BR)
for i, x in enumerate(fill(0.0, SEEN[0][1] - f / 2.0)):
    s.add(k.box(x, YB - FD, 0, x + f, YB, gh), "mullion_L%d" % i, "frame", "inferred", "rhythm continued behind left curtain", "glazing", BR)
for i, x in enumerate(fill(SEEN[-1][1] - f / 2.0, W - f)):
    s.add(k.box(x, YB - FD, 0, x + f, YB, gh), "mullion_R%d" % i, "frame", "inferred", "rhythm continued behind right curtain", "glazing", BR)


# M10 curtain pocket: the slot in the S1 ceiling (y 8.80-8.95, 0.12 deep) gets a dark lining, and a dark
# track inside it carries the curtains. M11 sheer curtains hang from the track, rise into the pocket and stop
# 10 mm above the floor. Ripplefold: an 80 mm carrier spacing (one wave every 0.16 m), 70 mm deep, so the
# wave stays between the M07 shelving (y 8.83) and the glazing frames (y 8.92) with about 6 mm to spare.
PK0, PK1, PKD = 8.80, 8.95, 0.12
DARK, STONE, LED = (20, 17, 15), (176, 166, 150), (255, 220, 170)
s.add(k.box(0, PK0, H + PKD - 0.01, W, PK1, H + PKD), "pocket_lining_top", "ceiling_detail", "assumed", "M10", "pocket", DARK)
s.add(k.box(0, PK0, H, W, PK0 + 0.01, H + PKD - 0.01), "pocket_lining_room", "ceiling_detail", "assumed", "M10", "pocket", DARK)
s.add(k.box(0, PK1 - 0.01, H, W, PK1, H + PKD - 0.01), "pocket_lining_glass", "ceiling_detail", "assumed", "M10", "pocket", DARK)
CY, AMP, WAVE, CT = 8.875, 0.035, 0.16, 0.008     # wave centre line, half depth, wave length, fabric thickness
CZ0, CZ1 = 0.01, H + PKD - 0.02                   # 10 mm floor kiss; top hidden in the pocket on the track


def ripplefold(x0, x1):
    """One closed solid: a sine wave in plan, thickened by CT, extruded from CZ0 to CZ1."""
    n = max(8, int(math.ceil((x1 - x0) / WAVE * 16)))
    outer, inner = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / float(n)
        ph = 2 * math.pi * (x - x0) / WAVE
        y = CY + AMP * math.sin(ph)
        dy = AMP * 2 * math.pi / WAVE * math.cos(ph)              # slope; offset along the normal
        l = math.sqrt(1 + dy * dy)
        nx, ny = -dy / l, 1.0 / l
        outer.append(G.Point3d(x + nx * CT / 2, y + ny * CT / 2, CZ0))
        inner.append(G.Point3d(x - nx * CT / 2, y - ny * CT / 2, CZ0))
    outer[0] = G.Point3d(x0, outer[0].Y, CZ0)                       # square ends at x0 and x1
    inner[0] = G.Point3d(x0, inner[0].Y, CZ0)
    outer[-1] = G.Point3d(x1, outer[-1].Y, CZ0)
    inner[-1] = G.Point3d(x1, inner[-1].Y, CZ0)
    pts = outer + list(reversed(inner)) + [outer[0]]
    crv = G.PolylineCurve(pts)
    srf = G.Surface.CreateExtrusion(crv, G.Vector3d(0, 0, CZ1 - CZ0))
    b = srf.ToBrep().CapPlanarHoles(k.TOL) if srf is not None else None
    if b is not None and b.IsValid and b.IsSolid:
        return [b]
    # fallback: overlapping vertical slabs on alternating planes, as before
    out, fold = [], WAVE / 2.0
    m = max(2, int(math.ceil((x1 - x0) / fold)))
    for i in range(m):
        a = x0 + (x1 - x0) * i / float(m)
        e = min(x1, a + (x1 - x0) / float(m) + 0.02)
        ya = CY - AMP if i % 2 == 0 else CY
        out.append(k.box(a, ya, CZ0, e, ya + AMP, CZ1))
    return out


CURTAINS = [("curtain_L", 0.02, gx0, "M11, left wall to the left jamb"), ("curtain_R", gx1, W - 0.02, "M11, right jamb to the right wall")]
nL = nR = 0
for name, x0, x1, src in CURTAINS:
    s.add(k.box(x0, CY - 0.01, CZ1, x1, CY + 0.01, H + PKD - 0.01), name + "_track", "ceiling_detail", "assumed", "M10 hidden track", "pocket", DARK)
    pieces = ripplefold(x0, x1)
    for i, b in enumerate(pieces):
        s.add(b, name if len(pieces) == 1 else "%s_%02d" % (name, i), "curtain", "inferred", src, "soft", LIN)
    if name.endswith("L"):
        nL = len(pieces)
    else:
        nR = len(pieces)

# Round column, free-standing in front of the right curtain (column y 7.7-8.7, curtain from 8.78)
s.add(k.cyl(C + 3.3, 8.2, 0, 0.5, H), "column", "column", "inferred", "E1, moved off the curtain line", "structure", (226, 220, 210))
# M01/M02 walnut panelling with M03/M04 shadow gaps. Panels 18 mm off the wall on a dark 10 mm backer,
# 600 mm module with 8 mm vertical gaps, an 8 mm horizontal gap at z 0.90, full-height upper panels.
# M04: the bottom 60 mm is a dark recess 10 mm deep. M03: panels stop 15 mm below the ceiling over a dark
# strip, so the recess is 15 x 15 mm. Left wall y -2.5 to 8.92 (the glazing frames); right wall y -2.5 to
# 7.00, where the M07 joinery starts.
PD, BK, MOD, JG, HZ = 0.018, 0.010, 0.6, 0.008, 0.90


def panelling(side, y0, y1):
    def xs(d0, d1):
        return (d0, d1) if side == "L" else (W - d1, W - d0)
    a, b = xs(0, BK)
    s.add(k.box(a, y0, 0.06, b, y1, H - 0.015), "panel_backer_" + side, "panelling", "assumed", "M01/M02 joints", "joints", DARK)
    a, b = xs(0, PD - 0.010)
    s.add(k.box(a, y0, 0, b, y1, 0.06), "skirting_gap_" + side, "panelling", "assumed", "M04 shadow-gap skirting", "joints", DARK)
    a, b = xs(0, PD - 0.015)
    s.add(k.box(a, y0, H - 0.015, b, y1, H), "ceiling_gap_" + side, "panelling", "assumed", "M03 ceiling shadow gap", "joints", DARK)
    n = max(1, int((y1 - y0) / MOD + 0.5))
    m = (y1 - y0) / float(n)
    a, b = xs(BK, PD)
    for j in range(n):
        ya = y0 + j * m + (JG / 2.0 if j > 0 else 0.0)
        yb = y0 + (j + 1) * m - (JG / 2.0 if j < n - 1 else 0.0)
        s.add(k.box(a, ya, 0.06, b, yb, HZ - JG / 2.0), "panel_%s%02d_lo" % (side, j), "panelling", "inferred", "M01/M02", "panelling", WAL)
        s.add(k.box(a, ya, HZ + JG / 2.0, b, yb, H - 0.015), "panel_%s%02d_up" % (side, j), "panelling", "inferred", "M01/M02", "panelling", WAL)
    return n


npL = panelling("L", -2.5, YB - FD)
npR = panelling("R", -2.5, 7.00)

# M05 left open bookshelf, open to +x, floor to ceiling. Moved from y 7.00 to start at y 7.30 so it clears the
# sofa (footprint to y 7.25); 3 equal bays to y 8.70. 25 mm uprights, 20 mm walnut back, six 30 mm shelves
# at 0.38 m pitch (undersides z 0.42-2.32). Above the top shelf the bay nearest the glass steps back 0.10 m.
BX0, BB, BX1, BY0, BY1, U = 0.02, 0.04, 0.37, 7.30, 8.70, 0.025
SHELVES = [0.42 + 0.38 * i for i in range(6)]
s.add(k.box(BX0, BY0, 0, BB, BY1, H), "bookshelf_back", "shelving", "inferred", "M05", "shelving", WAL)
cl = [BY0 + (BY1 - BY0) * i / 3.0 for i in range(4)]
ups = [(BY0, BY0 + U)] + [(c - U / 2.0, c + U / 2.0) for c in cl[1:3]] + [(BY1 - U, BY1)]
TOP_SH = SHELVES[-1] + 0.03
for i, (ya, yb) in enumerate(ups):
    if i == 3:   # outer upright at the glass end: full depth up to the top shelf, stepped back above it
        s.add(k.box(BB, ya, 0, BX1, yb, TOP_SH), "bookshelf_upright_%d" % i, "shelving", "inferred", "M05", "shelving", WAL)
        s.add(k.box(BB, ya, TOP_SH, BX1 - 0.10, yb, H), "bookshelf_upright_%d_top" % i, "shelving", "inferred", "M05 step back", "shelving", WAL)
    else:
        s.add(k.box(BB, ya, 0, BX1, yb, H), "bookshelf_upright_%d" % i, "shelving", "inferred", "M05", "shelving", WAL)
nled = 0
for bay in range(3):
    ya, yb = ups[bay][1], ups[bay + 1][0]
    front = BX1 - 0.10 if bay == 2 else BX1
    s.add(k.box(BB, ya, H - 0.03, front, yb, H), "bookshelf_top_%d" % bay, "shelving", "inferred", "M05", "shelving", WAL)
    if bay == 2:   # the step back reads as a crisp vertical: a 20 mm walnut face closing the top cubby, 0.10 m back
        s.add(k.box(front - 0.02, ya, TOP_SH, front, yb, H - 0.03), "bookshelf_step_face", "shelving", "inferred",
              "M05 step back, closed vertical face", "shelving", WAL)
    for j, z in enumerate(SHELVES):
        s.add(k.box(BB, ya, z, BX1, yb, z + 0.03), "bookshelf_shelf_%d_%d" % (bay, j), "shelving", "inferred", "M05", "shelving", WAL)
        bright = abs(z - 1.56) < 0.01 or abs(z - 1.94) < 0.01      # M06: brightest under these two
        s.add(k.box(BX1 - 0.03, ya + 0.01, z - 0.01, BX1 - 0.02, yb - 0.01, z), "led_M05_%d_%d" % (bay, j), "light",
              "assumed", "M06 LED channel, 20 mm behind the shelf edge", "led_bright" if bright else "led", LED)
        nled += 1

# M07 right shelving over a base cabinet, open to -x: x 10.63-10.98, y 7.00-8.83. Cabinet 0.82 high with
# handleless 20 mm fronts (3 mm gaps), 30 mm honed stone top to 0.85; 25 mm uprights and 20 mm back above it,
# 40 mm open shelves (undersides z 1.25, 1.65, 2.05, 2.45) with M06 strips, top board at the ceiling.
RX0, RXF, RXB, RX1, RY0, RY1 = 10.63, 10.65, 10.96, 10.98, 7.00, 8.83
s.add(k.box(RXF, RY0, 0, RX1, RY1, 0.82), "cabinet_R_body", "shelving", "inferred", "M07 base cabinet", "shelving", WAL)
nf = 3
for j in range(nf):
    ya = RY0 + (RY1 - RY0) * j / float(nf) + (0.0015 if j > 0 else 0.0)
    yb = RY0 + (RY1 - RY0) * (j + 1) / float(nf) - (0.0015 if j < nf - 1 else 0.0)
    s.add(k.box(RX0, ya, 0, RXF, yb, 0.817), "cabinet_R_front_%d" % j, "shelving", "inferred", "M07 handleless front", "shelving", WAL)
s.add(k.box(RX0, RY0, 0.82, RX1, RY1, 0.85), "cabinet_R_stone_top", "shelving", "assumed", "M07 honed stone top", "stone", STONE)
s.add(k.box(RXB, RY0 + U, 0.85, RX1, RY1 - U, H), "shelving_R_back", "shelving", "inferred", "M07", "shelving", WAL)
s.add(k.box(RX0, RY0, 0.85, RX1, RY0 + U, H), "shelving_R_upright_0", "shelving", "inferred", "M07", "shelving", WAL)
s.add(k.box(RX0, RY1 - U, 0.85, RX1, RY1, H), "shelving_R_upright_1", "shelving", "inferred", "M07", "shelving", WAL)
s.add(k.box(RX0, RY0 + U, H - 0.03, RXB, RY1 - U, H), "shelving_R_top", "shelving", "inferred", "M07", "shelving", WAL)
for j, z in enumerate((1.25, 1.65, 2.05, 2.45)):
    s.add(k.box(RX0, RY0 + U, z, RXB, RY1 - U, z + 0.04), "shelving_R_shelf_%d" % j, "shelving", "inferred", "M07", "shelving", WAL)
    s.add(k.box(RX0 + 0.02, RY0 + U + 0.01, z - 0.01, RX0 + 0.03, RY1 - U - 0.01, z), "led_M07_%d" % j, "light",
          "assumed", "M06 LED channel, 20 mm behind the shelf edge", "led", LED)
    nled += 1
# Art (D04, D05): framed canvases hung on the panel face. 25 mm dark frame around an ivory/charcoal canvas.
# If the generated texture exists (textures/art_<side>.png) S5 maps it onto the canvas; if not, the canvas
# gets two-tone charcoal panels here so it never renders blank.
FR, FRAME_RGB, IVORY, CHAR = 0.025, (40, 34, 30), (225, 218, 205), (50, 48, 46)
TEX_DIR = os.path.join(os.environ["WISE_PROJECT"], "textures")


def artwork(side, yc, zc, wid, hgt):
    """side L hangs on x = PD facing +x; side R hangs on x = W - PD facing -x. Returns 'texture' or 'panels'."""
    def xs(d0, d1):
        return (PD + d0, PD + d1) if side == "L" else (W - PD - d1, W - PD - d0)
    y0, y1, z0, z1 = yc - wid / 2.0, yc + wid / 2.0, zc - hgt / 2.0, zc + hgt / 2.0
    a, b = xs(0.0, 0.04)
    s.add(k.box(a, y0 + FR, z0 + FR, b, y1 - FR, z1 - FR), "art_%s_canvas" % side, "artwork", "inferred",
          "D04/D05 canvas", "art_canvas_" + side, IVORY)
    a, b = xs(0.0, 0.045)
    for nm, box in (("top", (y0, z1 - FR, y1, z1)), ("bottom", (y0, z0, y1, z0 + FR)),
                    ("left", (y0, z0 + FR, y0 + FR, z1 - FR)), ("right", (y1 - FR, z0 + FR, y1, z1 - FR))):
        s.add(k.box(a, box[0], box[1], b, box[2], box[3]), "art_%s_frame_%s" % (side, nm), "artwork", "assumed",
              "25 mm dark frame", "art_frame", FRAME_RGB)
    if os.path.exists(os.path.join(TEX_DIR, "art_%s.png" % ("left" if side == "L" else "right"))):
        return "texture"
    a, b = xs(0.04, 0.041)   # two-tone fallback: charcoal band and gestures 1 mm proud of the canvas
    cw, ch = wid - 2 * FR, hgt - 2 * FR
    cy0, cz0 = y0 + FR, z0 + FR
    for i, (u0, v0, u1, v1) in enumerate([(0.06, 0.38, 0.90, 0.50), (0.20, 0.50, 0.62, 0.66), (0.30, 0.20, 0.33, 0.38),
                                          (0.70, 0.24, 0.72, 0.38), (0.12, 0.70, 0.40, 0.73)]):
        s.add(k.box(a, cy0 + u0 * cw, cz0 + v0 * ch, b, cy0 + u1 * cw, cz0 + v1 * ch), "art_%s_charcoal_%d" % (side, i),
              "artwork", "assumed", "two-tone canvas", "art_charcoal", CHAR)
    return "panels"


art_mode = {"L": artwork("L", 5.5, 1.70, 1.6, 1.5), "R": artwork("R", 3.6, 1.75, 1.3, 1.6)}
# Linear pendant over the dining table (table y 4.3-6.9). E1 reads 5.20-7.00, which overhangs the table end,
# so the 1.80 m bar sits at y 4.70-6.50. Bar 0.06 wide x 0.05 high, underside z 1.60, centred at x 7.95.
PX, PY0, PY1, PZ = 7.95, 4.70, 6.50, 1.60
s.add(k.box(PX - 0.03, PY0, PZ, PX + 0.03, PY1, PZ + 0.05), "pendant", "light", "inferred", "E1, kept over the table", "lighting", (230, 225, 200))
# The four rods stay visible under the real pendant (S6 hides only the bar) as its suspension, in dark bronze,
# each with a 60 mm round canopy flush under the ceiling (8 mm, z 2.892-2.900). Not emissive.
BRZ = (52, 46, 40)
for i in range(4):
    y = PY0 + 0.1 + i * (PY1 - PY0 - 0.2) / 3.0      # four rods, evenly spaced, 0.1 in from the bar ends
    s.add(k.box(PX - 0.005, y - 0.005, PZ + 0.05, PX + 0.005, y + 0.005, H), "pendant_rod_%d" % i, "light", "inferred", "E1 drop rods", "suspension", BRZ)
    s.add(k.cyl(PX, y, H - 0.008, 0.03, 0.008), "pendant_canopy_%d" % i, "light", "assumed", "60 mm round flush canopy", "suspension", BRZ)
s.done(note="curtain wall frames, pocket, ripplefold curtains, column, panelling, bookshelf, shelving, LEDs, art, pendant",
       curtain_pieces={"L": nL, "R": nR}, panels={"L": npL, "R": npR}, led_strips=nled, art=art_mode)
