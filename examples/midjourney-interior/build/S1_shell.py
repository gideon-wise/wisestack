# -*- coding: utf-8 -*-
"""S1_shell: floor, walls with the glazing opening, ceiling. Camera sits at y=0, back wall face at y=9.0."""
from __future__ import print_function
import os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402

P = k.params()
W, D, H = P["room_w"], P["room_d"], P["ceiling_h"]
Y0, Y1 = 9.0 - D, 9.0          # inner faces: front wall (behind camera) and back wall
T, SLAB = 0.15, 0.15           # assumed wall and slab thickness
gx0, gx1, gh = P["glazing_x0"], P["glazing_x1"], P["glazing_h"]

s = k.Stage("S1_shell")
src = "E1 + spec"
s.add(k.box(0, Y0, -SLAB, W, Y1, 0), "floor", "floor", "inferred", src, "floor", (150, 112, 78))
s.add(k.box(-T, Y0 - T, H, W + T, Y1 + T, H + SLAB), "ceiling", "ceiling", "assumed", src, "ceiling", (236, 230, 220))
s.add(k.box(-T, Y0 - T, 0, 0, Y1 + T, H), "wall_left", "wall", "inferred", src, "walls", (214, 204, 190))
s.add(k.box(W, Y0 - T, 0, W + T, Y1 + T, H), "wall_right", "wall", "inferred", src, "walls", (214, 204, 190))
s.add(k.box(0, Y0 - T, 0, W, Y0, H), "wall_front", "wall", "assumed", "not visible in E1", "front", (214, 204, 190))
s.add(k.box(0, Y1, 0, gx0, Y1 + T, H), "wall_back_pier_L", "wall", "inferred", src, "walls", (214, 204, 190))
s.add(k.box(gx1, Y1, 0, W, Y1 + T, H), "wall_back_pier_R", "wall", "inferred", src, "walls", (214, 204, 190))
s.add(k.box(gx0, Y1, gh, gx1, Y1 + T, H), "wall_back_head", "wall", "inferred", src, "walls", (214, 204, 190))
s.done(room=[W, D, H], opening=[gx0, gx1, gh], assumed={"wall": T, "slab": SLAB})
