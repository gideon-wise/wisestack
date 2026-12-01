#! python3
"""S3, S5 and S6 in one go (one typed command), then save and set up the hero render."""
import os, sys
PROJECT = os.environ.get("WISE_DEMO_DIR") or os.path.dirname(os.path.abspath(__file__))
os.environ["WISE_PROJECT"] = PROJECT
sys.path.insert(0, PROJECT)
if "wise_run" in sys.modules:
    del sys.modules["wise_run"]
import wise_run
out = []
for st in ("S3_furniture", "S5_look", "S6_assets"):
    rep = wise_run.run(st)
    out.append("%s  %s" % (st, rep["verdict"]))
import scriptcontext as sc
sc.doc.Save()
p = os.path.join(PROJECT, "render_prep.py")
os.environ["WISE_RENDER_VIEW"] = "WISE_E1"
exec(compile(open(p).read(), p, "exec"), {"__name__": "__main__"})
wise_run.hud(out + ["", "Saved. Hero view set for rendering."], "WiseStack  |  S3 + S5 + S6")
