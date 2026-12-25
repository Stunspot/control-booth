from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


SKILL = Path(__file__).resolve().parents[2]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))

from build_utm import build
from calculate_metrics import calculate
from lint_content import lint
from recordlib import load_record, validate_record


class SignalhouseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.template = SKILL / "assets" / "creator-workspace.template" / "creator-record.yaml"
        self.example = SKILL / "examples" / "first-value" / "creator-workspace" / "creator-record.yaml"

    def test_all_json_resources_parse(self) -> None:
        for path in SKILL.rglob("*.json"):
            with self.subTest(path=path):
                json.loads(path.read_text(encoding="utf-8"))

    def test_json_compatible_yaml_records_parse(self) -> None:
        load_record(self.template)
        load_record(self.example)

    def test_template_validates(self) -> None:
        self.assertEqual(validate_record(load_record(self.template), self.template.parent), [])

    def test_first_value_validates(self) -> None:
        self.assertEqual(validate_record(load_record(self.example), self.example.parent), [])

    def test_first_value_has_complete_proof_shape(self) -> None:
        record = load_record(self.example)
        self.assertEqual(len(record["strategy"]["pillars"]), 3)
        self.assertTrue(record["strategy"]["signature_archetype"])
        self.assertEqual(len(record["content_items"]), 3)
        self.assertTrue(record["participation"]["bridge"])
        self.assertTrue(record["strategy"]["diagnostic"])

    def test_stale_assumption_is_preserved(self) -> None:
        record = load_record(self.example)
        self.assertIn("stale", {item["status"] for item in record["platform"]["assumptions"]})

    def test_weak_testimonial_not_promoted_to_content(self) -> None:
        record = load_record(self.example)
        self.assertTrue(any("testimonial" in item["claim"].lower() for item in record["learnings"]))
        self.assertTrue(any(item["status"] == "unclear" for item in record["governance"]["rights"] if item["item"] == "direct-message testimonial"))

    def test_human_only_status_requires_approval(self) -> None:
        record = load_record(self.template)
        record["content_items"] = [{
            "id": "x", "status": "approved", "lineage": [], "channel": "web",
            "currentness": "unknown", "rights_status": "clear",
            "disclosure_status": "not_applicable", "human_approval": False,
        }]
        self.assertTrue(any("human_approval" in error for error in validate_record(record)))

    def test_calendar_collision_detected(self) -> None:
        record = load_record(self.template)
        base = {"status": "scheduled", "lineage": [], "channel": "web", "currentness": "unknown", "rights_status": "clear", "disclosure_status": "not_applicable", "human_approval": True, "scheduled_for": "2026-08-01T10:00:00Z"}
        record["content_items"] = [dict(base, id="a"), dict(base, id="b")]
        self.assertTrue(any("calendar collision" in error for error in validate_record(record)))

    def test_artifact_escape_detected(self) -> None:
        record = load_record(self.template)
        record["content_items"] = [{"id": "x", "status": "drafted", "lineage": [], "channel": "web", "currentness": "unknown", "rights_status": "clear", "disclosure_status": "not_applicable", "human_approval": False, "artifact": "../escape.md"}]
        self.assertTrue(any("escapes workspace" in error for error in validate_record(record, self.template.parent)))

    def test_linter_flags_known_hazards(self) -> None:
        findings = lint("# Guide: Change everything\nLet's dive in — this is a game-changer.")
        codes = {item["code"] for item in findings}
        self.assertTrue({"colon_title", "ai_scene_setter", "em_dash", "inflated_cliche"}.issubset(codes))

    def test_linter_does_not_claim_quality(self) -> None:
        self.assertEqual(lint("A plain, specific sentence."), [])

    def test_utm_preserves_query_and_fragment(self) -> None:
        value = build("https://example.com/path?a=1#part", "social", "post", "repair", "one")
        self.assertIn("a=1", value)
        self.assertIn("utm_source=social", value)
        self.assertTrue(value.endswith("#part"))

    def test_metrics_handle_zero_denominator(self) -> None:
        result = calculate({"impressions": 0})
        self.assertIsNone(result["derived"]["meaningful_interaction_rate"])

    def test_metrics_reject_negative_counts(self) -> None:
        with self.assertRaises(ValueError):
            calculate({"impressions": -1})

    def test_init_refuses_nonempty_destination(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "workspace"
            destination.mkdir()
            (destination / "keep.txt").write_text("keep", encoding="utf-8")
            result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "init_workspace.py"), str(destination)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((destination / "keep.txt").read_text(encoding="utf-8"), "keep")

    def test_transition_requires_human_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            record_path = Path(temp) / "creator-record.yaml"
            record = load_record(self.template)
            record["content_items"] = [{"id": "x", "status": "reviewed", "lineage": [], "channel": "web", "currentness": "unknown", "rights_status": "clear", "disclosure_status": "not_applicable", "human_approval": False}]
            record_path.write_text(json.dumps(record), encoding="utf-8")
            before = hashlib.sha256(record_path.read_bytes()).hexdigest()
            result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "transition_content.py"), str(record_path), "x", "approved"], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(hashlib.sha256(record_path.read_bytes()).hexdigest(), before)

    def test_snapshot_has_manifest_and_relative_members(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp) / "workspace"
            init = subprocess.run([sys.executable, "-B", str(SCRIPTS / "init_workspace.py"), str(workspace)], capture_output=True, text=True)
            self.assertEqual(init.returncode, 0, init.stdout + init.stderr)
            output = Path(temp) / "snapshot.zip"
            result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "snapshot_workspace.py"), str(workspace), "--output", str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with zipfile.ZipFile(output) as archive:
                names = archive.namelist()
                self.assertIn("snapshot-manifest.json", names)
                self.assertTrue(all(not name.startswith("/") and ".." not in Path(name).parts for name in names))

    def test_snapshot_does_not_nest_previous_checkpoint_zips(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp) / "workspace"
            init = subprocess.run([sys.executable, "-B", str(SCRIPTS / "init_workspace.py"), str(workspace)], capture_output=True, text=True)
            self.assertEqual(init.returncode, 0, init.stdout + init.stderr)
            first = workspace / "checkpoints" / "first.zip"
            second = Path(temp) / "second.zip"
            one = subprocess.run([sys.executable, "-B", str(SCRIPTS / "snapshot_workspace.py"), str(workspace), "--output", str(first)], capture_output=True, text=True)
            self.assertEqual(one.returncode, 0, one.stdout + one.stderr)
            two = subprocess.run([sys.executable, "-B", str(SCRIPTS / "snapshot_workspace.py"), str(workspace), "--output", str(second)], capture_output=True, text=True)
            self.assertEqual(two.returncode, 0, two.stdout + two.stderr)
            with zipfile.ZipFile(second) as archive:
                self.assertNotIn("checkpoints/first.zip", archive.namelist())

    def test_eval_manifest_declares_twelve_cases(self) -> None:
        text = (SKILL / "evals" / "eval-manifest.yaml").read_text(encoding="utf-8")
        self.assertIn("case_count: 12", text)
        cases = (SKILL / "evals" / "core-transfer-cases.yaml").read_text(encoding="utf-8")
        self.assertEqual(cases.count("  - id:"), 12)


if __name__ == "__main__":
    unittest.main()
