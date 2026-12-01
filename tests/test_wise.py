import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from fixtures import mill, mill_spec, moved, obj  # noqa: E402
from wise import checks, compare, ledger, report, scale  # noqa: E402
from wise import spec as specmod  # noqa: E402


class SpecTests(unittest.TestCase):
    def test_templates_are_valid(self):
        import yaml

        for p in (ROOT / "templates").glob("*.spec.yaml"):
            problems = specmod.validate(yaml.safe_load(p.read_text()))
            self.assertEqual(problems, [], p.name)

    def test_guess_without_range_is_rejected(self):
        s = mill_spec()
        s["parameters"]["storeys"].pop("range")
        self.assertTrue(any("range" in p for p in specmod.validate(s)))

    def test_measured_needs_a_source(self):
        s = mill_spec()
        s["parameters"]["footprint_w"].pop("from")
        self.assertTrue(any("measured" in p for p in specmod.validate(s)))

    def test_stage_without_checks_is_rejected(self):
        s = mill_spec()
        s["stages"].append({"id": "S9"})
        self.assertTrue(any("no checks" in p for p in specmod.validate(s)))

    def test_expressions_resolve(self):
        s = mill_spec()
        self.assertAlmostEqual(specmod.resolve("=ground_floor + (storeys - 1) * floor_to_floor + parapet", s), 4.2 + 9 * 3.4 + 1.1)
        self.assertEqual(specmod.resolve("$storeys", s), 10)


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.spec = mill_spec()

    def stage(self, sid, snap, **kw):
        return checks.run_stage(self.spec, sid, snap, **kw)

    def test_good_mill_passes_every_stage(self):
        snap = mill()
        for sid in ("S0", "S1", "S2", "S3", "S4"):
            self.assertEqual(self.stage(sid, snap)["verdict"], "PASS", sid)

    def test_wrong_storey_count_fails_envelope_and_levels(self):
        snap = mill(storeys=9)
        self.assertEqual(self.stage("S2", snap)["verdict"], "FAIL")
        self.assertEqual(self.stage("S3", snap)["verdict"], "FAIL")

    def test_floating_object_is_caught(self):
        r = self.stage("S3", mill(float_one=True))
        sup = next(x for x in r["results"] if x["check"] == "supported")
        self.assertEqual(sup["status"], "FAIL")
        self.assertEqual(sup["offenders"][0]["name"], "floating_column")

    def test_open_solid_is_caught(self):
        r = self.stage("S2", mill(open_one=True))
        self.assertEqual(r["verdict"], "FAIL")

    def test_wrong_units_fail(self):
        snap = mill()
        snap["doc"]["units"] = "Millimeters"
        self.assertEqual(self.stage("S0", snap)["verdict"], "FAIL")

    def test_unknown_parameter_blocks_gate(self):
        self.spec["parameters"]["roof_plant"] = {"basis": "unknown"}
        r = self.stage("S1", mill())
        self.assertEqual(r["verdict"], "INCONCLUSIVE")

    def test_mesh_outside_reference_layer_fails(self):
        snap = mill()
        snap["objects"].append(obj("WISE::S4_openings", (0, 0, 0, 1, 1, 1), type_="mesh", role="opening", stage="S4_openings"))
        self.assertEqual(self.stage("S4", snap)["verdict"], "FAIL")
        snap["objects"][-1]["layer"] = "WISE::REF_scan"
        self.assertEqual(self.stage("S4", snap)["verdict"], "PASS")

    def test_untagged_object_fails(self):
        snap = mill()
        snap["objects"][0]["user"].pop("wise.basis")
        self.assertEqual(self.stage("S2", snap)["verdict"], "FAIL")

    def test_every_result_says_what_it_does_not_test(self):
        r = self.stage("S2", mill())
        self.assertTrue(r["not_tested"])

    def test_change_budget(self):
        before = mill()
        after = moved(before, "WISE::S2", 0.5)
        res = checks.run_check("change_budget", after, {"allowed_layers": ["WISE::S4*"]}, self.spec, previous=before)
        self.assertEqual(res.status, "FAIL")
        res = checks.run_check("change_budget", after, {"allowed_layers": ["WISE::S2*"]}, self.spec, previous=before)
        self.assertEqual(res.status, "PASS")

    def test_invariants_keep_the_outline(self):
        base = mill()
        taller = mill(storeys=11)
        res = checks.run_check("invariants", taller, {"keep": ["w", "d", "h"], "tol": 0.05}, self.spec, baseline=base)
        self.assertEqual(res.status, "FAIL")
        res = checks.run_check("invariants", mill(), {"keep": ["w", "d", "h"], "tol": 0.05}, self.spec, baseline=base)
        self.assertEqual(res.status, "PASS")

    def test_clashes_box_against_box(self):
        snap = {"doc": {}, "objects": [obj("WISE::M", (0, 0, 0, 2, 2, 2), name="duct"), obj("WISE::M", (1, 1, 1, 3, 3, 3), name="beam"), obj("WISE::M", (5, 5, 5, 6, 6, 6), name="pipe")]}
        res = checks.run_check("clashes", snap, {}, self.spec)
        self.assertEqual(res.status, "FAIL")
        self.assertEqual(len(res.offenders), 1)

    def test_area_against_target(self):
        snap = mill()
        per = (48.2 - 0.6) * (18.5 - 0.6)
        res = checks.run_check("area", snap, {"where": {"role": "slab"}, "target": per * 10, "tol_pct": 1}, self.spec)
        self.assertEqual(res.status, "PASS")
        res = checks.run_check("area", snap, {"where": {"role": "slab"}, "target": per * 12, "tol_pct": 1}, self.spec)
        self.assertEqual(res.status, "FAIL")

    def test_deviation(self):
        snap = mill()
        snap["deviation"] = [{"reference": "m", "mean": 0.01, "max": 0.05}]
        self.assertEqual(checks.run_check("deviation", snap, {"max": 0.08, "mean": 0.02}, self.spec).status, "PASS")
        snap["deviation"].append({"reference": "n", "mean": 0.04, "max": 0.3})
        self.assertEqual(checks.run_check("deviation", snap, {"max": 0.08, "mean": 0.02}, self.spec).status, "FAIL")

    def test_unknown_check_is_inconclusive_not_pass(self):
        self.assertEqual(checks.run_check("vibes", mill(), {}, self.spec).status, "INCONCLUSIVE")


class ScaleTests(unittest.TestCase):
    def test_two_agreeing_references_pass(self):
        res = scale.combine([
            {"name": "tape north", "model_length": 1.0, "real_length": 5.14},
            {"name": "tape east", "model_length": 0.849, "real_length": 4.36},
        ])
        self.assertEqual(res["verdict"], "PASS")
        self.assertAlmostEqual(res["factor"], 5.14, delta=0.05)

    def test_outlier_is_rejected_with_reason(self):
        res = scale.combine([
            {"name": "a", "model_length": 1.0, "real_length": 5.14},
            {"name": "b", "model_length": 1.0, "real_length": 5.13},
            {"name": "c", "model_length": 1.0, "real_length": 5.16},
            {"name": "bad", "model_length": 1.0, "real_length": 6.0},
        ])
        self.assertEqual(res["verdict"], "PASS")
        self.assertEqual([r["name"] for r in res["rejected"]], ["bad"])
        self.assertIn("median", res["rejected"][0]["why"])

    def test_one_reference_is_not_enough(self):
        res = scale.combine([{"name": "a", "model_length": 1.0, "real_length": 5.14}])
        self.assertEqual(res["verdict"], "INCONCLUSIVE")

    def test_known_sizes(self):
        res = scale.combine([
            {"name": "bricks", "model_length": 0.35, "known": "victorian_brick_course", "count": 21},
            {"name": "door", "model_length": 0.35, "known": "external_door_height"},
        ])
        self.assertIn(res["verdict"], ("PASS", "FAIL"))
        self.assertIsNotNone(res["factor"])


class CompareTests(unittest.TestCase):
    def _img(self, path, box, transparent=True):
        mode = "RGBA" if transparent else "RGB"
        bg = (0, 0, 0, 0) if transparent else (255, 255, 255)
        im = Image.new(mode, (400, 300), bg)
        ImageDraw.Draw(im).rectangle(box, fill=(80, 80, 80, 255) if transparent else (80, 80, 80))
        im.save(path)

    def test_same_outline_scores_high_and_offset_scores_low(self):
        d = Path(tempfile.mkdtemp())
        self._img(d / "ref.png", (100, 50, 300, 250), transparent=False)
        self._img(d / "same.png", (100, 50, 300, 250))
        self._img(d / "off.png", (160, 120, 360, 300))
        good = compare.compare_images(d / "ref.png", d / "same.png")
        bad = compare.compare_images(d / "ref.png", d / "off.png")
        self.assertGreater(good["iou"], 0.95)
        self.assertLess(bad["iou"], 0.6)
        out = compare.overlay(d / "ref.png", d / "off.png", d / "overlay.png")
        self.assertTrue(out.exists())


class LedgerReportTests(unittest.TestCase):
    def test_ledger_and_report(self):
        proj = Path(tempfile.mkdtemp())
        ledger.add(proj, "start", "test run")
        ledger.add(proj, "assumption", "ground floor 4.2 m", stage="S1", basis="assumed")
        spec = mill_spec()
        spec["limits"] = ["Study model, not a survey."]
        reps = [checks.run_stage(spec, sid, mill()) for sid in ("S2", "S3")]
        for r in reps:
            ledger.record_stage(proj, r)
        ledger.add(proj, "approval", "Massing approved by Gideon", stage="S2")
        md = report.build(proj, spec, reps)
        self.assertIn("What it can't do", md)
        self.assertIn("Study model", md)
        self.assertIn("Massing approved", md)
        tsv = ledger.to_tsv(proj)
        self.assertGreater(len(tsv.splitlines()), 5)

    def test_tsv_blocks_formula_injection(self):
        proj = Path(tempfile.mkdtemp())
        ledger.add(proj, "note", "=HYPERLINK(\"x\")")
        self.assertIn("'=HYPERLINK", ledger.to_tsv(proj))


class CliTests(unittest.TestCase):
    def test_check_exit_codes(self):
        from wise.cli import main

        d = Path(tempfile.mkdtemp())
        (d / "spec.json").write_text(json.dumps(mill_spec()))
        (d / "good.json").write_text(json.dumps(mill()))
        (d / "bad.json").write_text(json.dumps(mill(storeys=9)))
        self.assertEqual(main(["check", str(d / "spec.json"), "S2", str(d / "good.json"), "--project", str(d)]), 0)
        self.assertEqual(main(["check", str(d / "spec.json"), "S2", str(d / "bad.json")]), 2)
        self.assertTrue((d / ".wise" / "stages" / "S2.json").exists())


class ProvenanceTests(unittest.TestCase):
    def test_parse_underscore_midjourney_name(self):
        from wise import provenance

        r = provenance.parse_midjourney_filename("0609__--chaos_50_--ar_169_--stylize_500_--hd_--v_8.2_49cab408-c1d4-4552-9318-bc7dcb69055c_0.png")
        self.assertEqual(r["params"]["ar"], "16:9")
        self.assertEqual(r["params"]["chaos"], 50)
        self.assertEqual(r["params"]["v"], 8.2)
        self.assertTrue(r["params"]["hd"])
        self.assertEqual(r["job_id"], "49cab408-c1d4-4552-9318-bc7dcb69055c")
        self.assertEqual(r["grid_index"], 0)
        self.assertEqual(r["determinism"], "free")

    def test_parse_plain_name_and_seed(self):
        from wise import provenance

        r = provenance.parse_midjourney_filename("GMID_A_high-end_model_apartment_living-dining_49cab408-c1d4-4552-9318-bc7dcb69055c_2.png")
        self.assertEqual(r["user"], "GMID")
        self.assertIn("apartment", r["prompt_fragment"])
        self.assertEqual(r["grid_index"], 2)
        s = provenance.parse_midjourney_filename("x_--seed_1234_--raw_--v_8.2_49cab408-c1d4-4552-9318-bc7dcb69055c_0.png")
        self.assertEqual(s["determinism"], "seeded")
        self.assertEqual(s["params"]["seed"], 1234)

    def test_sidecar_and_ledger(self):
        from wise import provenance

        d = Path(tempfile.mkdtemp())
        img = d / "hero.png"
        img.write_bytes(b"png")
        out = provenance.write_sidecar(img, {"tool": "higgsfield", "model": "tripo", "seed": 7, "kind": "mesh"}, d)
        rec = json.loads(out.read_text())
        self.assertEqual(rec["determinism"], "seeded")
        self.assertEqual(len(rec["sha256"]), 64)
        self.assertTrue(any("tripo" in r["statement"] for r in ledger.read(d)))


class AssetTests(unittest.TestCase):
    def test_polyhaven_picks_directx_normal(self):
        from wise import assets

        fake = {
            "Diffuse": {"2k": {"jpg": {"url": "u/diff.jpg", "md5": "a"}}},
            "nor_gl": {"2k": {"jpg": {"url": "u/gl.jpg"}}},
            "nor_dx": {"2k": {"jpg": {"url": "u/dx.jpg"}}},
            "Rough": {"2k": {"jpg": {"url": "u/rough.jpg"}}},
        }
        dx = assets.polyhaven_files("oak", normal="dx", _get=lambda url: fake)
        gl = assets.polyhaven_files("oak", normal="gl", _get=lambda url: fake)
        self.assertEqual(dx["normal"]["convention"], "directx")
        self.assertEqual(gl["normal"]["convention"], "opengl")
        self.assertEqual(dx["albedo"]["url"], "u/diff.jpg")

    def test_search_reports_errors_per_source(self):
        from wise import assets

        def boom(*a, **k):
            raise OSError("blocked")

        r = assets.search("oak", sources=("polyhaven", "ambientcg"), _get=boom)
        self.assertEqual(set(r["errors"]), {"polyhaven", "ambientcg"})
        self.assertEqual(r["results"], [])

    def test_map_slots_and_uv(self):
        from wise import assets

        slots = assets.map_slots(["Wood049_2K-JPG_Color.jpg", "Wood049_2K-JPG_NormalDX.jpg", "Wood049_2K-JPG_NormalGL.jpg", "Wood049_2K-JPG_Roughness.jpg"])
        self.assertTrue(slots["albedo"].endswith("Color.jpg"))
        self.assertTrue(slots["normal"].endswith("NormalDX.jpg"))
        self.assertTrue(slots["roughness"].endswith("Roughness.jpg"))
        self.assertAlmostEqual(assets.uv_repeat(1.2, "Millimeters"), 1200.0)


class TextureCheckTests(unittest.TestCase):
    def test_textures(self):
        ok = {"materials": [{"name": "oak", "diffuse": [255, 255, 255], "textures": [{"path": "C:/proj/assets/oak.jpg", "exists": True}]}]}
        bad = {"materials": [{"name": "oak", "diffuse": [90, 60, 40], "textures": [{"path": "D:/other/oak.jpg", "exists": False}]}]}
        self.assertEqual(checks.check_textures(ok, {}, {}).status, "PASS")
        r = checks.check_textures(bad, {}, {})
        self.assertEqual(r.status, "FAIL")
        self.assertEqual(r.measured["missing"], 1)
        self.assertEqual(r.measured["dark_base"], 1)
        self.assertEqual(checks.check_textures({}, {}, {}).status, "INCONCLUSIVE")


class ClearanceTests(unittest.TestCase):
    def test_route_between_groups(self):
        snap = {"objects": [
            obj("WISE::S3", (0, 0, 0, 1, 1, 0.8), role="sofa", name="sofa"),
            obj("WISE::S3", (1.5, 0, 0, 2.0, 0.5, 0.9), role="chair", name="chair_1"),
            obj("WISE::S3", (2.5, 0, 0, 3.0, 0.5, 0.9), role="chair", name="chair_2"),
        ]}
        r = checks.check_clearance(snap, {"a": {"role": "sofa"}, "b": {"role": "chair"}, "min": 0.9}, {})
        self.assertEqual(r.status, "FAIL")
        self.assertEqual(r.measured["smallest_gap"], 0.5)
        self.assertEqual(r.offenders[0]["b"], "chair_1")
        ok = checks.check_clearance(snap, {"a": {"role": "sofa"}, "b": {"role": "chair"}, "min": 0.4}, {})
        self.assertEqual(ok.status, "PASS")
        skip = checks.check_clearance(snap, {"a": {"role": "sofa"}, "b": {"role": "chair"}, "min": 0.9, "allow": ["chair_1"]}, {})
        self.assertEqual(skip.status, "PASS")
        snap["objects"].append(obj("WISE::S3", (1.2, 0, 1.2, 1.4, 0.4, 2.0), role="plant", name="frond"))
        over = checks.check_clearance(snap, {"a": {"role": "sofa"}, "b": {"role": "plant"}, "min": 0.9, "max_z0": 1.0}, {})
        self.assertEqual(over.status, "INCONCLUSIVE")  # an overhead frond is not an obstruction


class LessonTests(unittest.TestCase):
    def test_add_and_review_groups_feedback_first(self):
        from wise import lessons

        d = Path(tempfile.mkdtemp())
        lessons.add(d, "clearance ignored fronds", "fix", "check:clearance")
        lessons.add(d, "clearance missed the palm", "gap", "check:clearance")
        lessons.add(d, "room too tight", "feedback", "skill:scale-from-evidence", source="Gideon")
        md = lessons.review([d], d / "LESSONS.md")
        self.assertLess(md.index("scale-from-evidence"), md.index("check:clearance"))
        self.assertIn("1 from the person", md)
        self.assertTrue((d / "LESSONS.md").exists())
        with self.assertRaises(ValueError):
            lessons.add(d, "x", "opinion")


class SetupTests(unittest.TestCase):
    def test_doctor_and_setup(self):
        import contextlib
        import io

        from wise import cli

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["doctor"])
        self.assertIn("server/wise_server.py", buf.getvalue())
        self.assertEqual(code, 0)
        self.assertIn("mcpServers", cli.setup_text("claude-desktop"))
        self.assertIn("claude mcp add wisestack", cli.setup_text("claude-code"))

    def test_init_interior_template(self):
        from wise import cli

        d = Path(tempfile.mkdtemp()) / "room"
        self.assertEqual(cli.main(["init", str(d), "--workflow", "interior-from-image"]), 0)
        self.assertTrue((d / "wise.spec.yaml").exists())


if __name__ == "__main__":
    unittest.main()
