# -*- coding: utf-8 -*-
"""S5_look: render materials by layer, glass, the sky as a render background, emissive trims and 18 real lights.
FIXED class: colours, roughness and light levels are written here and logged; nothing is generated.
Glass and backdrop live on their own layers so the S4 camera-match capture can hide them.
Lights are RhinoCommon Rhino.Geometry.Light objects added with doc.Lights.Add, carrying the same wise.* stage
tags as every other object, so k.Stage("S5_look") clears them on a rerun (wise_rhino.clear_stage includes lights)."""
from __future__ import print_function
import math
import os, sys
sys.path.insert(0, os.path.join(os.environ["WISE_PROJECT"], "build"))
import _kit as k  # noqa: E402
import Rhino  # noqa: E402
import scriptcontext as sc  # noqa: E402
import System  # noqa: E402
import System.Drawing  # noqa: E402

P = k.params()
W, H, C = P["room_w"], P["ceiling_h"], P["cam_x"]
doc = sc.doc

# name: (rgb 0-255, roughness, metallic, emission rgb or None, opacity)
LOOK = {
    "oak_floor":    ((132, 96, 66), 0.3, 0.0, None, 1.0),
    "plaster":      ((222, 214, 202), 0.9, 0.0, None, 1.0),
    "ceiling":      ((232, 226, 216), 0.95, 0.0, None, 1.0),
    "walnut":       ((84, 56, 38), 0.4, 0.0, None, 1.0),
    "bronze":       ((70, 58, 46), 0.35, 0.8, None, 1.0),
    "linen_sheer":  ((238, 232, 220), 0.8, 0.0, None, 0.7),
    "boucle":       ((214, 204, 188), 0.95, 0.0, None, 1.0),
    "jute":         ((170, 150, 120), 1.0, 0.0, None, 1.0),
    "column":       ((228, 222, 212), 0.85, 0.0, None, 1.0),
    "art":          ((60, 58, 54), 0.7, 0.0, None, 1.0),
    "glass":        ((210, 225, 230), 0.02, 0.0, None, 0.12),
    "warm_light":   ((255, 200, 140), 0.5, 0.0, (255, 196, 128), 1.0),
    "foliage":      ((70, 88, 56), 0.7, 0.0, None, 1.0),
    "opal":         ((250, 244, 232), 0.6, 0.0, (255, 220, 170), 0.5),   # translucent so the lamp inside lights the room
    "dusk_sky":     ((180, 191, 204), 1.0, 0.0, (180, 191, 204), 1.0),
    # rev 7, DETAIL_SCHEDULE.md finishes
    "walnut_joinery":  ((110, 78, 54), 0.45, 0.0, None, 1.0),
    "joint_dark":      ((20, 17, 15), 0.9, 0.0, None, 1.0),
    "smoked_oak":      ((100, 72, 52), 0.30, 0.0, None, 1.0),
    "plaster_ceiling": ((230, 222, 210), 0.9, 0.0, None, 1.0),
    "stone":           ((176, 166, 150), 0.5, 0.0, None, 1.0),
    "bronze_dark":     ((52, 46, 40), 0.35, 1.0, None, 1.0),
    "led_opal":        ((250, 244, 232), 0.5, 0.0, (153, 108, 66), 1.0),    # 2700 K at 60%
    "led_opal_bright": ((250, 244, 232), 0.5, 0.0, (255, 180, 110), 1.0),   # 2700 K, M06 brightest strips
    # rev 8
    "lens_clip":       ((255, 240, 220), 0.5, 0.0, (255, 230, 190), 1.0),   # downlight lenses and pendant strip: clip
    "art_frame":       ((40, 34, 30), 0.5, 0.0, None, 1.0),
    "art_canvas_L":    ((225, 218, 205), 0.85, 0.0, None, 1.0),             # + textures/art_left.png if present
    "art_canvas_R":    ((225, 218, 205), 0.85, 0.0, None, 1.0),             # + textures/art_right.png if present
    "art_charcoal":    ((50, 48, 46), 0.85, 0.0, None, 1.0),
    # rev 9: M13 exterior white render. The sky no longer lights anything (render background), so the canopy gets a
    # faint glow of its own to read as the pale band in E1; its light falls outside and onto the floor by the glass.
    "render_white":    ((225, 224, 220), 0.85, 0.0, (150, 150, 147), 1.0),
}
TEXTURES = {"art_canvas_L": "art_left.png", "art_canvas_R": "art_right.png"}   # in <project>/textures
TEX_DIR = os.path.join(os.environ["WISE_PROJECT"], "textures")
BY_LAYER = {
    "WISE::S1_shell::floor": "joint_dark", "WISE::S1_shell::floor_boards": "smoked_oak",
    "WISE::S1_shell::walls": "plaster", "WISE::S1_shell::front": "plaster",
    "WISE::S1_shell::ceiling": "plaster_ceiling", "WISE::S2_joinery::glazing": "bronze_dark", "WISE::S2_joinery::soft": "linen_sheer",
    "WISE::S2_joinery::structure": "column", "WISE::S2_joinery::panelling": "walnut_joinery",
    "WISE::S2_joinery::shelving": "walnut_joinery", "WISE::S2_joinery::joints": "joint_dark",
    "WISE::S2_joinery::stone": "stone", "WISE::S2_joinery::led": "led_opal", "WISE::S2_joinery::led_bright": "led_opal_bright",
    "WISE::S2_joinery::pocket": "joint_dark", "WISE::S5_look::baffles": "joint_dark",
    "WISE::S2_joinery::art": "art", "WISE::S2_joinery::lighting": "warm_light", "WISE::S3_furniture::rug": "jute",
    "WISE::S3_furniture::seating": "boucle", "WISE::S3_furniture::tables": "walnut",
    "WISE::S3_furniture::lighting": "opal", "WISE::S3_furniture::planting": "foliage",
    "WISE::S5_look::glass": "glass", "WISE::S5_look::lights": "lens_clip", "WISE::S5_look::backdrop": "dusk_sky",
    "WISE::S5_look::pendant_strip": "lens_clip", "WISE::S2_joinery::suspension": "bronze_dark",
    "WISE::S2_joinery::art_frame": "art_frame", "WISE::S2_joinery::art_canvas_L": "art_canvas_L",
    "WISE::S2_joinery::art_canvas_R": "art_canvas_R", "WISE::S2_joinery::art_charcoal": "art_charcoal",
    "WISE::S2_joinery::exterior": "render_white",
}


def c4(rgb):
    return Rhino.Display.Color4f(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0, 1.0)


_RM = {}          # one render material per LOOK name per run, shared by every layer that uses it
_TEXTURED = {}


def purge_stale():
    """Remove our own WISE_ materials once, at the start (S6 keeps its WISE_S6_ ones)."""
    gone = 0
    for rm in [r for r in doc.RenderMaterials if (r.Name or "").startswith("WISE_") and not (r.Name or "").startswith("WISE_S6_")]:
        try:
            if doc.RenderMaterials.Remove(rm):
                gone += 1
        except Exception:
            pass
    return gone


def render_material(name):
    if name in _RM:
        return _RM[name]
    rgb, rough, metal, emit, opacity = LOOK[name]
    m = Rhino.DocObjects.Material()
    m.Name = "WISE_" + name
    m.DiffuseColor = System.Drawing.Color.FromArgb(int(rgb[0]), int(rgb[1]), int(rgb[2]))
    tex = os.path.join(TEX_DIR, TEXTURES[name]) if name in TEXTURES else None
    tex = tex if tex and os.path.exists(tex) else None
    if tex:
        try:
            m.SetBitmapTexture(tex)
        except Exception:
            pass
    m.ToPhysicallyBased()
    pb = m.PhysicallyBased
    pb.BaseColor = c4(rgb)
    pb.Roughness = rough
    pb.Metallic = metal
    if emit:
        pb.Emission = c4(emit)
    if opacity < 1.0:
        pb.Opacity = opacity
    if tex:
        try:
            tx = Rhino.DocObjects.Texture()
            tx.FileName = tex
            pb.SetTexture(tx, Rhino.DocObjects.TextureType.PBR_BaseColor)
            _TEXTURED[name] = tex
        except Exception as e:
            _TEXTURED[name] = "texture not set: %s" % e
    rm = Rhino.Render.RenderMaterial.FromMaterial(m, doc)
    rm.Name = "WISE_" + name
    doc.RenderMaterials.Add(rm)
    _RM[name] = rm
    return rm


s = k.Stage("S5_look")
stale = purge_stale()
# Glass across the curtain wall (floor track top 0.02 to the head underside, glazing_h - 0.05)
s.add(k.box(0.0, 8.955, 0.02, W, 8.965, P["glazing_h"] - 0.05), "glass", "glass", "assumed", "curtain wall", "glass", (200, 220, 230))
# The sky. Rev 8: the emissive backdrop box lit the room through the glass. Its light, travelling up into the
# room, washed the ceiling and curtains evenly and cast the column's shadow along the ceiling (the "downstand"
# band in render_hero/render_dining). Now the sky is the render background colour with skylight off, so it
# shows through the glass but lights nothing. SKY_MODE = "backdrop" restores the old emissive box.
SKY_MODE = "background"
SKY_RGB = (180, 191, 204)
sky = {"mode": SKY_MODE}
if SKY_MODE == "backdrop":
    s.add(k.box(-12.0, 22.0, -6.0, W + 12.0, 22.2, 14.0), "backdrop", "backdrop", "assumed", "dusk sky, no city modelled", "backdrop", SKY_RGB)
else:
    col = System.Drawing.Color.FromArgb(SKY_RGB[0], SKY_RGB[1], SKY_RGB[2])
    try:
        rs = doc.RenderSettings
        rs.BackgroundStyle = Rhino.Display.BackgroundStyle.SolidColor
        rs.BackgroundColorTop = col
        rs.BackgroundColorBottom = col
        doc.RenderSettings = rs
        sky["background"] = "solid colour set"
    except Exception as e:
        sky["background"] = "FAILED: %s" % e
    sky["skylight"] = "not changed"
    try:
        rs = doc.RenderSettings
        rs.Skylight.Enabled = False
        doc.RenderSettings = rs
        sky["skylight"] = "off (RenderSettings.Skylight)"
    except Exception:
        try:
            doc.Lights.Skylight.Enabled = False
            sky["skylight"] = "off (Lights.Skylight)"
        except Exception as e:
            sky["skylight"] = "FAILED: %s" % e

# ---- Lights. Strengths are relative (one downlight = 1.0), all scaled by BASE. Tune BASE first.
BASE = 0.2   # tuned on hero_v2 -> v3 (2.0 burnt the frame out); keep when the look script is rewritten
LIGHT_LEVELS = {"downlight": 4.0, "washer": 2.5, "pendant": 2.0, "globe": 1.2, "fill": 0.0}   # rev 8: dusk, fill off
KELVIN = {"2700K": (255, 205, 160), "2400K": (255, 190, 140), "3000K": (255, 215, 175)}   # softened, see hero_v2
DOWN = (0.0, 0.0, -1.0)
T15 = (math.sin(math.radians(15)), math.cos(math.radians(15)))   # washer tilt towards the wall
DOWN_XY = [(x, y) for x in (3.85, 5.30) for y in (4.0, 5.9, 8.0)] + [(x, y) for x in (7.20, 8.70) for y in (4.6, 6.4)]
WASH = [(0.5, 6.5, -1), (0.5, 7.8, -1), (W - 0.5, 7.0, 1), (W - 0.5, 8.2, 1)]   # (x, y, side: -1 aims at x 0, +1 at x W)
# Fill: 3.0 x 1.0 m rectangle behind the camera, horizontal and facing UP at the ceiling (a bounce), so its
# emitting side can never reflect in the glass. Rhino rectangular light: Location is a corner, Length x Width
# gives the facing direction.
FILL_C, FILL_L, FILL_W = (C, -1.5, 2.63), 3.0, 1.0   # 0.27 m below the ceiling
FDIR = (0.0, 0.0, 1.0)
FLEN = (FILL_L, 0.0, 0.0)
FWID = (0.0, FILL_W, 0.0)                            # FLEN x FWID = +z = FDIR
FCORNER = tuple(FILL_C[i] - FLEN[i] / 2.0 - FWID[i] / 2.0 for i in range(3))

# (name, kind, style, location, direction, kelvin, spot half-angle rad, hotspot, length, width, source)
LIGHTS = []
for i, (x, y) in enumerate(DOWN_XY):
    LIGHTS.append(("downlight_%02d" % i, "downlight", "spot", (x, y, 2.85), DOWN, "2700K", 0.39, 0.5, None, None, "E1 downlight"))
for i, (x, y, side) in enumerate(WASH):
    LIGHTS.append(("washer_%d" % i, "washer", "spot", (x, y, 2.85), (side * T15[0], 0.0, -T15[1]), "2700K",
                   math.radians(14.0), 0.5, None, None, "wall-washer, 28 deg cone, 15 deg to the wall"))
for i, y in enumerate((4.9, 5.6, 6.3)):
    LIGHTS.append(("pendant_%d" % i, "pendant", "point", (7.95, y, 1.57), None, "2700K", None, None, None, None, "under the pendant bar"))
LIGHTS.append(("globe", "globe", "point", (2.10, 8.40, 0.95), None, "2400K", None, None, None, None, "globe lamp centre, side table 0.70"))
LIGHTS.append(("fill", "fill", "rect", FCORNER, FDIR, "3000K", None, None, FLEN, FWID, "fill behind the camera"))
LIGHTS = [lt for lt in LIGHTS if LIGHT_LEVELS[lt[1]] > 0]   # a level of 0 removes the light (the fill, rev 8)

# Flush trimless trims, one per downlight and per washer: a dark baffle ring 75 mm across with a 38 mm emissive
# lens in it, both between z H - 0.002 and H (2.898-2.900). Nothing else below the ceiling plane.
TRIM_R, LENS_R, TRIM_T = 0.0375, 0.019, 0.002


def baffle_ring(x, y):
    ring = k.cyl(x, y, H - TRIM_T, TRIM_R, TRIM_T)
    cut = k.cyl(x, y, H - TRIM_T - 0.001, LENS_R, TRIM_T + 0.002)      # runs out both faces: no coincident faces
    out = k.G.Brep.CreateBooleanDifference(ring, cut, k.TOL)
    if out and len(out) == 1 and out[0].IsSolid:
        return out[0]
    return k.cyl(x, y, H - TRIM_T / 2.0, TRIM_R, TRIM_T / 2.0)         # fallback: dark disc above a proud lens


# Warm emissive strip along the underside of the S6 pendant bar (bar lowest point z 1.60), 1.80 x 0.04 m
s.add(k.box(7.93, 4.70, 1.597, 7.97, 6.50, 1.600), "pendant_strip", "light", "assumed", "emissive strip under the pendant bar",
      "pendant_strip", (255, 230, 190))

n = 0
for name, kind, style, loc, d, kel, sa, hs, ln, wd, src in LIGHTS:
    if kind in ("downlight", "washer"):
        s.add(baffle_ring(loc[0], loc[1]), name + "_baffle", "light", "assumed", "trimless 75 mm, dark baffle", "baffles", (20, 17, 15))
        s.add(k.cyl(loc[0], loc[1], H - TRIM_T, LENS_R, TRIM_T), name + "_lens", "light", "inferred", src + ", 38 mm lens", "lights", (255, 220, 170))
        n += 1

STYLE = {"spot": Rhino.Geometry.LightStyle.WorldSpot, "point": Rhino.Geometry.LightStyle.WorldPoint,
         "rect": Rhino.Geometry.LightStyle.WorldRectangular}
LGT_LAYER = k.w.stage_layer("S5_look", "light_sources", (255, 200, 140))


def V(t):
    return Rhino.Geometry.Vector3d(float(t[0]), float(t[1]), float(t[2]))


nl = 0
for name, kind, style, loc, d, kel, sa, hs, ln, wd, src in LIGHTS:
    lt = Rhino.Geometry.Light()
    lt.LightStyle = STYLE[style]
    lt.Name = name
    lt.IsEnabled = True
    lt.Location = Rhino.Geometry.Point3d(float(loc[0]), float(loc[1]), float(loc[2]))
    if d is not None:
        lt.Direction = V(d)
    if style == "spot":
        lt.SpotAngleRadians = float(sa)
        lt.HotSpot = float(hs)
    if style == "rect":
        lt.Length = V(ln)
        lt.Width = V(wd)
    rgb = KELVIN[kel]
    lt.Diffuse = System.Drawing.Color.FromArgb(int(rgb[0]), int(rgb[1]), int(rgb[2]))
    lt.Intensity = float(BASE * LIGHT_LEVELS[kind])
    attrs = Rhino.DocObjects.ObjectAttributes()
    attrs.LayerIndex = LGT_LAYER
    attrs.Name = name
    attrs.SetUserString(k.w.STAGE_KEY, "S5_look")
    attrs.SetUserString(k.w.ROLE_KEY, "light")
    attrs.SetUserString(k.w.BASIS_KEY, "assumed")
    attrs.SetUserString(k.w.SOURCE_KEY, src)
    attrs.SetUserString("wise.level", str(LIGHT_LEVELS[kind]))
    if doc.Lights.Add(lt, attrs) < 0:
        raise RuntimeError("Could not add light " + name)
    nl += 1
done = []
for path in sorted(BY_LAYER):
    idx = doc.Layers.FindByFullPath(path, -1)
    if idx < 0:
        continue
    layer = doc.Layers[idx]
    layer.RenderMaterial = render_material(BY_LAYER[path])
    try:
        layer.CommitChanges()
    except Exception:
        pass
    done.append(path)
# Prove the assignment: read every layer's material back after all of them are set
final = {}
for path in done:
    rm = doc.Layers[doc.Layers.FindByFullPath(path, -1)].RenderMaterial
    final[path] = rm.Name if rm is not None else None
    print("layer material: %-36s -> %s%s" % (path, final[path], "" if final[path] == "WISE_" + BY_LAYER[path] else "   MISMATCH"))
# Evening: no sun, no skylight. Only the lights, the emissive trims, strips and LEDs light the scene.
try:
    doc.Lights.Sun.Enabled = False
except Exception:
    pass
doc.Views.Redraw()
s.done(materials=len(_RM), layers=len(done), stale_removed=stale, mismatches=[p for p in done if final[p] != "WISE_" + BY_LAYER[p]],
       textures=_TEXTURED, sky=sky, trims=n, lights=nl, base=BASE, levels=LIGHT_LEVELS, note="FIXED look: PBR colours, art textures")
