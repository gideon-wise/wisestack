#! python3
import os, sys
PROJECT = os.environ.get("WISE_DEMO_DIR") or os.path.dirname(os.path.abspath(__file__))
os.environ["WISE_PROJECT"] = PROJECT
sys.path.insert(0, PROJECT)
if "wise_run" in sys.modules:
    del sys.modules["wise_run"]
import wise_run
wise_run.run("S3_furniture")
