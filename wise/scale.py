"""Scale from evidence.

Images, videos, splats and AI meshes have no units. Scale comes from things
whose real size is known: a brick course, a tape line, a door, a car, a floor
tile, a mapped footprint. One reference is a guess. Two that agree are
evidence. This module combines references, rejects outliers and says why.
"""
from __future__ import annotations

from statistics import median

# Typical sizes in metres. Always prefer a measured value from the site.
KNOWN = {
    "uk_brick_course": 0.075,  # 65 mm brick + 10 mm joint
    "victorian_brick_course": 0.086,
    "us_brick_course": 0.0667,  # 3 courses per 8 in
    "concrete_block_course": 0.200,
    "internal_door_height": 2.040,
    "external_door_height": 2.100,
    "stair_riser_uk_max": 0.220,
    "parking_bay_width_uk": 2.400,
    "hatchback_length": 4.000,
    "standard_ceiling_uk": 2.400,
    "person_eye_height": 1.600,
}


def combine(refs: list[dict], max_spread_pct: float = 3.0, mad_k: float = 3.0) -> dict:
    """Each ref: {name, model_length, real_length} or {name, model_length, known, count}.

    Returns the scale factor (real per model unit), kept and rejected refs with
    reasons, and a verdict. Two or more agreeing refs are needed for PASS.
    """
    rows = []
    for r in refs:
        real = r.get("real_length")
        if real is None and r.get("known"):
            if r["known"] not in KNOWN:
                rows.append({**r, "factor": None, "why": f"Unknown reference '{r['known']}'."})
                continue
            real = KNOWN[r["known"]] * r.get("count", 1)
        model = r.get("model_length")
        if not model or not real:
            rows.append({**r, "factor": None, "why": "Missing model or real length."})
            continue
        rows.append({**r, "real_length": real, "factor": real / model})
    usable = [r for r in rows if r.get("factor")]
    if not usable:
        return {"verdict": "INCONCLUSIVE", "factor": None, "kept": [], "rejected": rows, "detail": "No usable reference."}
    med = median(r["factor"] for r in usable)
    mad = median(abs(r["factor"] - med) for r in usable) or med * 0.005
    kept, rejected = [], [r for r in rows if not r.get("factor")]
    for r in usable:
        dev_pct = 100 * (r["factor"] - med) / med
        if abs(r["factor"] - med) > mad_k * mad and abs(dev_pct) > max_spread_pct / 2:
            rejected.append({**r, "why": f"{dev_pct:+.1f}% from the median of the other references."})
        else:
            kept.append({**r, "deviation_pct": round(dev_pct, 2)})
    factor = sum(r["factor"] for r in kept) / len(kept)
    spread = 100 * (max(r["factor"] for r in kept) - min(r["factor"] for r in kept)) / factor if len(kept) > 1 else None
    if len(kept) < 2:
        verdict, detail = "INCONCLUSIVE", "Only 1 reference survived. Add a second, ideally on a different face."
    elif spread is not None and spread > max_spread_pct:
        verdict, detail = "FAIL", f"References disagree by {spread:.1f}% (limit {max_spread_pct}%)."
    else:
        verdict, detail = "PASS", f"{len(kept)} references agree within {spread:.2f}%."
    return {"verdict": verdict, "factor": factor, "spread_pct": spread, "kept": kept, "rejected": rejected, "detail": detail}
