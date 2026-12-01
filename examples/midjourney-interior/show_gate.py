#! python3
"""Gate review: E1 next to the model from the same camera, with the overlay and the verdict."""
import os, sys, json
PROJECT = os.environ.get("WISE_DEMO_DIR") or os.path.dirname(os.path.abspath(__file__))
os.environ["WISE_PROJECT"] = PROJECT
sys.path.insert(0, PROJECT)
if "wise_run" in sys.modules:
    del sys.modules["wise_run"]
import wise_run as r
rep = r.load(os.path.join(PROJECT, ".wise", "stages", "S4_camera.json"))
notes = os.path.join(PROJECT, ".wise", "gate_notes.txt")
extra = open(notes).read().splitlines() if os.path.exists(notes) else []
lines = r.verdict_lines(rep) + [""] + extra + ["", "GATE: a person approves the camera match before materials and render.", "The agent never writes the approval."]
r.hud(lines, "WiseStack  |  Gate S4_camera", image=os.path.join(PROJECT, ".wise", "captures", "S4_gate_board.png"))
