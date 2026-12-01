# -*- coding: utf-8 -*-
"""S1_shell: floor, side and front walls, ceiling, and the exterior wall as a curtain wall.
Camera sits at y=0, exterior wall inner face at y=9.0. Rev 3 (architect's reading of E1): the exterior
wall is curtain wall across the full room width, so there are no solid piers. Only a solid strip
remains above the glazing head, from glazing_h (2.86) up to the ceiling.
Rev 7: M08 wide-plank floor over a dark subfloor, and the ceiling slot for the M10 curtain pocket."""
from __future__ import print_function
import math
import os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402

P = k.params()
W, D, H = P["room_w"], P["room_d"], P["ceiling_h"]
Y0, Y1 = 9.0 - D, 9.0          # inner faces: front wall (behind camera) and exterior wall
T, SLAB = 0.15, 0.15           # assumed wall and slab thickness
gh = P["glazing_h"]

s = k.Stage("S1_shell")
src = "E1 + spec"

# M08 wide-plank floor. A dark subfloor slab keeps role floor at the full room size (the envelope check),
# with its top 20 mm down; smoked-oak boards 0.22 x 2.4 m, 20 mm thick, finish at z 0. Long edges run along x,
# 2 mm gaps between boards, end joints staggered at random from a fixed seed (same layout every run, and the
# same in IronPython and CPython: a small LCG, not the random module, whose sequences differ between them).
BOARD_W, BOARD_L, BOARD_T, GAP, SEED = 0.22, 2.4, 0.02, 0.002, 20261201
s.add(k.box(0, Y0, -SLAB, W, Y1, -BOARD_T), "floor", "floor", "inferred", src, "floor", (20, 17, 15))


class Lcg(object):
    def __init__(self, seed):
        self.v = seed % 2147483647 or 1

    def next(self):                      # 0 <= r < 1
        self.v = (self.v * 48271) % 2147483647
        return self.v / 2147483647.0


rng = Lcg(SEED)
rows = int(math.ceil((Y1 - Y0) / BOARD_W - 1e-9))
prev = None
nb = 0
for r in range(rows):
    ya, yb = Y0 + r * BOARD_W, min(Y1, Y0 + (r + 1) * BOARD_W)
    ya2 = ya + (GAP / 2.0 if r > 0 else 0.0)
    yb2 = yb - (GAP / 2.0 if yb < Y1 - 1e-9 else 0.0)
    for _ in range(20):                  # end joints at least 0.3 m from the row before
        off = 0.3 + rng.next() * (BOARD_L - 0.3)  # first joint 0.3-2.4 m from the left wall: no slivers there
        if prev is None or min(abs(off - prev), BOARD_L - abs(off - prev)) >= 0.3:
            break
    prev = off
    xs = [0.0]
    x = off
    while x < W - 0.3:                           # no sliver under 0.3 m at the right wall either
        xs.append(x)
        x += BOARD_L
    if W - xs[-1] > BOARD_L:                     # a last run over 2.4 m becomes two shorter boards
        xs.append((xs[-1] + W) / 2.0)
    xs.append(W)
    for i in range(len(xs) - 1):
        xa = xs[i] + (GAP / 2.0 if i > 0 else 0.0)
        xb = xs[i + 1] - (GAP / 2.0 if i < len(xs) - 2 else 0.0)
        s.add(k.box(xa, ya2, -BOARD_T, xb, yb2, 0), "board_%02d_%d" % (r, i), "floor_board", "assumed",
              "M08 smoked oak 0.22 x 2.4", "floor_boards", (100, 72, 52))
        nb += 1

# Ceiling with the M10 curtain pocket: a slot 0.15 wide (y 8.80-8.95) and 0.12 deep across the room
# between the side walls. The ceiling underside stays at z 2.90 everywhere else.
PK0, PK1, PKD = 8.80, 8.95, 0.12
CEIL = (236, 230, 220)
s.add(k.box(-T, Y0 - T, H, W + T, PK0, H + SLAB), "ceiling", "ceiling", "assumed", src, "ceiling", CEIL)
s.add(k.box(-T, PK1, H, W + T, Y1 + T, H + SLAB), "ceiling_glass_strip", "ceiling", "assumed", src, "ceiling", CEIL)
s.add(k.box(-T, PK0, H + PKD, W + T, PK1, H + SLAB), "ceiling_over_pocket", "ceiling", "assumed", "M10 pocket slot", "ceiling", CEIL)
s.add(k.box(-T, PK0, H, 0, PK1, H + PKD), "ceiling_pocket_end_L", "ceiling", "assumed", "M10 pocket stops at the wall", "ceiling", CEIL)
s.add(k.box(W, PK0, H, W + T, PK1, H + PKD), "ceiling_pocket_end_R", "ceiling", "assumed", "M10 pocket stops at the wall", "ceiling", CEIL)
s.add(k.box(-T, Y0 - T, 0, 0, Y1 + T, H), "wall_left", "wall", "inferred", src, "walls", (214, 204, 190))
s.add(k.box(W, Y0 - T, 0, W + T, Y1 + T, H), "wall_right", "wall", "inferred", src, "walls", (214, 204, 190))
s.add(k.box(0, Y0 - T, 0, W, Y0, H), "wall_front", "wall", "assumed", "not visible in E1", "front", (214, 204, 190))
# Curtain wall: the whole exterior wall is open below the head. Solid strip above the head only.
s.add(k.box(0, Y1, gh, W, Y1 + T, H), "wall_back_head", "wall", "inferred", "E1, architect's reading: curtain wall full width", "walls", (214, 204, 190))
s.done(room=[W, D, H], curtain_wall=[0, W, gh], floor_boards=nb, pocket=[PK0, PK1, PKD], assumed={"wall": T, "slab": SLAB})
