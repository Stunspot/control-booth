#!/usr/bin/env python3
"""Check Signalhouse package structure, canonical resources, and JSON contracts."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REQUIRED = (
    "SKILL.md", "README.md", "manifest.json", "agents/openai.yaml",
    "knowledge/operating-doctrine.md", "knowledge/faculty-routing.md",
    "knowledge/canonical-source-boundaries.md",
    "knowledge/composition-release-gate.md",
    "knowledge/canonical/aria-persona.md", "knowledge/canonical/aria-prompts.md",
    "knowledge/canonical/aria-field-guide.md",
    "knowledge/canonical/spinnerette-persona.md", "knowledge/canonical/spinnerette-prompts.md",
    "knowledge/canonical/spinnerette-composition-guidelines.md",
    "knowledge/canonical/cassian-persona.md", "knowledge/canonical/cassian-prompts.md",
    "knowledge/canonical/cassian-knowledge-base.md",
    "assets/creator-workspace.template/creator-record.yaml",
    "schemas/creator-record.schema.json", "scripts/init_workspace.py",
    "scripts/validate_record.py", "scripts/transition_content.py",
    "scripts/lint_content.py", "scripts/build_utm.py", "scripts/calculate_metrics.py",
    "scripts/snapshot_workspace.py", "evals/eval-manifest.yaml",
    "fallbacks/degraded-capability.md", "fallbacks/universal-copy-paste-workflow.md",
)


def run() -> list[str]:
    errors: list[str] = []
    for relative in REQUIRED:
        path = ROOT / relative
        if not path.is_file() or path.is_symlink():
            errors.append(f"missing or unsafe package resource: {relative}")
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    if not skill.startswith("---\n"):
        errors.append("SKILL.md does not begin with YAML frontmatter")
    match = re.search(r"^name:\s*(.+)$", skill, flags=re.MULTILINE)
    if not match or match.group(1).strip() != "signalhouse":
        errors.append("SKILL.md frontmatter name must be signalhouse")
    agent = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
    if "$signalhouse" not in agent:
        errors.append("agents/openai.yaml must invoke $signalhouse")
    for path in list((ROOT / "schemas").glob("*.json")) + [ROOT / "manifest.json", ROOT / "assets" / "creator-workspace.template" / "creator-record.yaml"]:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON-compatible resource {path.name}: {exc}")
    for path in ROOT.rglob("*"):
        if path.is_symlink():
            errors.append(f"symbolic link not permitted: {path.relative_to(ROOT)}")
    return errors


def main() -> int:
    errors = run()
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"FAIL: {len(errors)} package error(s)")
        return 1
    print("PASS: Signalhouse package self-check")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
