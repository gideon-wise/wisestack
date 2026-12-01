"""A full WiseStack run on the Royal Docks mill example, with synthetic snapshots.

This shows the loop without Rhino: the snapshots below are what wise_rhino.py
would write. In a real run the builder agent writes the stage scripts in
build/, runs them through the Rhino MCP, and snapshots the real document.

    python examples/run_demo.py
"""
import copy
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import yaml  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from fixtures import mill, obj  # noqa: E402
from wise import checks, ledger, report  # noqa: E402
from wise import spec as specmod  # noqa: E402

PROJ = ROOT / "examples" / "royal-docks-mill"
SPEC = PROJ / "wise.spec.yaml"


def say(msg):
    print(msg)


def save_snapshot(name, snap):
    p = PROJ / ".wise" / "snapshots" / f"{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(snap, indent=1))
    return snap


def run(stage, snap, spec, previous=None, baseline=None):
    rep = checks.run_stage(spec, stage, snap, previous, baseline)
    ledger.record_stage(PROJ, rep)
    out = PROJ / ".wise" / "stages" / f"{stage}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=2))
    fails = [f"{r['check']}={r['status']}" for r in rep["results"] if r["status"] != "PASS"]
    say(f"  {stage:<13} {rep['verdict']:<12} {'; '.join(fails)}")
    return rep


def elevation(snap, path, dx=0, dy=0, scale=10):
    """Front elevation silhouette of the selection: a stand-in for a camera-matched capture."""
    im = Image.new("RGBA", (600, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for o in snap["objects"]:
        if o["user"].get("wise.role") in ("mass",):
            x0, _, z0, x1, _, z1 = o["bbox"]
            d.rectangle((50 + x0 * scale + dx, 460 - z1 * scale + dy, 50 + x1 * scale + dx, 460 - z0 * scale + dy), fill=(90, 90, 90, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def main():
    if (PROJ / ".wise").exists():
        shutil.rmtree(PROJ / ".wise")
    raw = yaml.safe_load(SPEC.read_text())
    ledger.add(PROJ, "start", "Demo run: Royal Docks mill, image to model")
    say("1. Rules gate with an unknown left in the spec")
    spec = specmod.load(SPEC)
    snap0 = save_snapshot("S0_preflight", {"doc": {"units": "Meters", "tolerance": 0.001}, "objects": []})
    run("S0_preflight", snap0, spec)
    run("S1_rules", snap0, spec)

    say("2. The person decides the unknown: roof plant left out, assumed 0 m within 0 to 3 m")
    raw["parameters"]["roof_plant"] = {"value": 0.0, "unit": "m", "basis": "assumed", "range": [0.0, 3.0], "note": "left out until the roof is surveyed"}
    SPEC.with_name("wise.spec.decided.yaml").write_text(yaml.safe_dump(raw, sort_keys=False))
    spec = specmod.load(SPEC.with_name("wise.spec.decided.yaml"))
    specmod.compile_json(spec, PROJ / "wise.spec.json")
    ledger.add(PROJ, "assumption", "roof_plant assumed 0 m (left out), range 0 to 3 m", stage="S1_rules", basis="assumed")
    run("S1_rules", snap0, spec)
    ledger.add(PROJ, "approval", "Gideon: rules approved, leave the roof plant out for now", stage="S1_rules")

    say("3. Massing: first attempt reads 9 storeys off the photo, second attempt 10")
    first = save_snapshot("S2_massing_try1", mill(storeys=9))
    run("S2_massing", first, spec)
    good = mill()
    s2 = save_snapshot("S2_massing", {"doc": good["doc"], "objects": [o for o in good["objects"] if o["user"]["wise.stage"] == "S2_massing"]})
    run("S2_massing", s2, spec)
    ledger.add(PROJ, "approval", "Gideon: massing approved", stage="S2_massing")

    say("4. Floors: a stray column floats at +50 m, the stage is rebuilt from the spec")
    bad = mill(float_one=True)
    bad["objects"] = [o for o in bad["objects"] if o["user"]["wise.stage"] in ("S2_massing", "S3_floors")]
    run("S3_floors", save_snapshot("S3_floors_try1", bad), spec)
    s3 = copy.deepcopy(good)
    s3["objects"] = [o for o in s3["objects"] if o["user"]["wise.stage"] in ("S2_massing", "S3_floors")]
    run("S3_floors", save_snapshot("S3_floors", s3), spec)

    say("5. Openings, with a change budget against the floors snapshot")
    s4 = save_snapshot("S4_openings", copy.deepcopy(good))
    run("S4_openings", s4, spec, previous=s3)

    say("6. Compare: capture from the matched camera against the photo outline")
    elevation(good, PROJ / "refs" / "front_mask.png", dx=0, dy=0)
    elevation(good, PROJ / ".wise" / "captures" / "S5_front.png", dx=3, dy=-2)
    run("S5_compare", s4, spec)
    ledger.add(PROJ, "approval", "Gideon: outline matches the photo", stage="S5_compare")

    say("7. Handover")
    run("S6_handover", s4, spec)
    ledger.add(PROJ, "cost", "Demo run, no model calls", usd=0)

    reps = [json.loads((PROJ / ".wise" / "stages" / f"{s['id']}.json").read_text()) for s in spec["stages"]]
    out = report.write(PROJ, spec, reps)
    (PROJ / ".wise" / "ledger.tsv").write_text(ledger.to_tsv(PROJ))
    say(f"\nReport: {out.relative_to(ROOT)}\nLedger: {len(ledger.read(PROJ))} rows")


if __name__ == "__main__":
    main()
