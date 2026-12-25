#!/usr/bin/env python3
"""Flag selected Spinnerette composition hazards without judging prose quality."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


CHECKS = (
    ("em_dash", re.compile("—"), "Use punctuation that sounds natural in the creator's own voice."),
    ("ai_scene_setter", re.compile(r"\b(let(?:'|’)s dive in|in today(?:'|’)s (?:fast-paced|digital) world|picture this)\b", re.I), "Replace generic scene-setting with the actual point."),
    ("inflated_cliche", re.compile(r"\b(game[- ]changer|unlock(?:ing)? the power|revolutionary|seamlessly integrated)\b", re.I), "Use a specific, supportable description."),
    ("formula_contrast", re.compile(r"\bnot (?:just|only)\b.{0,100}\bbut (?:also )?\b", re.I | re.S), "Check whether the contrast formula can become a direct sentence."),
    ("colon_title", re.compile(r"(?m)^#{1,3}\s+[^\n:]{2,80}:\s+[^\n]+$"), "Prefer a direct title unless the subtitle does real work."),
    ("curly_quote", re.compile("[“”‘’]"), "Use straight quotes and apostrophes in release copy."),
)


def lint(text: str) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    for code, pattern, guidance in CHECKS:
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            findings.append({"code": code, "line": line, "excerpt": match.group(0)[:120], "guidance": guidance})
    question_count = text.count("?")
    if question_count > 3:
        findings.append({"code": "question_density", "line": 1, "excerpt": str(question_count), "guidance": "Check whether repeated rhetorical questions are doing the thinking for the reader."})
    return findings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    text = args.file.read_text(encoding="utf-8")
    findings = lint(text)
    for finding in findings:
        print(f"WARN {finding['code']} line {finding['line']}: {finding['excerpt']} | {finding['guidance']}")
    print(f"PASS: lint completed with {len(findings)} warning(s); human composition review still required")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
