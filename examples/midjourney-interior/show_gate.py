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
lines = r.verdict_lines(rep) + ["", "Run 1: IoU 0.742 (cam_x 3.55). Correction from the overlay: cam_x 3.8 in the spec.", "Run 2: IoU 0.749. Shell and glazing line up. What is left:", "  - terrace furniture and plants outside the glass are not modelled", "  - mullions sit about 12 px left of E1", "Not tuning again just to clear 0.75. Decision goes to the person:", "  approve the match, or ask for the terrace and mullion fix.","", "GATE: a person approves the camera match before materials and render.", "The agent never writes the approval."]
r.hud(lines, "WiseStack  |  Gate S4_camera", image=os.path.join(PROJECT, ".wise", "captures", "S4_gate_board.png"))
