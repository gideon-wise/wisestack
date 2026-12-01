"""Synthetic snapshots that look like what rhino/wise_rhino.py writes."""
import copy
import uuid


def obj(layer, bbox, role=None, stage=None, basis="inferred", type_="brep", solid=True, naked=0, name="", **extra):
    user = {}
    if role:
        user["wise.role"] = role
    if stage:
        user["wise.stage"] = stage
    if basis:
        user["wise.basis"] = basis
    o = {
        "id": str(uuid.uuid4()),
        "type": type_,
        "layer": layer,
        "name": name,
        "bbox": list(bbox),
        "valid": True,
        "solid": solid,
        "naked_edges": naked,
        "non_manifold_edges": 0,
        "user": user,
        "has_material": True,
    }
    o.update(extra)
    return o


def mill(storeys=10, ftf=3.4, ground=4.2, parapet=1.1, w=48.2, d=18.5, float_one=False, open_one=False):
    """A mill: one massing solid, a slab per level, and openings in rows."""
    h = ground + (storeys - 1) * ftf + parapet
    objs = [obj("WISE::S2_massing", (0, 0, 0, w, d, h), role="mass", stage="S2_massing", basis="measured", name="mill_mass")]
    for i in range(storeys):
        z = 0.0 if i == 0 else ground + (i - 1) * ftf
        top = z if i == 0 else z
        objs.append(
            obj("WISE::S3_floors", (0.3, 0.3, top - 0.25 if i else -0.25, w - 0.3, d - 0.3, top), role="slab", stage="S3_floors", name=f"slab_L{i}", plan_area=(w - 0.6) * (d - 0.6))
        )
    # S3 slabs: level 0 top at 0.0, level i top at ground + (i-1)*ftf  -> first above ground is 4.2
    if float_one:
        objs.append(obj("WISE::S3_floors", (5, 5, 50, 6, 6, 51), role="column", stage="S3_floors", name="floating_column"))
    if open_one:
        objs[0]["solid"] = False
        objs[0]["naked_edges"] = 4
    for row in range(storeys):
        for col in range(8):
            x = 2 + col * 5.8
            z = (0.9 if row == 0 else ground + (row - 1) * ftf + 0.9)
            objs.append(obj("WISE::S4_openings", (x, -0.2, z, x + 1.6, 0.4, z + 1.8), role="opening", stage="S4_openings", name=f"win_{row}_{col}"))
    return {"doc": {"units": "Meters", "tolerance": 0.001}, "layers": [], "objects": objs}


def mill_spec(storeys=10):
    return {
        "project": "test mill",
        "workflow": "image-to-model",
        "units": "Meters",
        "parameters": {
            "footprint_w": {"value": 48.2, "basis": "measured", "from": "osm"},
            "footprint_d": {"value": 18.5, "basis": "measured", "from": "osm"},
            "storeys": {"value": storeys, "basis": "inferred", "range": [9, 11]},
            "floor_to_floor": {"value": 3.4, "basis": "inferred", "range": [3.0, 3.8]},
            "ground_floor": {"value": 4.2, "basis": "assumed", "range": [3.6, 5.0]},
            "parapet": {"value": 1.1, "basis": "assumed", "range": [0.9, 1.5]},
        },
        "stages": [
            {"id": "S0", "checks": [{"units": {"max_tolerance": 0.001}}]},
            {"id": "S1", "checks": [{"parameters": {}}]},
            {
                "id": "S2",
                "checks": [
                    {"envelope": {"where": {"stage": "S2_massing"}, "w": "$footprint_w", "d": "$footprint_d", "h": "=ground_floor + (storeys - 1) * floor_to_floor + parapet", "tol": 0.25}},
                    {"closed_solids": {"where": {"stage": "S2_massing"}}},
                    {"tagged": {"where": {"stage": "S2_massing"}}},
                ],
            },
            {
                "id": "S3",
                "checks": [
                    {"levels": {"where": {"role": "slab"}, "count": "$storeys", "first": 0.0, "tol": 0.05}},
                    {"supported": {"where": {"stage": "S3_floors"}, "tol": 0.3}},
                ],
            },
            {"id": "S4", "checks": [{"count": {"where": {"role": "opening"}, "min": 60}}, {"nurbs_only": {}}]},
        ],
        "gates": ["S1", "S2"],
    }


def moved(snapshot, layer_prefix, dz):
    s = copy.deepcopy(snapshot)
    for o in s["objects"]:
        if o["layer"].startswith(layer_prefix):
            b = o["bbox"]
            o["bbox"] = [b[0], b[1], b[2] + dz, b[3], b[4], b[5] + dz]
    return s
