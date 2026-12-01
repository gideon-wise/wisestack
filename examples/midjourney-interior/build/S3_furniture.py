# -*- coding: utf-8 -*-
"""S3_furniture: proxies at standard sizes. Basis 'assumed' for sizes, 'inferred' for positions read off E1."""
from __future__ import print_function
import os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402

P = k.params()
s = k.Stage("S3_furniture")
FAB, WOOD, RUG = (205, 196, 182), (92, 64, 44), (176, 160, 136)

# Rug
s.add(k.box(0.4, 4.5, 0, 4.8, 8.4, 0.01), "rug", "rug", "inferred", "E1", "rug", RUG)
# L-shaped sofa: long run across the room, chaise towards the camera
sh = P["sofa_seat_h"]
sofa = k.union([
    k.box(0.15, 5.4, 0, 2.3, 6.4, sh),        # long seat
    k.box(0.15, 6.15, 0, 2.3, 6.4, 0.8),      # back
    k.box(1.0, 4.4, 0, 2.1, 5.45, sh),        # chaise
    k.box(0.15, 5.4, 0, 0.35, 6.4, 0.6),      # arm
])
s.add(sofa, "sofa_L", "sofa", "assumed", "standard sizes, position from E1", "seating", FAB)
# Round coffee table
s.add(k.cyl(2.6, 7.0, 0, 0.6, 0.38), "coffee_table", "coffee_table", "assumed", "1.2 m round, E1", "tables", WOOD)
# Lounge armchairs by the glazing, and two barrel chairs
for i, (x, y) in enumerate([(1.45, 7.9), (2.75, 7.9)]):
    a = k.union([k.box(x, y, 0, x + 0.75, y + 0.75, 0.42), k.box(x, y + 0.6, 0, x + 0.75, y + 0.75, 0.75)])
    s.add(a, "armchair_%d" % i, "armchair", "assumed", "E1 back", "seating", FAB)
for i, (x, y) in enumerate([(3.75, 6.0), (3.9, 7.0)]):
    s.add(k.cyl(x, y, 0, 0.38, 0.72), "barrel_chair_%d" % i, "armchair", "assumed", "E1 centre", "seating", FAB)
# Dining table along the room, 8 chairs
tl, th = P["table_l"], P["table_h"]
tx0, tx1, ty0 = 5.45, 6.45, 5.2
table = k.union([k.box(tx0, ty0, th - 0.05, tx1, ty0 + tl, th), k.box(tx0 + 0.3, ty0 + 0.3, 0, tx1 - 0.3, ty0 + tl - 0.3, th - 0.05)])
s.add(table, "dining_table", "table", "assumed", "2.6 x 1.0 x 0.75", "tables", WOOD)
n = 0
for side, x0 in (("L", tx0 - 0.58), ("R", tx1 + 0.08)):
    for j in range(int(P["chairs"]) // 2):
        y = ty0 + 0.15 + j * 0.6
        bx = (x0, x0 + 0.08) if side == "L" else (x0 + 0.42, x0 + 0.5)
        chair = k.union([k.box(x0, y, 0, x0 + 0.5, y + 0.5, 0.46), k.box(bx[0], y, 0, bx[1], y + 0.5, 0.9)])
        s.add(chair, "chair_%s%d" % (side, j), "chair", "assumed", "seat 0.46, back 0.9", "seating", FAB)
        n += 1
# Low console behind the camera-side of the sofa, sideboard under the right shelving
s.add(k.box(0.15, 3.6, 0, 1.9, 4.05, 0.55), "console", "sideboard", "assumed", "E1 front left", "tables", WOOD)
s.done(chairs=n)
