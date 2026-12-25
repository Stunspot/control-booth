from __future__ import annotations

import copy
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
SCRIPTS = TESTS.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
if str(TESTS) not in sys.path:
    sys.path.insert(0, str(TESTS))

from _case_fixture import valid_case, write_json
from validate_case import DEFAULT_SCHEMA, validate_case


class ValidateCaseTests(unittest.TestCase):
    def test_minimal_case_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            case_path = Path(raw) / "experience-case.json"
            write_json(case_path, valid_case())
            report = validate_case(case_path, DEFAULT_SCHEMA)
            self.assertTrue(report.valid, report.errors)

    def test_duplicate_json_member_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            case_path = Path(raw) / "experience-case.json"
            case_path.write_text('{"schema_version":"x","schema_version":"y"}', encoding="utf-8")
            report = validate_case(case_path, DEFAULT_SCHEMA)
            self.assertFalse(report.valid)
            self.assertTrue(any("duplicate JSON" in error for error in report.errors))

    def test_implemented_candidate_requires_execution_render_and_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            case = valid_case()
            case["fidelity"]["level"] = "implemented_ui_candidate"
            case["fidelity"]["claim"] = "An implemented candidate is claimed without execution."
            case_path = Path(raw) / "experience-case.json"
            write_json(case_path, case)
            report = validate_case(case_path, DEFAULT_SCHEMA)
            joined = "\n".join(report.errors)
            self.assertIn("implemented_ui_candidate", joined)
            self.assertIn("executed=true", joined)

    def test_reference_and_traversal_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            case = valid_case()
            case["artifacts"] = [
                {
                    "id": "artifact.bad",
                    "kind": "other",
                    "title": "Bad locator",
                    "status": "draft",
                    "locator_type": "local_path",
                    "locator": "../outside.txt",
                    "evidence_ids": ["evidence.missing"],
                    "sha256": None,
                }
            ]
            case_path = Path(raw) / "experience-case.json"
            write_json(case_path, case)
            report = validate_case(case_path, DEFAULT_SCHEMA)
            joined = "\n".join(report.errors)
            self.assertIn("unsafe local path", joined)
            self.assertIn("unknown id reference", joined)

    def test_artifact_presence_and_hash_are_checked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            artifact = root / "contract.md"
            artifact.write_text("bounded\n", encoding="utf-8")
            case = valid_case()
            case["artifacts"] = [
                {
                    "id": "artifact.contract",
                    "kind": "experience_contract",
                    "title": "Contract",
                    "status": "draft",
                    "locator_type": "local_path",
                    "locator": "contract.md",
                    "evidence_ids": [],
                    "sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
                }
            ]
            case_path = root / "experience-case.json"
            write_json(case_path, case)
            report = validate_case(case_path, DEFAULT_SCHEMA, require_artifacts=True)
            self.assertTrue(report.valid, report.errors)
            self.assertEqual(report.checked_artifacts, 1)
            artifact.write_text("tampered\n", encoding="utf-8")
            report = validate_case(case_path, DEFAULT_SCHEMA, require_artifacts=True)
            self.assertFalse(report.valid)
            self.assertTrue(any("hash mismatch" in error for error in report.errors))

    def test_execution_claim_requires_named_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            case = copy.deepcopy(valid_case())
            case["fidelity"]["executed"] = True
            case_path = Path(raw) / "experience-case.json"
            write_json(case_path, case)
            report = validate_case(case_path, DEFAULT_SCHEMA)
            self.assertIn("executed=true requires named execution evidence", "\n".join(report.errors))

    def test_external_action_authority_requires_human_approval_and_named_action(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            case = copy.deepcopy(valid_case())
            case["authority"]["external_actions_authorized"] = True
            case_path = Path(raw) / "experience-case.json"
            write_json(case_path, case)
            report = validate_case(case_path, DEFAULT_SCHEMA)
            joined = "\n".join(report.errors)
            self.assertIn("requires human_approved", joined)
            self.assertIn("requires at least one bounded action", joined)

    def test_publication_requires_explicit_human_authority(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            case = copy.deepcopy(valid_case())
            case["authority"]["publication_status"] = "authorized"
            case_path = Path(raw) / "experience-case.json"
            write_json(case_path, case)
            report = validate_case(case_path, DEFAULT_SCHEMA)
            joined = "\n".join(report.errors)
            self.assertIn("authorized/published state", joined)
            self.assertIn("human_approved", joined)


if __name__ == "__main__":
    unittest.main()