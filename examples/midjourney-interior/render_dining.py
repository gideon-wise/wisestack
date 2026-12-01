#! python3
import os
os.environ["WISE_RENDER_VIEW"] = "WISE_dining"
p = os.path.join(os.environ.get("WISE_DEMO_DIR") or os.path.dirname(os.path.abspath(__file__)), "render_prep.py")
exec(compile(open(p).read(), p, "exec"), {"__name__": "__main__"})
