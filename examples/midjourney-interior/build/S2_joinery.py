# -*- coding: utf-8 -*-
"""S2_joinery: glazing frames, round column, timber panelling, shelving, artworks, linear pendant."""
from __future__ import print_function
import os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402

P = k.params()
W, H = P["room_w"], P["ceiling_h"]
gx0, gx1, gh = P["glazing_x0"], P["glazing_x1"], P["glazing_h"]
YB = 9.0
s = k.Stage("S2_joinery")
BR, WAL, ART = (60, 52, 44), (112, 78, 52), (40, 40, 40)

# Sliding door frames: sill, head, 5 mullions (inferred positions from E1)
f = 0.06
s.add(k.box(gx0, YB - 0.08, 0, gx1, YB, f), "frame_sill", "frame", "inferred", "E1", "glazing", BR)
s.add(k.box(gx0, YB - 0.08, gh - f, gx1, YB, gh), "frame_head", "frame", "inferred", "E1", "glazing", BR)
for i, x in enumerate([gx0, 1.1, 2.25, 3.35, 5.3, gx1 - f]):
    s.add(k.box(x, YB - 0.08, 0, x + f, YB, gh), "mullion_%d" % i, "frame", "inferred", "E1", "glazing", BR)
# Round column in the back right corner
s.add(k.cyl(W - 0.5, YB - 0.5, 0, 0.5, H), "column", "column", "inferred", "E1 back right", "structure", (226, 220, 210))
# Timber panelling on both side walls (thin, full height)
s.add(k.box(0, 2.0, 0, 0.03, YB - 1.6, H), "panel_left", "panelling", "inferred", "E1", "panelling", WAL)
s.add(k.box(W - 0.03, 0.0, 0, W, YB - 1.0, H), "panel_right", "panelling", "inferred", "E1", "panelling", WAL)
# Shelving: left wall towards the back, right wall near the camera
s.add(k.box(0.03, YB - 1.6, 0, 0.38, YB - 0.05, 2.6), "shelving_left", "shelving", "inferred", "E1 left", "shelving", WAL)
s.add(k.box(W - 0.4, 0.4, 0, W - 0.03, 2.6, 2.7), "shelving_right", "shelving", "inferred", "E1 right", "shelving", WAL)
# Artworks
s.add(k.box(0.03, 3.4, 1.0, 0.08, 5.0, 2.35), "art_left", "artwork", "inferred", "E1", "art", ART)
s.add(k.box(W - 0.08, 6.0, 1.05, W - 0.03, 7.4, 2.25), "art_right", "artwork", "inferred", "E1", "art", ART)
# Linear pendant over the dining table, hung from the ceiling
s.add(k.box(5.85, 5.6, 1.95, 5.95, 7.6, 2.0), "pendant", "light", "inferred", "E1", "lighting", (230, 225, 200))
s.done(note="frames, column, panelling, shelving, art, pendant")
