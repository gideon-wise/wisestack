# -*- coding: utf-8 -*-
"""S4_camera: save the matched camera as a named view. Eye height and lens from the spec."""
from __future__ import print_function
import os, sys, json
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402

P = k.params()
cam = (P["cam_x"], 0.0, P["eye_h"])
tgt = (P["cam_x"], 9.0, P["eye_h"])
import scriptcontext as sc
_old = sc.doc.NamedViews.FindByName("WISE_E1")
if _old >= 0:
    sc.doc.NamedViews.Delete(_old)  # replace our own view, never a person's
res = k.w.named_view_from_camera("WISE_E1", cam, tgt, lens_mm=P["lens_mm"])
print(json.dumps({"stage": "S4_camera", "camera": cam, "target": tgt, "lens": P["lens_mm"], "view": res}))
