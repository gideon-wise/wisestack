#! python3
# -*- coding: utf-8 -*-
"""WiseStack demo runner, inside Rhino 8 (CPython). Called by run_<stage>.py.

build stage from the spec -> snapshot the document -> run the stage checks in Rhino
-> write the verdict to the ledger -> show the result. Nothing is "done" unless PASS.
"""
import json
import os
import sys

PROJECT = os.environ["WISE_PROJECT"]
RH = os.path.join(PROJECT, "wisestack", "rhino")
os.environ["WISE_RHINO"] = RH
for p in (RH, os.path.join(PROJECT, "wisestack"), os.path.join(PROJECT, "build")):
    if p not in sys.path:
        sys.path.insert(0, p)
for m in [m for m in list(sys.modules) if m in ("_kit", "wise_rhino") or m == "wise" or m.startswith("wise.")]:
    del sys.modules[m]  # always run the files on disk, never a stale copy

import Rhino  # noqa: E402
import rhinoscriptsyntax as rs  # noqa: E402
import scriptcontext as sc  # noqa: E402
import wise_rhino as w  # noqa: E402
from wise import checks, ledger  # noqa: E402

ORDER = ["S0_preflight", "S1_shell", "S2_joinery", "S3_furniture", "S4_camera", "S5_look", "S6_assets"]
W = os.path.join(PROJECT, ".wise")
DEPENDENTS = {"S3_furniture": ["S6_assets"]}   # assets sit on the proxies; rebuild them after S3


def spec():
    with open(os.path.join(PROJECT, "wise.spec.json")) as f:
        s = json.load(f)
    s["_base"] = PROJECT
    return s


def snap_path(stage):
    return os.path.join(W, "snapshots", stage + ".json")


def load(path):
    if path and os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return None


def verdict_lines(rep):
    lines = ["%s   %s" % (rep["stage"], rep["verdict"]), rep.get("goal", ""), ""]
    for r in rep["results"]:
        m = r.get("measured")
        if isinstance(m, dict):
            m = ", ".join("%s %s" % (k, v) for k, v in list(m.items())[:4])
        lines.append("%-14s %-12s %s" % (r["check"], r["status"], str(m)[:60]))
    lines += ["", "Not tested:"] + ["  - " + n for n in rep.get("not_tested", [])[:5]]
    return lines


def hud(lines, title="WiseStack", image=None):
    for l in lines:
        print(l)
    try:
        import Eto.Drawing as ed
        import Eto.Forms as ef
        import Rhino.UI

        old = sc.sticky.get("wise_hud")
        if old is not None:
            try:
                old.Close()
            except Exception:
                pass
        f = ef.Form()
        f.Title = title
        f.Topmost = True
        layout = ef.DynamicLayout()
        layout.Padding = ed.Padding(8)
        if image and os.path.exists(image):
            iv = ef.ImageView()
            iv.Image = ed.Bitmap(image)
            iv.Size = ed.Size(900, 260)
            layout.AddRow(iv)
        t = ef.TextArea()
        t.ReadOnly = True
        t.Font = ed.Fonts.Monospace(10)
        t.Text = "\n".join(lines)
        t.Size = ed.Size(900 if image else 560, 300)
        layout.AddRow(t)
        f.Content = layout
        f.Owner = Rhino.UI.RhinoEtoApp.MainWindow
        f.Show()
        f.Location = ed.Point(860, 470) if not image else ed.Point(130, 150)
        sc.sticky["wise_hud"] = f
    except Exception as e:
        print("HUD not available: %s" % e)


def present(stage):
    """Presentation camera for the video. Runs AFTER the snapshot, so checks always see every object."""
    for path in ("WISE::S1_shell::ceiling", "WISE::S1_shell::front"):
        if rs.IsLayer(path):
            rs.LayerVisible(path, False)
    view = sc.doc.Views.Find("Perspective", False) or sc.doc.Views.ActiveView
    sc.doc.Views.ActiveView = view
    try:
        view.Maximized = True
    except Exception:
        pass
    vp = view.ActiveViewport
    vp.ChangeToPerspectiveProjection(True, 35.0)
    vp.SetCameraLocations(Rhino.Geometry.Point3d(3.8, 4.2, 0.4), Rhino.Geometry.Point3d(-5.0, -9.0, 11.0))
    mode = Rhino.Display.DisplayModeDescription.FindByName("Shaded")
    if mode:
        vp.DisplayMode = mode
    view.Redraw()


def run(stage):
    s = spec()
    os.makedirs(os.path.join(W, "snapshots"), exist_ok=True)
    os.makedirs(os.path.join(W, "stages"), exist_ok=True)
    if stage == "S0_preflight":
        print(json.dumps(w.preflight()))
        ledger.add(PROJECT, "start", "Run started in Rhino: " + str(sc.doc.Name or "untitled document"), stage=stage)
    else:
        for p in ("WISE::S1_shell::ceiling", "WISE::S1_shell::front"):
            if rs.IsLayer(p):
                rs.LayerVisible(p, True)
        for dep in DEPENDENTS.get(stage, []):   # a rebuilt stage invalidates what was placed from it
            w.clear_stage(dep)
        w.snapshot(os.path.join(W, "snapshots", stage + "_before.json"))  # change budget compares with the model as it was just before this build
        path = os.path.join(PROJECT, "build", stage + ".py")
        exec(compile(open(path).read(), path, "exec"), {"__name__": "__main__"})
    for p in ("WISE::S1_shell::ceiling", "WISE::S1_shell::front"):  # snapshot sees everything
        if rs.IsLayer(p):
            rs.LayerVisible(p, True)
    w.snapshot(snap_path(stage))
    prev = load(os.path.join(W, "snapshots", stage + "_before.json"))
    rep = checks.run_stage(s, stage, load(snap_path(stage)), prev)
    with open(os.path.join(W, "stages", stage + ".json"), "w") as f:
        json.dump(rep, f, indent=2)
    ledger.record_stage(PROJECT, rep)
    if rep["verdict"] == "PASS":
        os.makedirs(os.path.join(W, "checkpoints"), exist_ok=True)
        w.checkpoint(os.path.join(W, "checkpoints", stage + ".3dm"))  # a copy; the open document is unchanged
    if stage != "S0_preflight":
        present(stage)
    hud(verdict_lines(rep), "WiseStack  |  " + stage)
    return rep
