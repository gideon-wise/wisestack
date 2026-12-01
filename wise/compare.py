"""Compare a model capture with a reference image.

The capture should come from wise_snapshot.capture() with a transparent
background, from a camera matched to the reference. The reference can be a
photo, a render, a sketch or a mask. The scores are cheap and numeric, so the
agent does not need to send screenshots to the model for every step.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def _load(path: str | Path, size=None) -> Image.Image:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(str(p))
    img = Image.open(p)
    img.load()
    if size:
        img = img.resize(size, Image.BILINEAR)
    return img


def mask(img: Image.Image, threshold: int = 24) -> np.ndarray:
    """Foreground mask. Uses alpha when present, else distance from the corner background colour."""
    if img.mode in ("RGBA", "LA") and np.asarray(img.split()[-1]).min() < 250:
        return np.asarray(img.split()[-1]) > 16
    rgb = np.asarray(img.convert("RGB")).astype(np.int16)
    corners = np.array([rgb[0, 0], rgb[0, -1], rgb[-1, 0], rgb[-1, -1]])
    bg = np.median(corners, axis=0)
    dist = np.abs(rgb - bg).sum(axis=2)
    return dist > threshold


def edges(img: Image.Image) -> np.ndarray:
    g = img.convert("L").filter(ImageFilter.FIND_EDGES)
    a = np.asarray(g)
    return a > max(24, np.percentile(a, 90))


def _dilate(m: np.ndarray, r: int) -> np.ndarray:
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    return out


def compare_images(reference: str | Path, capture: str | Path, size=(512, 512), tol_px: int = 3) -> dict:
    ref = _load(reference, size)
    cap = _load(capture, size)
    mr, mc = mask(ref), mask(cap)
    inter = np.logical_and(mr, mc).sum()
    union = np.logical_or(mr, mc).sum()
    iou = float(inter / union) if union else 0.0
    er, ec = edges(ref), edges(cap)
    precision = float((ec & _dilate(er, tol_px)).sum() / max(ec.sum(), 1))
    recall = float((er & _dilate(ec, tol_px)).sum() / max(er.sum(), 1))
    f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
    # where the model sticks out of, or falls short of, the reference
    over = float(np.logical_and(mc, ~mr).sum() / max(mr.sum(), 1))
    under = float(np.logical_and(mr, ~mc).sum() / max(mr.sum(), 1))
    return {
        "iou": round(iou, 4),
        "edge_f1": round(f1, 4),
        "edge_precision": round(precision, 4),
        "edge_recall": round(recall, 4),
        "model_beyond_reference": round(over, 4),
        "reference_not_covered": round(under, 4),
    }


def overlay(reference: str | Path, capture: str | Path, out: str | Path, size=(1024, 1024)) -> Path:
    """Red = reference only, cyan = model only, white = both. For the human at a gate."""
    ref = _load(reference, size)
    cap = _load(capture, size)
    mr, mc = mask(ref), mask(cap)
    rgb = np.zeros((size[1], size[0], 3), dtype=np.uint8)
    rgb[mr & ~mc] = (230, 60, 60)
    rgb[mc & ~mr] = (60, 200, 230)
    rgb[mr & mc] = (240, 240, 240)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgb).save(out)
    return out
