# -*- coding: utf-8 -*-
"""Small geometry kit for the demo stages. Works in IronPython 2.7 and CPython 3 inside Rhino 8."""
from __future__ import print_function

import json
import os
import sys

import Rhino
import scriptcontext as sc

PROJECT = os.environ.get("WISE_PROJECT")
sys.path.insert(0, os.environ.get("WISE_RHINO"))
import wise_rhino as w  # noqa: E402

G = Rhino.Geometry
TOL = 0.001


def params():
    with open(os.path.join(PROJECT, "wise.spec.json")) as f:
        spec = json.load(f)
    return dict((k, v.get("value")) for k, v in spec["parameters"].items())


def box(x0, y0, z0, x1, y1, z1):
    return G.Brep.CreateFromBox(G.BoundingBox(float(x0), float(y0), float(z0), float(x1), float(y1), float(z1)))


def cyl(cx, cy, z0, r, h):
    circle = G.Circle(G.Plane(G.Point3d(cx, cy, z0), G.Vector3d.ZAxis), r)
    return G.Brep.CreateFromCylinder(G.Cylinder(circle, h), True, True)


def union(breps):
    out = G.Brep.CreateBooleanUnion(breps, TOL)
    if out and len(out) == 1:
        return out[0]
    joined = G.Brep.JoinBreps(breps, TOL)
    return joined[0] if joined and len(joined) == 1 else breps[0]


class Stage(object):
    def __init__(self, stage):
        self.stage = stage
        w.clear_stage(stage)  # idempotent: a rerun replaces this stage, nothing else
        self.layer = w.stage_layer(stage)
        self.groups = {}
        self.colors = {}

    def add(self, brep, name, role, basis, source="", sub=None, color=None):
        if brep is None or not brep.IsValid:
            raise RuntimeError("Invalid geometry for " + name)
        layer = self.layer
        if sub:
            key = sub
            if key not in self.groups:
                self.groups[key] = w.stage_layer(self.stage, sub, color)
            layer = self.groups[key]
        attrs = Rhino.DocObjects.ObjectAttributes()
        attrs.LayerIndex = layer
        attrs.Name = name
        oid = sc.doc.Objects.AddBrep(brep, attrs)
        w.tag([str(oid)], self.stage, role, basis, source)
        return oid

    def done(self, **info):
        sc.doc.Views.Redraw()
        info["stage"] = self.stage
        print(json.dumps(info))
