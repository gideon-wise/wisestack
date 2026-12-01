"""Provenance for anything generated or downloaded.

Every image, mesh, texture or render that enters a WiseStack project gets a
sidecar JSON next to it: which tool and model made it, the full prompt and
parameters, the seed (or "unset"), hashes of reference images, cost, and the
licence. A run can then be reproduced where the tool allows it, and audited
where it does not.

Midjourney has no API and its terms forbid automation, so Midjourney images
come in as files the person downloaded. `parse_midjourney_filename` reads the
parameters that Midjourney leaves in the filename; the person adds the job id
and seed when they have them.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path

# Determinism classes used across WiseStack
FIXED = "fixed"        # pure code, same input gives same output (geometry, checks, cameras, downloads by id+hash)
SEEDED = "seeded"      # generator with a seed: repeatable on the same model version, may drift across versions
FREE = "free"          # deliberate variation for exploration; freeze the chosen result before it becomes evidence


def sha256(path: str | Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


_FLAG = re.compile(r"--([a-z]+)(?:[ _]+([^\s_-][^\s_]*))?", re.I)


def parse_midjourney_filename(name: str) -> dict:
    """Read Midjourney parameters and the job id out of a downloaded filename.

    Handles both '--ar 16:9' and the underscore form Midjourney writes to disk,
    e.g. '0609__--chaos_50_--ar_169_--stylize_500_--hd_--v_8.2_<uuid>_0.png'.
    """
    stem = Path(name).stem
    out: dict = {"source": "midjourney", "filename": Path(name).name, "params": {}}
    m = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(?:_(\d))?$", stem)
    if m:
        out["job_id"] = m.group(1)
        if m.group(2) is not None:
            out["grid_index"] = int(m.group(2))
        stem = stem[: m.start()].rstrip("_")
    for key, val in _FLAG.findall(stem):
        key = key.lower()
        if val:
            if key == "ar" and re.fullmatch(r"\d{3,4}", val):  # '169' written for 16:9
                val = {"169": "16:9", "916": "9:16", "43": "4:3", "34": "3:4", "32": "3:2", "23": "2:3", "21": "2:1", "11": "1:1"}.get(val, val)
            try:
                val = float(val) if "." in val else int(val)
            except ValueError:
                pass
        out["params"][key] = val if val != "" else True
    prompt_part = _FLAG.sub("", stem)
    words = [w for w in re.split(r"_+", prompt_part) if w]
    if words:
        # Midjourney names files '<username>_<start of prompt>_<job id>_<index>'
        out["user"] = words[0]
        out["prompt_fragment"] = " ".join(words[1:]).strip()
    v = out["params"].get("v")
    out["determinism"] = SEEDED if "seed" in out["params"] else FREE
    out["notes"] = []
    if "seed" not in out["params"]:
        out["notes"].append("No seed in the filename. Add it if you set one; otherwise this image cannot be regenerated, only reused.")
    if v and str(v).startswith("8") and "raw" not in out["params"]:
        out["notes"].append("V8 without --raw applies the house style. Use --raw for literal architecture.")
    if out["params"].get("chaos", 0) and float(out["params"].get("chaos", 0)) > 20:
        out["notes"].append("High --chaos: treat as concept evidence, not as a measured view.")
    return out


def write_sidecar(asset_path: str | Path, record: dict, project: str | Path | None = None) -> Path:
    """Write <asset>.wise.json next to the asset, and append the record to the project ledger."""
    asset_path = Path(asset_path)
    rec = {
        "asset": asset_path.name,
        "sha256": sha256(asset_path) if asset_path.exists() else None,
        "recorded": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    rec.update(record)
    rec.setdefault("determinism", SEEDED if rec.get("seed") not in (None, "unset") else FREE)
    for ref in rec.get("references", []) or []:
        if isinstance(ref, dict) and ref.get("path") and Path(ref["path"]).exists() and not ref.get("sha256"):
            ref["sha256"] = sha256(ref["path"])
    out = asset_path.with_name(asset_path.name + ".wise.json")
    out.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    if project:
        from . import ledger

        ledger.add(
            project,
            "decision",
            f"{rec.get('tool', 'tool?')} {rec.get('model', '')} produced {asset_path.name}",
            basis="inferred" if rec.get("kind") in ("image", "mesh") else "",
            evidence=str(out),
            result=rec["determinism"],
        )
    return out


DETERMINISM_TABLE = [
    # (what, class, how)
    ("Rhino geometry from stage scripts", FIXED, "spec.json in, same model out; random components get a logged seed"),
    ("Checks, scale, areas, clashes", FIXED, "pure code over a snapshot"),
    ("Cameras", FIXED, "named views saved as JSON: location, target, lens"),
    ("Downloaded assets and textures", FIXED, "pinned by source id, resolution and hash"),
    ("Materials and normal-map convention", FIXED, "recorded per material; DirectX for D5"),
    ("D5 exposure, white balance, sun", FIXED, "recorded per scene"),
    ("D5 AI generation", SEEDED, "Fixed Seed on, Structure Weight towards Accurate"),
    ("Higgsfield image-to-3D (Meshy, Tripo, SAM 3D)", SEEDED, "pass a seed; log model id; outputs go on WISE::REF layers"),
    ("Midjourney final-look retexture", SEEDED, "--seed, --sref code, --raw, low --chaos; log job id"),
    ("Concept images and moodboards", FREE, "explore wide, then freeze the chosen image as evidence with a sidecar"),
    ("Video takes", FREE, "several takes, keep the best, log all"),
]
