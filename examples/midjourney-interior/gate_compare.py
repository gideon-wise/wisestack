"""S4 gate, outside Rhino (needs numpy and Pillow): camera-match score, overlay, gate board, report."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P / "wisestack"))
from wise import checks, compare, ledger, report  # noqa: E402
from wise import spec as specmod  # noqa: E402

cap_dir = P / ".wise" / "captures"
cap = Image.open(cap_dir / "S4_camera_E1.png").convert("RGBA")
see_through = np.asarray(cap.split()[-1]) < 16          # nothing drawn = looking out through the glazing
m = Image.new("RGBA", cap.size, (255, 255, 255, 0))
m.putalpha(Image.fromarray((see_through * 255).astype("uint8")))
m.save(cap_dir / "S4_window_mask.png")

s = specmod.load(P / "wise.spec.json")
snap = json.loads((P / ".wise" / "snapshots" / "S4_camera.json").read_text())
rep = checks.run_stage(s, "S4_camera", snap)
(P / ".wise" / "stages" / "S4_camera.json").write_text(json.dumps(rep, indent=2))
ledger.record_stage(P, rep)
compare.overlay(P / "refs" / "E1_window_mask.png", cap_dir / "S4_window_mask.png", cap_dir / "S4_overlay.png", size=(1472, 824))

# Gate board: E1 | model from the matched camera | overlay (red E1 only, cyan model only, white both)
H = 260
def fit(img):
    img = img.convert("RGB")
    return img.resize((int(img.width * H / img.height), H))
e1 = fit(Image.open(P / "refs" / "E1_midjourney.png"))
view = fit(Image.open(cap_dir / "S4_camera_E1_view.png"))
ov = fit(Image.open(cap_dir / "S4_overlay.png"))
board = Image.new("RGB", (e1.width + view.width + ov.width + 20, H + 28), (24, 24, 24))
d = ImageDraw.Draw(board)
x = 0
for img, label in ((e1, "E1 Midjourney (free, frozen)"), (view, "Rhino model, camera WISE_E1"), (ov, "Glazing overlay: red E1, cyan model")):
    board.paste(img, (x, 28))
    d.text((x + 6, 7), label, fill=(235, 235, 235))
    x += img.width + 10
board.save(cap_dir / "S4_gate_board.png")
sc = rep["results"][0]
print(json.dumps({"verdict": rep["verdict"], "scores": sc.get("measured")}, indent=1))
