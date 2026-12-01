"""Incremental learning across runs.

Every run writes lessons to <project>/.wise/lessons.jsonl as they happen: what went wrong
or right, the evidence, and which WiseStack part should change (a skill, a check, a
playbook, the runner). At handover `review()` groups the lessons of one or more runs by
target, counts repeats, and writes LESSONS.md: the proposed changes to WiseStack, most
repeated first. A person (or the lead agent, with the person's yes) then applies them.
Nothing edits WiseStack by itself.
"""
from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path

KINDS = ("failure", "fix", "feedback", "win", "gap")


def _path(project) -> Path:
    p = Path(project) / ".wise" / "lessons.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def add(project, lesson: str, kind: str = "failure", target: str = "", evidence: str = "", source: str = "agent", stage: str = "") -> dict:
    """kind: failure | fix | feedback (from the person) | win | gap. target: the WiseStack part to change, e.g. 'check:clearance', 'skill:asset-hunt', 'runner'."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "kind": kind, "stage": stage, "lesson": lesson, "target": target or "unsorted", "evidence": evidence, "source": source}
    with open(_path(project), "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return row


def read(project) -> list[dict]:
    p = Path(project) / ".wise" / "lessons.jsonl"
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def review(projects, out: str | Path | None = None) -> str:
    """Group lessons from one or more runs by target. Feedback from the person ranks first, then repeats."""
    rows = []
    for pr in projects if isinstance(projects, (list, tuple)) else [projects]:
        for r in read(pr):
            r["run"] = str(pr)
            rows.append(r)
    by = defaultdict(list)
    for r in rows:
        by[r["target"]].append(r)
    order = sorted(by.items(), key=lambda kv: (-sum(r["kind"] == "feedback" for r in kv[1]), -len(kv[1]), kv[0]))
    lines = ["# Lessons to fold into WiseStack", "", f"{len(rows)} lessons from {len({r['run'] for r in rows})} run(s), grouped by the part they would change.", ""]
    for target, items in order:
        fb = sum(r["kind"] == "feedback" for r in items)
        lines.append(f"## {target}  ({len(items)} lesson{'s' if len(items) != 1 else ''}{', ' + str(fb) + ' from the person' if fb else ''})")
        for r in items:
            ev = f" Evidence: {r['evidence']}" if r.get("evidence") else ""
            lines.append(f"- [{r['kind']}{', ' + r['stage'] if r.get('stage') else ''}] {r['lesson']}{ev}")
        lines.append("")
    md = "\n".join(lines)
    if out:
        Path(out).write_text(md, encoding="utf-8")
    return md
