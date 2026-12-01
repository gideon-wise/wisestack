"""Evidence ledger: an append-only record of decisions, assumptions, checks and gates.

One JSON object per line in .wise/ledger.jsonl. Corrections are new rows that
supersede old ones, never edits. The ledger is what a reviewer reads to see
what was measured, what was guessed and who approved it.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

KINDS = ("start", "decision", "assumption", "check", "gate", "approval", "correction", "cost", "note")
BASES = ("measured", "inferred", "assumed", "unknown", "")


def path_for(project: str | Path) -> Path:
    return Path(project) / ".wise" / "ledger.jsonl"


def add(project: str | Path, kind: str, statement: str, stage: str = "", basis: str = "", evidence: str = "", result: str = "", **extra) -> dict:
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    if basis not in BASES:
        raise ValueError(f"basis must be one of {BASES}")
    row = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "kind": kind,
        "stage": stage,
        "statement": statement,
        "basis": basis,
        "evidence": evidence,
        "result": result,
    }
    row.update(extra)
    p = path_for(project)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def read(project: str | Path) -> list[dict]:
    p = path_for(project)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def record_stage(project: str | Path, report: dict) -> None:
    for r in report["results"]:
        add(project, "check", f"{r['check']}: {r['detail']}"[:300], stage=report["stage"], basis="measured", evidence=json.dumps(r.get("measured"))[:300], result=r["status"])
    add(project, "gate" if report.get("gate") else "check", f"Stage verdict {report['verdict']}", stage=report["stage"], result=report["verdict"])


def to_tsv(project: str | Path) -> str:
    rows = read(project)
    cols = ["ts", "kind", "stage", "basis", "statement", "evidence", "result"]
    lines = ["\t".join(cols)]
    for r in rows:
        cells = []
        for c in cols:
            v = str(r.get(c, "")).replace("\t", " ").replace("\n", " ")
            if v[:1] in ("=", "+", "-", "@"):
                v = "'" + v  # stop spreadsheets running formulas
            cells.append(v)
        lines.append("\t".join(cells))
    return "\n".join(lines) + "\n"
