#! python3
"""One command: S4 camera capture, plan capture, then hero and dining renders saved to renders/.
Built so a run can finish even if the screen locks after the command is typed."""
import os, sys, time
import Rhino
PROJECT = os.environ.get("WISE_DEMO_DIR") or os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(PROJECT, "renders")
if not os.path.isdir(OUT):
    os.makedirs(OUT)
TAG = time.strftime("%H%M")


def run_file(name, env=None):
    for k, v in (env or {}).items():
        os.environ[k] = v
    p = os.path.join(PROJECT, name)
    exec(compile(open(p).read(), p, "exec"), {"__name__": "__main__", "__file__": p})


def settle(seconds):
    end = time.time() + seconds
    while time.time() < end:
        Rhino.RhinoApp.Wait()
        time.sleep(0.25)


def render(view, name, seconds=40):
    run_file("render_prep.py", {"WISE_RENDER_VIEW": view})
    Rhino.RhinoApp.RunScript("_-Render", False)
    settle(seconds)
    path = os.path.join(OUT, "%s_%s.png" % (name, TAG))
    Rhino.RhinoApp.RunScript('_-SaveRenderWindowAs "%s"' % path, False)
    settle(2)
    Rhino.RhinoApp.RunScript("_CloseRenderWindow", False)
    print("saved", path)


os.environ["WISE_PROJECT"] = PROJECT
run_file("run_S4_camera.py")
run_file("top_capture.py")
render("WISE_E1", "hero")
render("WISE_dining", "dining")
print("render_all done", TAG)
