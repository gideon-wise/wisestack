# -*- coding: utf-8 -*-
"""S2_joinery: glazing frames, column, panelling, bookcase, shelving, art, curtains, pendant.
Positions are read from E1 relative to the camera axis (x = cam_x + offset), so they stay matched to the image."""
from __future__ import print_function
import os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402

P = k.params()
W, H, C = P["room_w"], P["ceiling_h"], P["cam_x"]
gx0, gx1, gh = P["glazing_x0"], P["glazing_x1"], P["glazing_h"]
YB = 9.0
s = k.Stage("S2_joinery")
BR, WAL, ART, LIN = (60, 52, 44), (112, 78, 52), (40, 40, 40), (226, 220, 206)

# Sliding door frames. Mullions read from E1 at 2.40, 1.25, 0.17 m left and 1.82 m right of the camera axis
f = 0.06
s.add(k.box(gx0, YB - 0.08, 0, gx1, YB, f), "frame_sill", "frame", "inferred", "E1", "glazing", BR)
s.add(k.box(gx0, YB - 0.08, gh - f, gx1, YB, gh), "frame_head", "frame", "inferred", "E1", "glazing", BR)
for i, off in enumerate([-2.84, -2.40, -1.25, -0.165, 1.82, 2.48 - f]):
    x = C + off
    s.add(k.box(x, YB - 0.08, 0, x + f, YB, gh), "mullion_%d" % i, "frame", "inferred", "E1", "glazing", BR)
# Curtains either side of the glazing
s.add(k.box(C - 3.55, YB - 0.25, 0.02, C - 2.9, YB - 0.1, gh), "curtain_L", "curtain", "inferred", "E1", "soft", LIN)
s.add(k.box(C + 2.55, YB - 0.25, 0.02, C + 3.1, YB - 0.1, gh), "curtain_R", "curtain", "inferred", "E1", "soft", LIN)
# Round column right of the glazing
s.add(k.cyl(C + 3.6, YB - 0.5, 0, 0.5, H), "column", "column", "inferred", "E1", "structure", (226, 220, 210))
# Timber panelling: both side walls, and the back wall right of the column
s.add(k.box(0, -2.0, 0, 0.03, YB - 0.4, H), "panel_left", "panelling", "inferred", "E1", "panelling", WAL)
s.add(k.box(W - 0.03, -2.0, 0, W, YB - 2.1, H), "panel_right", "panelling", "inferred", "E1", "panelling", WAL)
s.add(k.box(C + 4.1, YB - 0.03, 0, W - 0.4, YB, H), "panel_back_R", "panelling", "inferred", "E1", "panelling", WAL)
# Bookcase on the back wall left of the glazing (frontal in E1), shelving at the back of the right wall
s.add(k.box(C - 4.4, YB - 0.35, 0, C - 3.4, YB - 0.03, 2.6), "bookcase_back_L", "shelving", "inferred", "E1 left, frontal", "shelving", WAL)
s.add(k.box(W - 0.4, YB - 2.1, 0, W - 0.03, YB - 0.03, 2.7), "shelving_R", "shelving", "inferred", "E1 right edge", "shelving", WAL)
# Art: large piece on the left wall, one on the back wall right of the column
s.add(k.box(0.03, 6.6, 0.85, 0.08, 8.4, 2.75), "art_left", "artwork", "inferred", "E1 left", "art", ART)
s.add(k.box(C + 4.6, YB - 0.08, 0.9, C + 5.7, YB - 0.03, 2.5), "art_back_R", "artwork", "inferred", "E1 right", "art", ART)
# Linear pendant over the dining table, hung from the ceiling
s.add(k.box(C + 2.95, 4.9, 1.95, C + 3.05, 6.9, 2.0), "pendant", "light", "inferred", "E1", "lighting", (230, 225, 200))
s.done(note="frames, curtains, column, panelling, bookcase, shelving, art, pendant")
