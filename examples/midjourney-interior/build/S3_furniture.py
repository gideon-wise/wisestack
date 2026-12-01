# -*- coding: utf-8 -*-
"""S3_furniture: proxies at standard sizes. Positions read from E1 relative to the camera axis,
nudged where needed to keep a route_min clear route (rev 2). Sizes 'assumed', positions 'inferred'."""
from __future__ import print_function
import os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402

P = k.params()
C = P["cam_x"]
s = k.Stage("S3_furniture")
FAB, WOOD, RUG = (205, 196, 182), (92, 64, 44), (176, 160, 136)

def X(off):
    return C + off

# Rug under the living group
s.add(k.box(X(-3.4), 4.45, 0, X(1.25), 8.4, 0.01), "rug", "rug", "inferred", "E1", "rug", RUG)
# L sofa: chaise towards the camera, return across the room facing it
sh = P["sofa_seat_h"]
sofa = k.union([
    k.box(X(-2.9), 5.15, 0, X(-1.95), 7.0, sh),      # chaise
    k.box(X(-4.4), 7.0, 0, X(-1.95), 7.95, sh),      # return seat
    k.box(X(-4.4), 7.75, 0, X(-1.95), 7.95, 0.8),    # back
    k.box(X(-4.4), 7.0, 0, X(-4.2), 7.95, 0.6),      # arm
])
s.add(sofa, "sofa_L", "sofa", "assumed", "standard sizes, position from E1", "seating", FAB)
s.add(k.box(X(-4.4), 4.4, 0, X(-2.2), 4.85, 0.55), "console", "sideboard", "assumed", "E1 front left", "tables", WOOD)
s.add(k.cyl(X(-1.1), 6.9, 0, 0.55, 0.38), "coffee_table", "coffee_table", "assumed", "1.1 m round, E1", "tables", WOOD)
# Lounge chairs by the glazing, barrel chairs and a drum side table
for i, x0 in enumerate([-2.1, -0.86]):
    a = k.union([k.box(X(x0), 8.05, 0, X(x0 + 0.75), 8.8, 0.42), k.box(X(x0), 8.6, 0, X(x0 + 0.75), 8.8, 0.75)])
    s.add(a, "lounge_chair_%d" % i, "armchair", "assumed", "E1 back", "seating", FAB)
for i, (x, y) in enumerate([(0.55, 6.3), (0.6, 7.3)]):
    s.add(k.cyl(X(x), y, 0, 0.38, 0.72), "barrel_chair_%d" % i, "armchair", "assumed", "E1 centre", "seating", FAB)
s.add(k.cyl(X(0.6), 5.55, 0, 0.22, 0.5), "drum_side_table", "coffee_table", "assumed", "E1 centre", "tables", WOOD)
# Dining: table along the room, 4 chairs each side. Moved 0.5 m right of E1 to keep a route_min route.
tl, th = P["table_l"], P["table_h"]
tx0, tx1, ty0 = X(2.5), X(3.5), 4.6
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
s.add(k.box(P["room_w"] - 0.48, 2.0, 0, P["room_w"] - 0.03, 5.0, 0.8), "sideboard_R", "sideboard", "assumed", "E1 right", "tables", WOOD)
s.done(chairs=n)
