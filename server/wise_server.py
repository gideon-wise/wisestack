"""WiseStack MCP server (stdio).

Runs next to your Rhino MCP (McNeel RhinoAI, rhinomcp, or any server that can
execute Python in Rhino). This server never touches Rhino itself. It gives the
agent the rules, the checks, the ledger and the exact Rhino snippets to run,
so "done" always means "measured and passed".
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

try:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server  # noqa: E402
except ModuleNotFoundError:  # mcp 2.x renamed it
    from mcp.server.mcpserver import MCPServer as _Server  # noqa: E402

from wise import assets, checks, compare, ledger, lessons, provenance, report, scale  # noqa: E402
from wise import spec as specmod  # noqa: E402
from wise.cli import main as cli_main  # noqa: E402

mcp = _Server("wisestack")
RHINO_DIR = (ROOT / "rhino").as_posix()


def _j(p):
    return json.loads(Path(p).read_text(encoding="utf-8")) if p else None


@mcp.tool()
def wise_init(project: str, workflow: str) -> str:
    """Start a run: creates <project>/.wise/ and copies the spec template for the workflow
    (image-to-model, text-to-model, model-to-better-model, scan-to-model). Fill the spec before any geometry."""
    cli_main(["init", project, "--workflow", workflow])
    return json.dumps({"spec": str(Path(project) / "wise.spec.yaml"), "next": "Fill the spec, then wise_validate."})


@mcp.tool()
def wise_validate(spec_path: str) -> str:
    """Check the spec: every parameter has a basis, guesses have ranges, measured values say where from, every stage has checks."""
    raw = _read_raw(spec_path)
    problems = specmod.validate(raw)
    return json.dumps({"valid": not problems, "problems": problems, "unknown": specmod.unknowns(raw)}, indent=2)


@mcp.tool()
def wise_compile(spec_path: str) -> str:
    """Write spec.json next to the spec so Rhino-side build scripts can read the parameters."""
    s = specmod.load(spec_path)
    return str(specmod.compile_json(s, Path(spec_path).with_suffix(".json")))


@mcp.tool()
def wise_rhino_snippet(action: str, project: str, stage: str = "", view: str = "", ids: list[str] | None = None, role: str = "", basis: str = "", source: str = "") -> str:
    """Return the exact Python to run in Rhino through your Rhino MCP's execute-python tool
    (with WiseRhino MCP: rhino_run_python).
    action: preflight | run_stage | snapshot | capture | checkpoint | clear_stage | tag | layer.
    run_stage runs <project>/.wise/build/<stage>.py with WISE_PROJECT and WISE_RHINO set.
    Snapshots go to <project>/.wise/snapshots/<stage>.json, captures to .wise/captures/<stage>_<view>.png."""
    p = Path(project).as_posix()
    head = (
        f'import sys\nsys.path.insert(0, r"{RHINO_DIR}")\nimport wise_rhino as w\n'
        "try:\n    import importlib\n    w = importlib.reload(w)\nexcept Exception:\n    w = reload(w)  # IronPython 2.7\n"
    )
    calls = {
        "preflight": "print(w.preflight())",
        "snapshot": f'print(w.snapshot(r"{p}/.wise/snapshots/{stage}.json"))',
        "capture": f'print(w.capture(r"{p}/.wise/captures/{stage}_{view or "view"}.png", view="{view}"))',
        "checkpoint": f'print(w.checkpoint(r"{p}/.wise/checkpoints/{stage}.3dm"))',
        "clear_stage": f'print(w.clear_stage("{stage}"))',
        "layer": f'print(w.stage_layer("{stage}"))',
        "tag": f'print(w.tag({json.dumps(ids or [])}, "{stage}", "{role}", "{basis}", "{source}"))',
        "run_stage": (
            f'import os\nos.environ["WISE_PROJECT"] = r"{p}"\nos.environ["WISE_RHINO"] = r"{RHINO_DIR}"\n'
            f'_path = r"{p}/.wise/build/{stage}.py"\n'
            "exec(compile(open(_path).read(), _path, 'exec'), {'__name__': '__main__'})"
        ),
    }
    if action not in calls:
        return f"Unknown action. Use one of {', '.join(calls)}."
    return head + calls[action]


@mcp.tool()
def wise_check(spec_path: str, stage: str, snapshot_path: str, project: str = "", previous_snapshot: str = "", baseline_snapshot: str = "") -> str:
    """Run a stage's checks on a Rhino snapshot. A stage is done only when the verdict is PASS.
    INCONCLUSIVE is not a pass. Results are written to the ledger when project is given."""
    s = specmod.load(spec_path)
    rep = checks.run_stage(s, stage, _j(snapshot_path), _j(previous_snapshot), _j(baseline_snapshot))
    if project:
        ledger.record_stage(project, rep)
        out = Path(project) / ".wise" / "stages" / f"{stage}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    return json.dumps(rep, indent=2)


@mcp.tool()
def wise_diff(before_snapshot: str, after_snapshot: str) -> str:
    """What changed between two snapshots: added, removed and modified objects with their layers."""
    return json.dumps(checks.diff(_j(before_snapshot), _j(after_snapshot)), indent=2)


@mcp.tool()
def wise_scale(references: list[dict], max_spread_pct: float = 3.0) -> str:
    """Combine scale references. Each: {name, model_length, real_length} or {name, model_length, known, count}.
    Known sizes include uk_brick_course, victorian_brick_course, internal_door_height, hatchback_length.
    Needs 2 or more references that agree. Outliers are rejected with the reason."""
    return json.dumps(scale.combine(references, max_spread_pct=max_spread_pct), indent=2)


@mcp.tool()
def wise_compare(reference_image: str, capture_image: str, overlay_path: str = "") -> str:
    """Score a model capture against a reference image: silhouette IoU and edge F1. Optional overlay image for a person to review."""
    res = compare.compare_images(reference_image, capture_image)
    if overlay_path:
        res["overlay"] = str(compare.overlay(reference_image, capture_image, overlay_path))
    return json.dumps(res, indent=2)


@mcp.tool()
def wise_ledger_add(project: str, kind: str, statement: str, stage: str = "", basis: str = "", evidence: str = "", result: str = "") -> str:
    """Append to the evidence ledger. kind: start, decision, assumption, check, gate, approval, correction, cost, note.
    basis: measured, inferred, assumed, unknown. Approvals come only from the person, never from the agent."""
    return json.dumps(ledger.add(project, kind, statement, stage, basis, evidence, result))


@mcp.tool()
def wise_status(project: str, spec_path: str) -> str:
    """Where the run is: stages passed, the next stage, open gates waiting for a person, unknown parameters."""
    s = specmod.load(spec_path)
    stage_dir = Path(project) / ".wise" / "stages"
    approvals = {r["stage"] for r in ledger.read(project) if r["kind"] == "approval"}
    rows, nxt = [], None
    for st in s["stages"]:
        f = stage_dir / f"{st['id']}.json"
        verdict = json.loads(f.read_text())["verdict"] if f.exists() else "NOT RUN"
        gate = st["id"] in (s.get("gates") or [])
        rows.append({"stage": st["id"], "verdict": verdict, "gate": gate, "approved": st["id"] in approvals})
        if nxt is None and (verdict != "PASS" or (gate and st["id"] not in approvals)):
            nxt = st["id"]
    return json.dumps({"stages": rows, "next": nxt, "unknown": specmod.unknowns(s)}, indent=2)


@mcp.tool()
def wise_report(project: str, spec_path: str) -> str:
    """Write .wise/REPORT.md: stages, every number with its basis, open problems, what it can't do, approvals."""
    s = specmod.load(spec_path)
    stage_dir = Path(project) / ".wise" / "stages"
    reps = [json.loads((stage_dir / f"{st['id']}.json").read_text()) for st in s["stages"] if (stage_dir / f"{st['id']}.json").exists()]
    return str(report.write(project, s, reps))


@mcp.tool()
def wise_asset_search(query: str, kinds: list[str] | None = None, sources: list[str] | None = None, limit: int = 6) -> str:
    """Search free assets with their licences. kinds: textures, hdris, models. sources: polyhaven, ambientcg, sketchfab.
    CC0 and CC-BY are safe for client renders; keep the attribution. Manufacturer portals are listed for manual download."""
    return json.dumps(assets.search(query, tuple(kinds or ["textures"]), tuple(sources or ["polyhaven", "ambientcg"]), limit), indent=2)


@mcp.tool()
def wise_texture_files(polyhaven_id: str, resolution: str = "2k", normal: str = "dx") -> str:
    """Pick the map files for a Poly Haven texture. normal='dx' for D5 (DirectX), 'gl' for Rhino or Blender (OpenGL)."""
    return json.dumps(assets.polyhaven_files(polyhaven_id, resolution, normal), indent=2)


@mcp.tool()
def wise_asset_download(url: str, dest_dir: str, project: str = "", source: str = "", asset_id: str = "", licence: str = "", attribution: str = "", expected_md5: str = "") -> str:
    """Download an asset to a LOCAL folder (not a cloud-only path), check its hash, unzip, map texture slots, and write a sidecar with the licence."""
    rec = {"source": source, "asset_id": asset_id, "licence": licence, "attribution": attribution}
    return json.dumps(assets.download(url, dest_dir, expected_md5 or None, rec, project or None), indent=2)


@mcp.tool()
def wise_uv_repeat(physical_size_m: float, model_units: str) -> str:
    """Model units per texture tile, so a texture of known real size maps at the right scale."""
    return json.dumps({"repeat": assets.uv_repeat(physical_size_m, model_units)})


@mcp.tool()
def wise_midjourney_parse(path_or_filename: str) -> str:
    """Read Midjourney parameters and job id from a downloaded image's filename. Midjourney has no API and forbids
    automation, so images come in as files the person downloaded. Add the seed and full prompt if they have them."""
    return json.dumps(provenance.parse_midjourney_filename(path_or_filename), indent=2)


@mcp.tool()
def wise_record_generation(asset_path: str, tool: str, model: str = "", prompt: str = "", params: dict | None = None, seed: str = "unset", references: list[dict] | None = None, cost_credits: float = 0, licence: str = "", project: str = "", kind: str = "image") -> str:
    """Write a provenance sidecar for a generated image, mesh, video or render (Higgsfield, Midjourney, D5 AI, other).
    Log every generation, including the ones you discard, so a result can be reproduced or explained."""
    rec = {"tool": tool, "model": model, "prompt": prompt, "params": params or {}, "seed": seed, "references": references or [], "cost_credits": cost_credits, "licence": licence, "kind": kind}
    return str(provenance.write_sidecar(asset_path, rec, project or None))


@mcp.tool()
def wise_determinism_plan() -> str:
    """What must be fixed, what is seeded, and what may vary freely in a WiseStack run."""
    return json.dumps([{"what": w, "class": c, "how": h} for w, c, h in provenance.DETERMINISM_TABLE], indent=2)


@mcp.tool()
def wise_lesson_add(project: str, lesson: str, kind: str = "failure", target: str = "", evidence: str = "", stage: str = "", source: str = "agent") -> str:
    """Log a lesson the moment it happens, so WiseStack improves from every run.
    kind: failure | fix | feedback (the person's words) | win | gap. target: the part to change, e.g. 'check:clearance',
    'skill:asset-hunt', 'playbook:orchestration', 'runner'. Log the person's feedback verbatim as kind=feedback."""
    return json.dumps(lessons.add(project, lesson, kind, target, evidence, source, stage))


@mcp.tool()
def wise_lessons_review(projects: list[str], out: str = "") -> str:
    """Group lessons from one or more runs by the WiseStack part they would change, the person's feedback first, then repeats.
    Writes LESSONS.md when out is given. The lead proposes the changes; the person approves them before WiseStack is edited."""
    return lessons.review(projects, out or None)


def _read_raw(path):
    path = Path(path)
    if path.suffix in (".yaml", ".yml"):
        import yaml

        return yaml.safe_load(path.read_text(encoding="utf-8"))
    return json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    mcp.run()
