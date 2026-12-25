from __future__ import annotations

import json
import subprocess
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

from _case_fixture import TIMESTAMP, valid_case, write_json
from initialize_case import (
    ARTIFACT_TEMPLATES,
    DEFAULT_TEMPLATE_ROOT,
    InitializationError,
    SKILL_ROOT,
    initialize_case,
)
from validate_case import load_strict_json, validate_case


def make_templates(root: Path) -> None:
    write_json(root / "experience-case.json", valid_case())
    for _, _, title, relative in ARTIFACT_TEMPLATES:
        (root / relative).write_text(f"# {title}\n\nTemplate.\n", encoding="utf-8", newline="\n")
    prototype = root / "prototype-starter"
    prototype.mkdir()
    (prototype / "index.html").write_text(
        """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prototype</title></head><body><main><h1>Prototype</h1></main></body></html>
""",
        encoding="utf-8",
        newline="\n",
    )


class InitializeCaseTests(unittest.TestCase):
    def test_initializes_atomically_from_bounded_templates(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            templates = base / "templates"
            templates.mkdir()
            make_templates(templates)
            destination = base / "new-case"
            result = initialize_case(
                destination,
                title="Checkout recovery",
                dominant_journey="Recover and complete checkout",
                owner="product-team",
                classification="synthetic",
                timestamp=TIMESTAMP,
                template_root=templates,
            )
            self.assertEqual(result["case_id"], "Checkout-recovery")
            self.assertTrue((destination / "prototype" / "index.html").is_file())
            case = load_strict_json(destination / "experience-case.json")
            self.assertEqual(case["scope"]["dominant_journey"], "Recover and complete checkout")
            self.assertFalse(case["fidelity"]["executed"])
            self.assertFalse(case["fidelity"]["rendered"])
            self.assertEqual(case["authority"]["publication_status"], "not_authorized")
            report = validate_case(destination / "experience-case.json", require_artifacts=True)
            self.assertTrue(report.valid, report.errors)
            self.assertEqual(report.checked_artifacts, len(ARTIFACT_TEMPLATES) + 1)

    def test_fixed_inputs_produce_identical_case_records(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            templates = base / "templates"
            templates.mkdir()
            make_templates(templates)
            paths = []
            for name in ("first", "second"):
                destination = base / name
                initialize_case(
                    destination,
                    title="Stable case",
                    dominant_journey="Complete the stable task",
                    classification="synthetic",
                    timestamp=TIMESTAMP,
                    template_root=templates,
                )
                paths.append(destination / "experience-case.json")
            self.assertEqual(paths[0].read_bytes(), paths[1].read_bytes())

    def test_existing_destination_is_never_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            templates = base / "templates"
            templates.mkdir()
            make_templates(templates)
            destination = base / "existing"
            destination.mkdir()
            sentinel = destination / "keep.txt"
            sentinel.write_text("keep", encoding="utf-8")
            with self.assertRaisesRegex(InitializationError, "already exists"):
                initialize_case(
                    destination,
                    title="Do not overwrite",
                    dominant_journey="Preserve existing work",
                    classification="synthetic",
                    timestamp=TIMESTAMP,
                    template_root=templates,
                )
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "keep")

    def test_missing_template_leaves_no_partial_case(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            templates = base / "templates"
            templates.mkdir()
            make_templates(templates)
            (templates / "handoff-acceptance.md").unlink()
            destination = base / "broken"
            with self.assertRaisesRegex(InitializationError, "required template"):
                initialize_case(
                    destination,
                    title="Broken templates",
                    dominant_journey="Fail closed",
                    classification="synthetic",
                    timestamp=TIMESTAMP,
                    template_root=templates,
                )
            self.assertFalse(destination.exists())
            self.assertEqual(list(base.glob(".broken.initializing-*")), [])

    def test_installed_skill_root_is_forbidden_case_custody(self) -> None:
        with self.assertRaisesRegex(InitializationError, "outside the installed skill root"):
            initialize_case(
                SKILL_ROOT / "forbidden-case",
                title="Forbidden custody",
                dominant_journey="Do not store case data in the skill",
                classification="synthetic",
                timestamp=TIMESTAMP,
                template_root=DEFAULT_TEMPLATE_ROOT,
            )

    def test_symlinked_template_and_destination_parents_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            templates = base / "templates"
            templates.mkdir()
            make_templates(templates)
            template_link = base / "template-link"
            destination_parent = base / "destination-real"
            destination_parent.mkdir()
            destination_link = base / "destination-link"
            try:
                template_link.symlink_to(templates, target_is_directory=True)
                destination_link.symlink_to(destination_parent, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"symbolic links unavailable on this host: {exc}")
            with self.assertRaisesRegex(InitializationError, "symbolic link"):
                initialize_case(
                    base / "template-link-case",
                    title="Reject template link",
                    dominant_journey="Preserve template custody",
                    classification="synthetic",
                    timestamp=TIMESTAMP,
                    template_root=template_link,
                )
            with self.assertRaisesRegex(InitializationError, "symbolic link"):
                initialize_case(
                    destination_link / "case",
                    title="Reject destination link",
                    dominant_journey="Preserve destination custody",
                    classification="synthetic",
                    timestamp=TIMESTAMP,
                    template_root=templates,
                )

    def test_api_omitted_classification_fails_without_creating_destination(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            destination = Path(raw) / "omitted-classification-api"
            with self.assertRaisesRegex(TypeError, "classification"):
                initialize_case(
                    destination,
                    title="Classification required",
                    dominant_journey="Stop before creating a case",
                )
            self.assertFalse(destination.exists())
    def test_cli_omitted_classification_fails_without_creating_destination(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            destination = Path(raw) / "omitted-classification"
            completed = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(SCRIPTS / "initialize_case.py"),
                    str(destination),
                    "--title",
                    "Classification required",
                    "--dominant-journey",
                    "Stop before creating a case",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(completed.returncode, 0)
            self.assertIn("--classification", completed.stderr)
            self.assertFalse(destination.exists())
    def test_maintained_runtime_assets_are_initializable(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            destination = Path(raw) / "maintained-assets-case"
            initialize_case(
                destination,
                title="Maintained template smoke test",
                dominant_journey="Initialize a real runtime case",
                classification="synthetic",
                timestamp=TIMESTAMP,
            )
            self.assertTrue((destination / "experience-case.json").is_file())


if __name__ == "__main__":
    unittest.main()