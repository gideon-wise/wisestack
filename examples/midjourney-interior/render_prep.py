#! python3
"""Set up a render: every WISE layer visible (glass, backdrop, ceiling), the named view restored, render size set.
Then run _-Render and _-SaveRenderWindowAs from the command line."""
import os, sys, json
PROJECT = os.environ.get("WISE_DEMO_DIR") or os.path.dirname(os.path.abspath(__file__))
VIEW = os.environ.get("WISE_RENDER_VIEW", "WISE_E1")
import Rhino, System
import rhinoscriptsyntax as rs
import scriptcontext as sc
for p in ("WISE::S1_shell::ceiling", "WISE::S1_shell::front", "WISE::S5_look::glass", "WISE::S5_look::backdrop", "WISE::S5_look::lights",
          "WISE::S2_joinery::exterior"):   # S4 hides the exterior canopy; renders need it back
    if rs.IsLayer(p):
        rs.LayerVisible(p, True)
view = sc.doc.Views.ActiveView
vp = view.ActiveViewport
if VIEW == "WISE_dining":
    C = 4.95
    old = sc.doc.NamedViews.FindByName("WISE_dining")
    if old >= 0:
        sc.doc.NamedViews.Delete(old)
    vp.ChangeToPerspectiveProjection(True, 24.0)
    vp.SetCameraLocations(Rhino.Geometry.Point3d(C + 1.2, 8.2, 1.1), Rhino.Geometry.Point3d(C + 5.6, 0.6, 1.55))
    vp.CameraUp = Rhino.Geometry.Vector3d(0, 0, 1)
    sc.doc.NamedViews.Add("WISE_dining", vp.Id)
idx = sc.doc.NamedViews.FindByName(VIEW)
sc.doc.NamedViews.Restore(idx, vp)
rset = sc.doc.RenderSettings
rset.UseViewportSize = False
rset.ImageSize = System.Drawing.Size(1472, 824)
sc.doc.RenderSettings = rset
view.Redraw()
print(json.dumps({"view": VIEW, "size": [1472, 824], "restored": idx >= 0}))
