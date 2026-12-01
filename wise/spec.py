"""Project spec: the rules the model must obey, written before any geometry.

A spec says what is known and how it is known. Every parameter carries a
basis: measured, inferred, assumed or unknown. Stages list the checks that
must pass before the stage can be called done.
"""
from __future__ import annotations

import json
from pathlib import Path

BASES = ("measured", "inferred", "assumed", "unknown")
WORKFLOWS = ("image-to-model", "text-to-model", "model-to-better-model", "scan-to-model")
UNITS = ("Millimeters", "Centimeters", "Meters", "Inches", "Feet")


class SpecError(ValueError):
    pass


def load(path: str | Path) -> dict:
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix in (".yaml", ".yml"):
        import yaml  # optional dependency, only needed for YAML specs

        data = yaml.safe_load(text)
    else:
        data = json.loads(text)
    problems = validate(data)
    if problems:
        raise SpecError("Spec has problems:\n- " + "\n- ".join(problems))
    data["_base"] = str(path.resolve().parent)  # relative file paths in checks resolve from the spec's folder
    return data


def validate(spec: dict) -> list[str]:
    problems: list[str] = []
    if not isinstance(spec, dict):
        return ["Spec must be a mapping."]
    for key in ("project", "workflow", "units", "stages"):
        if key not in spec:
            problems.append(f"Missing '{key}'.")
    if spec.get("workflow") and spec["workflow"] not in WORKFLOWS:
        problems.append(f"workflow must be one of {', '.join(WORKFLOWS)}.")
    if spec.get("units") and spec["units"] not in UNITS:
        problems.append(f"units must be one of {', '.join(UNITS)}.")

    params = spec.get("parameters", {}) or {}
    for name, p in params.items():
        if not isinstance(p, dict):
            problems.append(f"Parameter '{name}' must be a mapping with value and basis.")
            continue
        basis = p.get("basis")
        if basis not in BASES:
            problems.append(f"Parameter '{name}' needs basis: one of {', '.join(BASES)}.")
        if basis != "unknown" and "value" not in p:
            problems.append(f"Parameter '{name}' has basis '{basis}' but no value.")
        if basis in ("inferred", "assumed") and "range" not in p:
            problems.append(f"Parameter '{name}' is {basis}; give it a range so the guess is bounded.")
        rng = p.get("range")
        if rng is not None:
            if not (isinstance(rng, list) and len(rng) == 2 and rng[0] <= rng[1]):
                problems.append(f"Parameter '{name}' range must be [low, high].")
            elif "value" in p and not (rng[0] <= p["value"] <= rng[1]):
                problems.append(f"Parameter '{name}' value {p['value']} is outside its range {rng}.")
        if basis == "measured" and not p.get("from"):
            problems.append(f"Parameter '{name}' is measured; say what it was measured from ('from').")

    ids = set()
    for i, stage in enumerate(spec.get("stages", []) or []):
        sid = stage.get("id")
        if not sid:
            problems.append(f"Stage {i + 1} needs an id.")
            continue
        if sid in ids:
            problems.append(f"Stage id '{sid}' is repeated.")
        ids.add(sid)
        if not stage.get("checks"):
            problems.append(f"Stage '{sid}' has no checks. A stage with no checks cannot be verified.")
    for gate in spec.get("gates", []) or []:
        if gate not in ids:
            problems.append(f"Gate '{gate}' is not a stage id.")
    return problems


def param(spec: dict, name: str, default=None):
    p = (spec.get("parameters") or {}).get(name)
    if p is None:
        return default
    return p.get("value", default)


def resolve(value, spec: dict):
    """Allow checks to reference parameters as '$name' or '$a*$b' style expressions."""
    if isinstance(value, str) and value.startswith("="):
        expr = value[1:]
        names = {k: v.get("value") for k, v in (spec.get("parameters") or {}).items() if isinstance(v, dict)}
        return eval(expr, {"__builtins__": {}}, names)  # noqa: S307 - spec authors are trusted, no builtins
    if isinstance(value, str) and value.startswith("$"):
        return param(spec, value[1:])
    if isinstance(value, dict):
        return {k: resolve(v, spec) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve(v, spec) for v in value]
    return value


def unknowns(spec: dict) -> list[str]:
    return [k for k, v in (spec.get("parameters") or {}).items() if isinstance(v, dict) and v.get("basis") == "unknown"]


def basis_table(spec: dict) -> list[dict]:
    rows = []
    for name, p in (spec.get("parameters") or {}).items():
        rows.append(
            {
                "name": name,
                "value": p.get("value", ""),
                "unit": p.get("unit", ""),
                "basis": p.get("basis", ""),
                "range": p.get("range", ""),
                "from": p.get("from", ""),
                "note": p.get("note", ""),
            }
        )
    return rows


def compile_json(spec: dict, out: str | Path) -> Path:
    """Write the spec as JSON so Rhino-side scripts (IronPython or CPython) can read it without PyYAML."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({k: v for k, v in spec.items() if not k.startswith("_")}, indent=2), encoding="utf-8")
    return out
