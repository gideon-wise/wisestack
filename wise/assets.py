"""Asset hunting: search and download free textures, HDRIs and models with their licences.

Sources with public APIs:
  Poly Haven   CC0. No key. A unique User-Agent is required. Credit "Powered by Poly Haven".
  ambientCG    CC0. No key. API v3 (2026), v2 still served.
  Sketchfab    Per-model Creative Commons licences. Search is open; downloads need the
               person's own API token. Keep attribution with the asset.

Manufacturer and BIM portals (BIMobject, 3D Warehouse, Vitra, Muuto...) forbid
scraping or redistribution: list them for the person to download by hand.

Every download is pinned by source, id, resolution and file hash, and gets a
provenance sidecar with its licence, so the same scene can be rebuilt later.
Rhino may have its internet blocked; this module runs outside Rhino.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

UA = os.environ.get("WISE_USER_AGENT", "WiseStack/0.2 (architecture agent toolkit; https://github.com/gideon-wise/wisestack)")
TIMEOUT = 20

LICENCE_OK_FOR_CLIENT_RENDERS = {"cc0", "cc-by", "by", "cc-by-sa", "by-sa", "royalty-free"}

MANUAL_SOURCES = [
    {"name": "BIMobject", "url": "https://www.bimobject.com", "rule": "Manual download only. Project use allowed; no redistribution, no bulk or automated download, no AI training."},
    {"name": "3D Warehouse", "url": "https://3dwarehouse.sketchup.com", "rule": "Manual download. Use in client visualisations is allowed; no redistribution or aggregation."},
    {"name": "Vitra (pCon)", "url": "https://vitra.com/en-us/professionals/tools/pcon", "rule": "Manual, through pCon. Use in your own project renders only."},
    {"name": "Muuto", "url": "https://professionals.muuto.com", "rule": "Manual, digital showroom or pCon. Use in your own project renders only."},
    {"name": "Blendkit", "url": "https://www.blendkit.com", "rule": "Through its Rhino add-on (needs Blender). Royalty-free or CC0; no resale of models."},
]


def _get_json(url: str, headers: dict | None = None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8"))


# -------------------------------------------------------------- Poly Haven

def polyhaven_search(query: str, kind: str = "textures", limit: int = 8, _get=_get_json) -> list[dict]:
    q = urllib.parse.urlencode({"q": query[:100], "t": kind, "limit": limit})
    hits = _get(f"https://api.polyhaven.com/search?{q}")
    ids = hits if isinstance(hits, list) else hits.get("results", hits.get("assets", []))
    out = []
    for item in ids[:limit]:
        aid = item if isinstance(item, str) else item.get("id") or item.get("slug")
        out.append({"source": "polyhaven", "id": aid, "kind": kind, "licence": "cc0", "url": f"https://polyhaven.com/a/{aid}", "credit": "Powered by Poly Haven"})
    return out


def polyhaven_files(asset_id: str, resolution: str = "2k", normal: str = "dx", _get=_get_json) -> dict:
    """Pick map files for one texture. normal='dx' for D5 (DirectX), 'gl' for Rhino/Blender (OpenGL)."""
    files = _get(f"https://api.polyhaven.com/files/{urllib.parse.quote(asset_id)}")
    want = {
        "albedo": ["Diffuse", "diff", "Color"],
        "normal": ["nor_dx", "nor_gl"] if normal == "dx" else ["nor_gl", "nor_dx"],
        "roughness": ["Rough", "rough"],
        "ao": ["AO", "ao"],
        "displacement": ["Displacement", "disp"],
        "arm": ["arm"],
    }
    picked = {}
    for slot, keys in want.items():
        for k in keys:
            entry = files.get(k)
            if not entry:
                continue
            res = entry.get(resolution) or next(iter(entry.values()))
            fmt = res.get("jpg") or res.get("png") or next(iter(res.values()))
            picked[slot] = {"url": fmt["url"], "md5": fmt.get("md5"), "map": k}
            if slot == "normal":
                picked[slot]["convention"] = "directx" if "dx" in k else "opengl"
            break
    return picked


# ---------------------------------------------------------------- ambientCG

def ambientcg_search(query: str, kind: str = "material", limit: int = 8, _get=_get_json) -> list[dict]:
    try:
        q = urllib.parse.urlencode({"q": query, "type": kind, "sort": "popular", "limit": limit, "include": "downloads,dimensions,tags"})
        data = _get(f"https://ambientcg.com/api/v3/assets?{q}")
        items = data.get("assets") or data.get("data") or data.get("foundAssets") or []
    except Exception:
        q = urllib.parse.urlencode({"q": query, "type": kind.capitalize() if kind != "3d-model" else "3DModel", "limit": limit, "include": "downloadData,dimensionsData"})
        data = _get(f"https://ambientcg.com/api/v2/full_json?{q}")
        items = data.get("foundAssets", [])
    out = []
    for it in items[:limit]:
        aid = it.get("id") or it.get("assetId")
        out.append({
            "source": "ambientcg",
            "id": aid,
            "kind": kind,
            "licence": "cc0",
            "url": f"https://ambientcg.com/view?id={aid}",
            "size_m": _ambient_size(it),
            "download_2k_jpg": f"https://ambientcg.com/get?file={aid}_2K-JPG.zip",
        })
    return out


def _ambient_size(item: dict):
    dims = item.get("dimensions") or item.get("dimensionX")
    try:
        if isinstance(dims, dict):
            return round(float(dims.get("x") or dims.get("width")) / 100.0, 3)  # cm to m
        if dims:
            return round(float(dims) / 100.0, 3)
    except (TypeError, ValueError):
        return None
    return None


# ---------------------------------------------------------------- Sketchfab

def sketchfab_search(query: str, licences=("cc0", "by"), max_faces: int = 200_000, limit: int = 12, _get=_get_json) -> list[dict]:
    params = {"type": "models", "q": query, "downloadable": "true", "max_face_count": max_faces, "count": min(limit, 24), "sort_by": "-likeCount"}
    out = []
    for lic in licences:
        q = urllib.parse.urlencode({**params, "license": lic})
        data = _get(f"https://api.sketchfab.com/v3/search?{q}")
        for m in data.get("results", [])[:limit]:
            user = (m.get("user") or {}).get("displayName") or (m.get("user") or {}).get("username")
            out.append({
                "source": "sketchfab",
                "id": m.get("uid"),
                "name": m.get("name"),
                "licence": lic,
                "faces": m.get("faceCount"),
                "url": m.get("viewerUrl"),
                "author": user,
                "attribution": f"\"{m.get('name')}\" by {user} on Sketchfab, licence {lic.upper()}",
                "download": "needs the person's Sketchfab API token (SKETCHFAB_TOKEN)",
            })
    return out[:limit]


def sketchfab_download_url(uid: str, token: str | None = None, _get=_get_json) -> str:
    token = token or os.environ.get("SKETCHFAB_TOKEN")
    if not token:
        raise PermissionError("Set SKETCHFAB_TOKEN to download from Sketchfab. Search works without it.")
    data = _get(f"https://api.sketchfab.com/v3/models/{uid}/download", headers={"Authorization": f"Token {token}"})
    return (data.get("gltf") or data.get("glb") or {}).get("url")


# ----------------------------------------------------------------- download

def download(url: str, dest_dir: str | Path, expected_md5: str | None = None, record: dict | None = None, project=None) -> dict:
    """Download to a LOCAL folder (not a cloud-only path), check the hash, unzip, and write a sidecar."""
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    name = urllib.parse.unquote(Path(urllib.parse.urlparse(url).path).name) or "download"
    if "file=" in url:
        name = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["file"][0]
    path = dest_dir / name
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
            f.write(r.read())
    md5 = hashlib.md5(path.read_bytes()).hexdigest()
    if expected_md5 and md5 != expected_md5:
        raise ValueError(f"Hash mismatch for {name}: got {md5}, expected {expected_md5}")
    files = [path]
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as z:
            z.extractall(dest_dir / path.stem)
            files = [dest_dir / path.stem / n for n in z.namelist()]
    from .provenance import FIXED, write_sidecar

    rec = {"tool": "download", "url": url, "md5": md5, "determinism": FIXED, "kind": "asset"}
    rec.update(record or {})
    write_sidecar(path, rec, project)
    return {"path": str(path), "md5": md5, "files": [str(f) for f in files], "slots": map_slots(files)}


def map_slots(files) -> dict:
    """Map texture files to material slots by the naming conventions D5 and Rhino understand."""
    rules = [
        ("albedo", ("_color", "_albedo", "_diff", "basecolor", "_col")),
        ("normal_dx", ("normaldx", "nor_dx", "_normal_dx")),
        ("normal_gl", ("normalgl", "nor_gl", "_normal_gl")),
        ("normal", ("_normal", "_nrm", "_nor")),
        ("roughness", ("_rough",)),
        ("metallic", ("_metal",)),
        ("ao", ("_ao", "ambientocclusion")),
        ("displacement", ("_disp", "_height", "displacement")),
        ("opacity", ("_opacity", "_alpha")),
    ]
    slots = {}
    for f in files:
        low = Path(f).name.lower()
        for slot, keys in rules:
            if any(k in low for k in keys) and slot not in slots:
                slots[slot] = str(f)
                break
    if "normal" not in slots:
        slots["normal"] = slots.get("normal_dx") or slots.get("normal_gl")
    return slots


def uv_repeat(physical_size_m: float, model_units: str) -> float:
    """Model units per texture tile, so a 1.2 m oak texture repeats every 1.2 m in a mm or m model."""
    per_m = {"Millimeters": 1000.0, "Centimeters": 100.0, "Meters": 1.0, "Feet": 3.28084, "Inches": 39.3701}
    return physical_size_m * per_m.get(model_units, 1.0)


def search(query: str, kinds=("textures",), sources=("polyhaven", "ambientcg"), limit: int = 6, _get=None) -> dict:
    """One call across sources. Failures are reported per source, never hidden."""
    results, errors = [], {}
    _get = _get or _get_json
    for src in sources:
        try:
            if src == "polyhaven":
                for k in kinds:
                    results += polyhaven_search(query, k if k in ("textures", "hdris", "models") else "textures", limit, _get=_get)
            elif src == "ambientcg":
                k = "material" if "textures" in kinds else ("3d-model" if "models" in kinds else "hdri")
                results += ambientcg_search(query, k, limit, _get=_get)
            elif src == "sketchfab":
                results += sketchfab_search(query, limit=limit, _get=_get)
        except Exception as e:  # network blocked, rate limited, API changed
            errors[src] = f"{type(e).__name__}: {e}"
    return {"query": query, "results": results, "errors": errors, "manual_sources": MANUAL_SOURCES if "models" in kinds else []}
