# -*- coding: utf-8 -*-
"""Stage S3_floors: one slab per level, top surfaces at each floor level."""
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

STAGE = "S3_floors"
with open(os.path.join(PROJECT, "wise.spec.json")) as f:
    spec = json.load(f)
P = {k: v.get("value") for k, v in spec["parameters"].items()}
SLAB, INSET = 0.25, 0.30  # assumed: logged below

w.clear_stage(STAGE)
layer = w.stage_layer(STAGE)
if layer < 0:
    raise RuntimeError("Could not make layer WISE::" + STAGE)
ids = []
for i in range(int(P["storeys"])):
    top = 0.0 if i == 0 else P["ground_floor"] + (i - 1) * P["floor_to_floor"]
    box = Rhino.Geometry.BoundingBox(INSET, INSET, float(top - SLAB), float(P["footprint_w"] - INSET), float(P["footprint_d"] - INSET), float(top))
    slab = Rhino.Geometry.Brep.CreateFromBox(box)
    if slab is None or not slab.IsSolid:
        raise RuntimeError("Slab L{0} is not a closed solid".format(i))
    attrs = Rhino.DocObjects.ObjectAttributes()
    attrs.LayerIndex = layer
    attrs.Name = "slab_L{0}".format(i)
    ids.append(sc.doc.Objects.AddBrep(slab, attrs))
w.tag(ids, STAGE, "slab", "inferred", source="storeys and floor_to_floor from E1")
sc.doc.Views.Redraw()
print(json.dumps({"stage": STAGE, "slabs": len(ids), "assumed": {"slab_thickness": SLAB, "inset": INSET}}))
