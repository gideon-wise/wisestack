"""wise: command line for WiseStack.

  wise init <project> --workflow image-to-model     create .wise/ and a spec from the template
  wise validate <spec>                              check the spec before any geometry
  wise compile <spec>                               write spec.json for Rhino-side scripts
  wise check <spec> <stage> <snapshot> [--previous S] [--baseline B]
  wise diff <before> <after>
  wise scale <refs.json>                            combine scale references
  wise compare <reference.png> <capture.png> [--overlay out.png]
  wise ledger <project> add <kind> <statement> [--stage S --basis B --evidence E --result R]
  wise ledger <project> tsv
  wise report <project> <spec>                      build .wise/REPORT.md from saved stage results
  wise status <project> <spec>                      stages passed, next stage, open gates
  wise lessons <project> [<project> ...]            group logged lessons into .wise/LESSONS.md
  wise doctor                                       check the install: Python, packages, server, templates
  wise setup <claude-code|claude-desktop|cursor>    print the exact command or config to connect the MCP server

Exit code 0 only when the verdict is PASS.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from . import checks, compare, ledger, report, scale
from . import spec as specmod

HERE = Path(__file__).resolve().parent.parent


def _load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8")) if p else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="wise", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init")
    p.add_argument("project")
    p.add_argument("--workflow", choices=specmod.WORKFLOWS + ("interior-from-image",), required=True)

    p = sub.add_parser("validate")
    p.add_argument("spec")

    p = sub.add_parser("compile")
    p.add_argument("spec")
    p.add_argument("--out")

    p = sub.add_parser("check")
    p.add_argument("spec")
    p.add_argument("stage")
    p.add_argument("snapshot")
    p.add_argument("--previous")
    p.add_argument("--baseline")
    p.add_argument("--project", help="record results in this project's ledger")

    p = sub.add_parser("diff")
    p.add_argument("before")
    p.add_argument("after")

    p = sub.add_parser("scale")
    p.add_argument("refs")
    p.add_argument("--max-spread", type=float, default=3.0)

    p = sub.add_parser("compare")
    p.add_argument("reference")
    p.add_argument("capture")
    p.add_argument("--overlay")

    p = sub.add_parser("ledger")
    p.add_argument("project")
    p.add_argument("action", choices=["add", "tsv", "show"])
    p.add_argument("kind", nargs="?")
    p.add_argument("statement", nargs="?")
    p.add_argument("--stage", default="")
    p.add_argument("--basis", default="")
    p.add_argument("--evidence", default="")
    p.add_argument("--result", default="")

    p = sub.add_parser("report")
    p.add_argument("project")
    p.add_argument("spec")

    p = sub.add_parser("status")
    p.add_argument("project")
    p.add_argument("spec")

    p = sub.add_parser("lessons")
    p.add_argument("projects", nargs="+")

    sub.add_parser("doctor")

    p = sub.add_parser("setup")
    p.add_argument("client", choices=["claude-code", "claude-desktop", "cursor"])

    a = ap.parse_args(argv)

    if a.cmd == "doctor":
        return doctor()

    if a.cmd == "setup":
        print(setup_text(a.client))
        return 0

    if a.cmd == "lessons":
        from . import lessons

        out = Path(a.projects[0]) / ".wise" / "LESSONS.md"
        print(lessons.review(a.projects, out))
        return 0

    if a.cmd == "status":
        s = specmod.load(a.spec)
        stage_dir = Path(a.project) / ".wise" / "stages"
        approvals = {r["stage"] for r in ledger.read(a.project) if r["kind"] == "approval"}
        nxt = None
        for st in s["stages"]:
            f = stage_dir / f"{st['id']}.json"
            verdict = json.loads(f.read_text())["verdict"] if f.exists() else "NOT RUN"
            gate = st["id"] in (s.get("gates") or [])
            mark = " (gate, approved)" if gate and st["id"] in approvals else (" (gate, waiting for a person)" if gate else "")
            print(f"{st['id']:<16} {verdict}{mark}")
            if nxt is None and (verdict != "PASS" or (gate and st["id"] not in approvals)):
                nxt = st["id"]
        print(f"next: {nxt or 'handover'}")
        return 0

    if a.cmd == "init":
        proj = Path(a.project)
        (proj / ".wise" / "snapshots").mkdir(parents=True, exist_ok=True)
        (proj / ".wise" / "captures").mkdir(parents=True, exist_ok=True)
        (proj / ".wise" / "checkpoints").mkdir(parents=True, exist_ok=True)
        (proj / ".wise" / "stages").mkdir(parents=True, exist_ok=True)
        tpl = HERE / "templates" / f"{a.workflow}.spec.yaml"
        dest = proj / "wise.spec.yaml"
        if not dest.exists():
            shutil.copy(tpl, dest)
        ledger.add(proj, "start", f"New {a.workflow} run", result="started")
        print(json.dumps({"project": str(proj), "spec": str(dest)}))
        return 0

    if a.cmd == "validate":
        data = _read_spec_raw(a.spec)
        problems = specmod.validate(data)
        print(json.dumps({"valid": not problems, "problems": problems, "unknown": specmod.unknowns(data)}, indent=2))
        return 0 if not problems else 1

    if a.cmd == "compile":
        s = specmod.load(a.spec)
        out = a.out or str(Path(a.spec).with_suffix(".json"))
        print(specmod.compile_json(s, out))
        return 0

    if a.cmd == "check":
        s = specmod.load(a.spec)
        rep = checks.run_stage(s, a.stage, _load_json(a.snapshot), _load_json(a.previous), _load_json(a.baseline))
        if a.project:
            ledger.record_stage(a.project, rep)
            out = Path(a.project) / ".wise" / "stages" / f"{a.stage}.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print(json.dumps(rep, indent=2))
        return 0 if rep["verdict"] == checks.PASS else 2

    if a.cmd == "diff":
        print(json.dumps(checks.diff(_load_json(a.before), _load_json(a.after)), indent=2))
        return 0

    if a.cmd == "scale":
        res = scale.combine(_load_json(a.refs), max_spread_pct=a.max_spread)
        print(json.dumps(res, indent=2))
        return 0 if res["verdict"] == "PASS" else 2

    if a.cmd == "compare":
        res = compare.compare_images(a.reference, a.capture)
        if a.overlay:
            res["overlay"] = str(compare.overlay(a.reference, a.capture, a.overlay))
        print(json.dumps(res, indent=2))
        return 0

    if a.cmd == "ledger":
        if a.action == "add":
            print(json.dumps(ledger.add(a.project, a.kind, a.statement or "", a.stage, a.basis, a.evidence, a.result)))
        elif a.action == "tsv":
            sys.stdout.write(ledger.to_tsv(a.project))
        else:
            print(json.dumps(ledger.read(a.project), indent=2))
        return 0

    if a.cmd == "report":
        s = specmod.load(a.spec)
        stage_dir = Path(a.project) / ".wise" / "stages"
        order = [st["id"] for st in s["stages"]]
        reps = [json.loads((stage_dir / f"{sid}.json").read_text()) for sid in order if (stage_dir / f"{sid}.json").exists()]
        print(report.write(a.project, s, reps))
        return 0
    return 1


def doctor() -> int:
    """Check the install. Prints one line per item and exits 0 only if everything needed is there."""
    import importlib
    import platform

    ok = True

    def line(good, what, fix=""):
        nonlocal ok
        ok = ok and good
        print(("OK    " if good else "FIX   ") + what + ("" if good else "   -> " + fix))

    line(sys.version_info >= (3, 10), f"Python {platform.python_version()} (3.10 or newer)", "install Python 3.10+ or use uv")
    for mod, pkg in (("yaml", "pyyaml"), ("numpy", "numpy"), ("PIL", "pillow"), ("mcp", "mcp")):
        try:
            importlib.import_module(mod)
            line(True, f"package {pkg}")
        except ImportError:
            line(False, f"package {pkg}", f"pip install {pkg}")
    for rel in ("server/wise_server.py", "rhino/wise_rhino.py", "skills/wise-mode/SKILL.md"):
        line((HERE / rel).exists(), rel, "re-clone or re-copy the WiseStack folder")
    tpls = sorted(t.name.split(".")[0] for t in (HERE / "templates").glob("*.spec.yaml"))
    line(bool(tpls), "templates: " + ", ".join(tpls), "templates/ folder missing")
    uv = shutil.which("uv")
    print(("OK    " if uv else "NOTE  ") + ("uv found" if uv else "uv not found: the plugin's MCP config uses uv. Install it (https://docs.astral.sh/uv/) or use `wise setup` for a plain-Python config"))
    print("NOTE  Rhino side: connect Rhino with WiseRhino MCP (github.com/gideon-wise/wise-rhino-mcp, works offline), McNeel RhinoAI, rhinomcp, or _-RunPythonScript")
    print("ready" if ok else "not ready: fix the lines marked FIX")
    return 0 if ok else 1


def setup_text(client: str) -> str:
    server = (HERE / "server" / "wise_server.py").as_posix()
    py = Path(sys.executable).as_posix()
    if client == "claude-code":
        return (
            "# As a plugin (recommended):\n"
            "/plugin marketplace add gideon-wise/wisestack\n"
            "/plugin install wisestack@wisestack\n\n"
            "# Or just the MCP server:\n"
            f'claude mcp add wisestack -- "{py}" "{server}"\n\n'
            "# Rhino itself (offline): https://github.com/gideon-wise/wise-rhino-mcp\n"
            'claude mcp add wise-rhino -- python "<WiseRhino folder>/server/wise_rhino_mcp.py"'
        )
    block = {"mcpServers": {"wisestack": {"command": py, "args": [server]}}}
    where = {
        "claude-desktop": "Claude Desktop > Settings > Developer > Edit Config, then merge this into claude_desktop_config.json and restart:",
        "cursor": "Cursor: merge this into ~/.cursor/mcp.json (or copy the whole folder to ~/.cursor/plugins/local/wisestack):",
    }[client]
    return where + "\n" + json.dumps(block, indent=2)


def _read_spec_raw(path):
    path = Path(path)
    if path.suffix in (".yaml", ".yml"):
        import yaml

        return yaml.safe_load(path.read_text(encoding="utf-8"))
    return json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.exit(main())
