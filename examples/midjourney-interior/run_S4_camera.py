#! python3
"""S4: save the matched camera, capture the model from it. The comparison runs outside Rhino (numpy)."""
import os, sys, json
PROJECT = os.environ.get("WISE_DEMO_DIR") or os.path.dirname(os.path.abspath(__file__))
os.environ["WISE_PROJECT"] = PROJECT
sys.path.insert(0, PROJECT)
if "wise_run" in sys.modules:
    del sys.modules["wise_run"]
import wise_run as r
import rhinoscriptsyntax as rs
import scriptcontext as sc
for p in ("WISE::S1_shell::ceiling", "WISE::S1_shell::front"):
    if rs.IsLayer(p):
        rs.LayerVisible(p, True)
for p in ("WISE::S5_look::glass", "WISE::S5_look::backdrop", "WISE::S2_joinery::exterior"):  # the camera-match test looks through the glazing
    if rs.IsLayer(p):
        rs.LayerVisible(p, False)
path = os.path.join(PROJECT, "build", "S4_camera.py")
exec(compile(open(path).read(), path, "exec"), {"__name__": "__main__"})
cap = os.path.join(PROJECT, ".wise", "captures")
a = r.w.capture(os.path.join(cap, "S4_camera_E1.png"), view="WISE_E1", width=1472, height=824, display_mode="Shaded", transparent=True)
b = r.w.capture(os.path.join(cap, "S4_camera_E1_view.png"), view="WISE_E1", width=1472, height=824, display_mode="Arctic", transparent=False)
r.w.snapshot(r.snap_path("S4_camera"))
v = sc.doc.Views.ActiveView
r.hud(["Matched camera saved as WISE_E1", "eye 1.5 m (inferred), lens 28.6 (inferred)", "", json.dumps(a), "", "Comparing with E1 outside Rhino..."], "WiseStack  |  S4_camera")
