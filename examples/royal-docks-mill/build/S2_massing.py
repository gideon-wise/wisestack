# -*- coding: utf-8 -*-
"""Stage S2_massing for the Royal Docks mill. Runs inside Rhino through the Rhino MCP.

Idempotent: clears its own stage, rebuilds from spec.json, tags everything.
Every dimension comes from the spec. No literals.
"""
from __future__ import print_function

import json
import os
import sys

import Rhino
import scriptcontext as sc

# The run_stage snippet sets WISE_PROJECT and WISE_RHINO, so the script works
# wherever it lives (examples/ or <project>/.wise/build/) and however it is sent.
PROJECT = os.environ.get("WISE_PROJECT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("WISE_RHINO") or os.path.join(PROJECT, "..", "..", "rhino"))
import wise_rhino as w  # noqa: E402

STAGE = "S2_massing"
with open(os.path.join(PROJECT, "wise.spec.json")) as f:
    spec = json.load(f)
P = {k: v.get("value") for k, v in spec["parameters"].items()}

w.clear_stage(STAGE)
layer = w.stage_layer(STAGE)
if layer < 0:
    raise RuntimeError("Could not make layer WISE::" + STAGE)

height = P["ground_floor"] + (P["storeys"] - 1) * P["floor_to_floor"] + P["parapet"]
box = Rhino.Geometry.BoundingBox(0.0, 0.0, 0.0, float(P["footprint_w"]), float(P["footprint_d"]), float(height))
brep = Rhino.Geometry.Brep.CreateFromBox(box)
if brep is None or not brep.IsSolid:
    raise RuntimeError("Massing is not a closed solid")

attrs = Rhino.DocObjects.ObjectAttributes()
attrs.LayerIndex = layer
attrs.Name = "mill_mass"
gid = sc.doc.Objects.AddBrep(brep, attrs)
w.tag([gid], STAGE, "mass", "measured", source="E3 footprint + inferred storeys")
sc.doc.Views.Redraw()
print(json.dumps({"stage": STAGE, "mass": 1, "height": height, "id": str(gid)}))
