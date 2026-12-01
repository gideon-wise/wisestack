"""The handover report: what was built, what was measured, what was guessed, and what it can't do."""
from __future__ import annotations

import json
from pathlib import Path

from . import ledger, spec as specmod

ICON = {"PASS": "PASS", "FAIL": "FAIL", "INCONCLUSIVE": "INCONCLUSIVE"}


def build(project: str | Path, spec: dict, stage_reports: list[dict]) -> str:
    project = Path(project)
    lines = [f"# {spec.get('project', 'Project')}", ""]
    lines.append(f"Workflow: {spec.get('workflow')} · Units: {spec.get('units')}")
    if spec.get("goal"):
        lines += ["", f"**Goal.** {spec['goal']}"]

    lines += ["", "## Stages", "", "| Stage | Goal | Verdict | Gate | Not tested |", "| --- | --- | --- | --- | --- |"]
    for r in stage_reports:
        nt = "; ".join(r.get("not_tested", [])[:3])
        lines.append(f"| {r['stage']} | {r.get('goal', '')} | {ICON[r['verdict']]} | {'yes' if r.get('gate') else ''} | {nt} |")

    lines += ["", "## Every number and how it is known", "", "| Parameter | Value | Basis | Range | From |", "| --- | --- | --- | --- | --- |"]
    for row in specmod.basis_table(spec):
        lines.append(f"| {row['name']} | {row['value']} {row['unit']} | {row['basis']} | {row['range']} | {row['from']} |")

    failing = [(r["stage"], x) for r in stage_reports for x in r["results"] if x["status"] != "PASS"]
    if failing:
        lines += ["", "## Open problems", ""]
        for stage, x in failing:
            lines.append(f"- **{stage} · {x['check']} · {x['status']}.** {x['detail']}")

    unknown = specmod.unknowns(spec)
    limits = list(spec.get("limits", []) or [])
    if unknown:
        limits.append("Unknown, and not filled in by guesswork: " + ", ".join(unknown) + ".")
    assumed = [r["name"] for r in specmod.basis_table(spec) if r["basis"] == "assumed"]
    if assumed:
        limits.append("Assumed, inside a stated range, not measured: " + ", ".join(assumed) + ".")
    lines += ["", "## What it can't do", ""]
    lines += [f"- {l}" for l in limits] or ["- Nothing recorded. Write the limits into the spec before handover."]

    approvals = [r for r in ledger.read(project) if r["kind"] == "approval"]
    lines += ["", "## Approvals", ""]
    lines += [f"- {a['ts']} · {a['stage']} · {a['statement']}" for a in approvals] or ["- None yet. Gates need a person's approval before the next stage."]

    cost = [r for r in ledger.read(project) if r["kind"] == "cost"]
    if cost:
        total = sum(float(r.get("usd", 0) or 0) for r in cost)
        lines += ["", f"Recorded cost: ${total:.2f} over {len(cost)} entries."]
    lines += ["", "Full trail: `.wise/ledger.jsonl`. Every object in Rhino carries `wise.stage`, `wise.role` and `wise.basis` user text.", ""]
    return "\n".join(lines)


def write(project: str | Path, spec: dict, stage_reports: list[dict]) -> Path:
    out = Path(project) / ".wise" / "REPORT.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(project, spec, stage_reports), encoding="utf-8")
    (Path(project) / ".wise" / "report.json").write_text(json.dumps(stage_reports, indent=2), encoding="utf-8")
    return out
