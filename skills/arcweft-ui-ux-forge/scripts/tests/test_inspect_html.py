from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from inspect_html import inspect_html


CLEAN_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bounded prototype</title>
<link rel="stylesheet" href="styles.css">
</head>
<body>
<main>
<h1>Bounded prototype</h1>
<label for="email">Email</label><input id="email" type="email">
<button type="button">Continue</button>
<a href="help.html">Help</a>
<a href="https://example.test" target="_blank" rel="noopener">External reference</a>
<img src="illustration.svg" alt="">
</main>
</body>
</html>
"""


class InspectHtmlTests(unittest.TestCase):
    def make_clean_tree(self, root: Path) -> Path:
        html = root / "index.html"
        html.write_text(CLEAN_HTML, encoding="utf-8", newline="\n")
        (root / "help.html").write_text("<!doctype html><title>Help</title>", encoding="utf-8")
        (root / "illustration.svg").write_text("<svg xmlns=\"http://www.w3.org/2000/svg\"/>", encoding="utf-8")
        (root / "styles.css").write_text(
            """.panel { transition: opacity 120ms ease; }
@media (prefers-reduced-motion: reduce) { .panel { transition: none; } }
""",
            encoding="utf-8",
            newline="\n",
        )
        return html

    def test_clean_local_document_passes_bounded_checks(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            report = inspect_html(self.make_clean_tree(root), root)
            self.assertTrue(report.valid, report.as_dict())
            self.assertEqual(report.errors, [])
            self.assertEqual(report.warnings, [])
            self.assertEqual(report.checked_local_references, 3)
            self.assertIn("STATIC_INSPECTION_ONLY", report.as_dict()["boundary"])

    def test_missing_semantics_and_unsafe_markup_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            html = root / "bad.html"
            html.write_text(
                """<html><head><title></title><meta http-equiv="refresh" content="1"></head>
<body><main><main><h2>Skipped</h2>
<input><img src="missing.png"><button onclick="go()"></button>
<a href="javascript:alert(1)" target="_blank"></a>
<div id="same"></div><div id="same" tabindex="2"></div>
</main></main></body></html>""",
                encoding="utf-8",
            )
            report = inspect_html(html, root)
            codes = {finding.code for finding in report.errors}
            self.assertFalse(report.valid)
            self.assertTrue(
                {
                    "doctype-missing",
                    "html-lang-missing",
                    "title-missing",
                    "charset-missing",
                    "viewport-missing",
                    "main-count",
                    "h1-count",
                    "form-label-missing",
                    "image-alt-missing",
                    "accessible-name-missing",
                    "inline-event-handler",
                    "unsafe-url-scheme",
                    "target-blank-no-noopener",
                    "duplicate-id",
                    "positive-tabindex",
                    "meta-refresh",
                    "broken-local-reference",
                }.issubset(codes),
                codes,
            )

    def test_remote_anchor_is_allowed_but_remote_runtime_dependency_is_not(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            html = root / "index.html"
            html.write_text(
                """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>T</title>
<script src="https://cdn.example.test/app.js"></script></head>
<body><main><h1>T</h1><a href="https://example.test">Reference</a></main></body></html>""",
                encoding="utf-8",
            )
            report = inspect_html(html, root, offline=True)
            codes = {finding.code for finding in report.errors}
            self.assertEqual(codes, {"remote-runtime-dependency"})

    def test_parent_traversal_is_rejected_without_reading_outside_root(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            html = root / "index.html"
            html.write_text(
                """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>T</title></head>
<body><main><h1>T</h1><a href="../outside.html">Escape</a></main></body></html>""",
                encoding="utf-8",
            )
            report = inspect_html(html, root)
            self.assertIn("parent-path-reference", {finding.code for finding in report.errors})

    def test_motion_without_reduced_motion_is_a_warning_not_execution_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            html = root / "index.html"
            html.write_text(
                """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>T</title>
<style>.x { animation: spin 1s linear; }</style></head>
<body><main><h1>T</h1></main></body></html>""",
                encoding="utf-8",
            )
            report = inspect_html(html, root)
            self.assertTrue(report.valid)
            self.assertIn("reduced-motion-not-detected", {finding.code for finding in report.warnings})

    def test_invalid_utf8_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            html = root / "index.html"
            html.write_bytes(b"\xff\xfe")
            report = inspect_html(html, root)
            self.assertFalse(report.valid)
            self.assertEqual({finding.code for finding in report.errors}, {"html-read-failed"})


if __name__ == "__main__":
    unittest.main()