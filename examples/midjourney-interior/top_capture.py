#! python3
"""Plan capture for verification: Top view, ceiling and front wall hidden, everything else shaded."""
import os
import Rhino, System
import rhinoscriptsyntax as rs
import scriptcontext as sc
PROJECT = os.environ.get("WISE_DEMO_DIR") or os.path.dirname(os.path.abspath(__file__))
for p in ("WISE::S1_shell::ceiling", "WISE::S5_look::backdrop", "WISE::S5_look::glass"):
    if rs.IsLayer(p):
        rs.LayerVisible(p, False)
view = sc.doc.Views.ActiveView
vp = view.ActiveViewport
vp.ChangeToParallelProjection(True)
vp.SetCameraLocations(Rhino.Geometry.Point3d(5.5, 3.25, 0), Rhino.Geometry.Point3d(5.5, 3.25, 30))
vp.CameraUp = Rhino.Geometry.Vector3d(0, 1, 0)
vp.ZoomBoundingBox(Rhino.Geometry.BoundingBox(-0.5, -2.8, 0, 11.5, 9.5, 3))
mode = Rhino.Display.DisplayModeDescription.FindByName("Shaded")
if mode:
    vp.DisplayMode = mode
view.Redraw()
cap = Rhino.Display.ViewCapture()
cap.Width, cap.Height = 1400, 1500
cap.DrawGrid = False
cap.DrawAxes = False
bmp = cap.CaptureToBitmap(view)
out = os.path.join(PROJECT, ".wise", "captures", "S6_plan.png")
bmp.Save(out, System.Drawing.Imaging.ImageFormat.Png)
print(out)
