#!/usr/bin/env python3
"""Validate a cd-experience-case/v1 record without external packages.

This validator establishes the declared JSON shape, cross-references, safe local
locators, selected state invariants, and optional artifact presence/hash checks.
It does not establish source truth, usability, accessibility conformance,
rendered behavior, implementation quality, security, or release readiness.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

SKILL_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = SKILL_ROOT / "schemas" / "experience-case.schema.json"
BOUNDARY = (
    "STRUCTURE_AND_DECLARED_STATE_ONLY: no source-truth, usability, "
    "accessibility-conformance, browser, implementation-quality, security, "
    "publication, or outcome claim is established."
)


class DuplicateJsonKey(ValueError):
    """Raised when strict JSON contains a duplicate object member."""


def _strict_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJsonKey(f"duplicate JSON object member {key!r}")
        result[key] = value
    return result


def read_utf8(path: Path) -> str:
    raw = path.read_bytes()
    if b"\x00" in raw:
        raise ValueError(f"NUL byte in text file: {path}")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"not strict UTF-8: {path}: {exc}") from exc
    if text.startswith("\ufeff"):
        raise ValueError(f"UTF-8 BOM is not permitted: {path}")
    return text


def load_strict_json(path: Path) -> Any:
    try:
        return json.loads(read_utf8(path), object_pairs_hook=_strict_pairs)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: line {exc.lineno}: {exc.msg}") from exc


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass
class ValidationReport:
    target: str
    schema: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    checked_artifacts: int = 0

    @property
    def valid(self) -> bool:
        return not self.errors

    def as_dict(self) -> dict[str, Any]:
        return {
            "format": "cd-experience-case-validation/v1",
            "target": self.target,
            "schema": self.schema,
            "valid": self.valid,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "checked_artifacts": self.checked_artifacts,
            "errors": self.errors,
            "warnings": self.warnings,
            "boundary": BOUNDARY,
        }


def _json_type(value: Any, expected: str) -> bool:
    if expected == "null":
        return value is None
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "string":
        return isinstance(value, str)
    if expected == "array":
        return isinstance(value, list)
    if expected == "object":
        return isinstance(value, dict)
    return False


def _resolve_ref(reference: str, root_schema: dict[str, Any]) -> dict[str, Any]:
    if not reference.startswith("#/"):
        raise ValueError(f"unsupported non-local schema reference: {reference}")
    current: Any = root_schema
    for raw in reference[2:].split("/"):
        key = raw.replace("~1", "/").replace("~0", "~")
        if not isinstance(current, dict) or key not in current:
            raise ValueError(f"unresolved schema reference: {reference}")
        current = current[key]
    if not isinstance(current, dict):
        raise ValueError(f"schema reference does not resolve to an object: {reference}")
    return current


def _schema_errors(
    value: Any,
    schema: dict[str, Any],
    root_schema: dict[str, Any],
    location: str = "$",
) -> Iterable[str]:
    if "$ref" in schema:
        yield from _schema_errors(value, _resolve_ref(schema["$ref"], root_schema), root_schema, location)
        return

    if "const" in schema and value != schema["const"]:
        yield f"{location}: expected constant {schema['const']!r}"
    if "enum" in schema and value not in schema["enum"]:
        yield f"{location}: value {value!r} is not in {schema['enum']!r}"

    expected = schema.get("type")
    if expected is not None:
        choices = expected if isinstance(expected, list) else [expected]
        if not any(_json_type(value, item) for item in choices):
            yield f"{location}: expected type {choices!r}, found {type(value).__name__}"
            return

    if isinstance(value, str):
        minimum = schema.get("minLength")
        maximum = schema.get("maxLength")
        if minimum is not None and len(value) < minimum:
            yield f"{location}: string is shorter than {minimum} characters"
        if maximum is not None and len(value) > maximum:
            yield f"{location}: string is longer than {maximum} characters"
        pattern = schema.get("pattern")
        if pattern is not None and re.search(pattern, value) is None:
            yield f"{location}: value does not match pattern {pattern!r}"

    if isinstance(value, list):
        minimum = schema.get("minItems")
        maximum = schema.get("maxItems")
        if minimum is not None and len(value) < minimum:
            yield f"{location}: array has fewer than {minimum} items"
        if maximum is not None and len(value) > maximum:
            yield f"{location}: array has more than {maximum} items"
        if schema.get("uniqueItems"):
            seen: set[str] = set()
            for index, item in enumerate(value):
                key = json.dumps(item, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                if key in seen:
                    yield f"{location}[{index}]: duplicate array item"
                seen.add(key)
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(value):
                yield from _schema_errors(item, item_schema, root_schema, f"{location}[{index}]")

    if isinstance(value, dict):
        required = schema.get("required", [])
        for key in required:
            if key not in value:
                yield f"{location}: missing required property {key!r}"
        properties = schema.get("properties", {})
        for key, item in value.items():
            child = f"{location}.{key}"
            if key in properties:
                yield from _schema_errors(item, properties[key], root_schema, child)
            elif schema.get("additionalProperties") is False:
                yield f"{child}: additional property is not allowed"
            elif isinstance(schema.get("additionalProperties"), dict):
                yield from _schema_errors(item, schema["additionalProperties"], root_schema, child)


def _unique_ids(items: list[dict[str, Any]], label: str, report: ValidationReport) -> set[str]:
    ids: set[str] = set()
    folded: set[str] = set()
    for index, item in enumerate(items):
        identifier = item.get("id")
        if not isinstance(identifier, str):
            continue
        if identifier.casefold() in folded:
            report.errors.append(f"{label}[{index}].id: duplicate or case-colliding id {identifier!r}")
        ids.add(identifier)
        folded.add(identifier.casefold())
    return ids


def _check_references(
    references: Iterable[Any],
    known: set[str],
    location: str,
    report: ValidationReport,
) -> None:
    for identifier in references:
        if isinstance(identifier, str) and identifier not in known:
            report.errors.append(f"{location}: unknown id reference {identifier!r}")


def _safe_local_locator(raw: str) -> tuple[bool, str]:
    if not raw or "\\" in raw or "\x00" in raw:
        return False, "must be a non-empty POSIX-style relative path"
    pure = PurePosixPath(raw)
    if pure.is_absolute() or not pure.parts:
        return False, "must be relative"
    if any(part in {"", ".", ".."} for part in pure.parts):
        return False, "contains an empty, current, or parent segment"
    if ":" in pure.parts[0]:
        return False, "resembles an absolute drive path"
    return True, ""


def _contained_target(case_root: Path, raw: str) -> tuple[Path | None, str | None]:
    safe, reason = _safe_local_locator(raw)
    if not safe:
        return None, reason
    target = case_root.joinpath(*PurePosixPath(raw).parts)
    try:
        resolved = target.resolve(strict=False)
        resolved.relative_to(case_root.resolve())
    except (OSError, ValueError) as exc:
        return None, f"escapes the case directory ({exc})"
    current = case_root
    for part in PurePosixPath(raw).parts:
        current = current / part
        if current.is_symlink():
            return None, f"contains symbolic-link component {part!r}"
    return target, None


def _parse_timestamp(raw: str) -> datetime:
    normalized = raw[:-1] + "+00:00" if raw.endswith("Z") else raw
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        raise ValueError("timestamp must carry Z or an explicit UTC offset")
    return parsed


def _semantic_checks(
    case: dict[str, Any],
    case_path: Path,
    report: ValidationReport,
    require_artifacts: bool,
) -> None:
    evidence = case.get("evidence", []) if isinstance(case.get("evidence"), list) else []
    artifacts = case.get("artifacts", []) if isinstance(case.get("artifacts"), list) else []
    states = case.get("state_inventory", []) if isinstance(case.get("state_inventory"), list) else []
    evaluation = case.get("evaluation", {}) if isinstance(case.get("evaluation"), dict) else {}
    scenarios = evaluation.get("scenarios", []) if isinstance(evaluation.get("scenarios"), list) else []
    decisions = case.get("decisions", []) if isinstance(case.get("decisions"), list) else []
    risks = case.get("risks", []) if isinstance(case.get("risks"), list) else []

    evidence_ids = _unique_ids(evidence, "evidence", report)
    artifact_ids = _unique_ids(artifacts, "artifacts", report)
    _unique_ids(states, "state_inventory", report)
    _unique_ids(scenarios, "evaluation.scenarios", report)
    _unique_ids(decisions, "decisions", report)
    _unique_ids(risks, "risks", report)

    for index, item in enumerate(evidence):
        if not isinstance(item, dict):
            continue
        if item.get("label") in {"observed", "reported", "conflicted"}:
            source = item.get("source")
            if not isinstance(source, str) or not source.strip():
                report.errors.append(
                    f"evidence[{index}].source: {item.get('label')} evidence requires a named source or locator"
                )

    fidelity = case.get("fidelity", {}) if isinstance(case.get("fidelity"), dict) else {}
    _check_references(fidelity.get("evidence_ids", []), evidence_ids, "fidelity.evidence_ids", report)
    level = fidelity.get("level")
    executed = fidelity.get("executed")
    rendered = fidelity.get("rendered")
    if rendered is True and executed is not True:
        report.errors.append("fidelity.rendered: rendered evidence requires executed=true")
    if executed is True and not fidelity.get("evidence_ids"):
        report.errors.append("fidelity.evidence_ids: executed=true requires named execution evidence")
    if level == "interactive_prototype" and executed is not True:
        report.errors.append(
            "fidelity: interactive_prototype requires executed=true; use implementation_candidate when interaction was not run"
        )
    if level == "implemented_ui_candidate":
        if executed is not True or rendered is not True:
            report.errors.append(
                "fidelity: implemented_ui_candidate requires executed=true and rendered=true"
            )
        if not fidelity.get("evidence_ids"):
            report.errors.append(
                "fidelity.evidence_ids: implemented_ui_candidate requires named execution evidence"
            )

    local_paths: set[str] = set()
    case_root = case_path.parent.resolve()
    for index, artifact in enumerate(artifacts):
        if not isinstance(artifact, dict):
            continue
        _check_references(
            artifact.get("evidence_ids", []), evidence_ids, f"artifacts[{index}].evidence_ids", report
        )
        locator_type = artifact.get("locator_type")
        locator = artifact.get("locator")
        status = artifact.get("status")
        if locator_type == "not_created":
            if locator is not None:
                report.errors.append(f"artifacts[{index}].locator: not_created requires null")
            if status not in {"planned", "blocked"}:
                report.errors.append(
                    f"artifacts[{index}]: not_created is incompatible with status {status!r}"
                )
            continue
        if not isinstance(locator, str) or not locator.strip():
            report.errors.append(f"artifacts[{index}].locator: {locator_type} requires a non-empty locator")
            continue
        if locator_type == "external_reference":
            if artifact.get("sha256") is not None:
                report.errors.append(
                    f"artifacts[{index}].sha256: external references cannot carry a locally verified file hash"
                )
            if require_artifacts and status in {"created", "reviewed", "accepted"}:
                report.warnings.append(
                    f"artifacts[{index}]: external reference was declared but cannot be presence-checked locally"
                )
            continue
        if locator_type != "local_path":
            continue
        target, reason = _contained_target(case_root, locator)
        if reason:
            report.errors.append(f"artifacts[{index}].locator: unsafe local path {locator!r}: {reason}")
            continue
        assert target is not None
        folded = locator.casefold()
        if folded in local_paths:
            report.errors.append(f"artifacts[{index}].locator: duplicate or case-colliding path {locator!r}")
        local_paths.add(folded)
        exists = target.exists()
        if require_artifacts and status in {"draft", "created", "reviewed", "accepted"} and not exists:
            report.errors.append(f"artifacts[{index}].locator: declared artifact does not exist: {locator}")
        if exists:
            report.checked_artifacts += 1
            if target.is_symlink():
                report.errors.append(f"artifacts[{index}].locator: symbolic links are not accepted")
            declared_hash = artifact.get("sha256")
            if declared_hash is not None:
                if not target.is_file():
                    report.errors.append(f"artifacts[{index}].sha256: hash may be declared only for a file")
                elif sha256_file(target).casefold() != str(declared_hash).casefold():
                    report.errors.append(f"artifacts[{index}].sha256: hash mismatch for {locator}")

    for index, state in enumerate(states):
        if isinstance(state, dict):
            _check_references(
                state.get("artifact_ids", []), artifact_ids, f"state_inventory[{index}].artifact_ids", report
            )
    for index, scenario in enumerate(scenarios):
        if not isinstance(scenario, dict):
            continue
        _check_references(
            scenario.get("artifact_ids", []), artifact_ids, f"evaluation.scenarios[{index}].artifact_ids", report
        )
        if scenario.get("status") in {"passed", "failed", "mixed"}:
            if not scenario.get("environment"):
                report.errors.append(
                    f"evaluation.scenarios[{index}].environment: executed result requires a named environment"
                )
            if not scenario.get("observations"):
                report.errors.append(
                    f"evaluation.scenarios[{index}].observations: executed result requires observations"
                )
    if evaluation.get("status") == "evaluated" and not any(
        isinstance(item, dict) and item.get("status") in {"passed", "failed", "mixed"}
        for item in scenarios
    ):
        report.errors.append("evaluation.status: evaluated requires at least one executed scenario result")

    for index, decision in enumerate(decisions):
        if not isinstance(decision, dict):
            continue
        _check_references(
            decision.get("evidence_ids", []), evidence_ids, f"decisions[{index}].evidence_ids", report
        )
        if decision.get("status") == "authorized" and not decision.get("owner"):
            report.errors.append(f"decisions[{index}].owner: authorized decision requires an owner")
    for index, risk in enumerate(risks):
        if isinstance(risk, dict) and risk.get("status") == "accepted" and not risk.get("owner"):
            report.errors.append(f"risks[{index}].owner: accepted risk requires an owner")

    authority = case.get("authority", {}) if isinstance(case.get("authority"), dict) else {}
    if authority.get("external_actions_authorized") is True:
        if authority.get("status") != "human_approved":
            report.errors.append(
                "authority: external_actions_authorized=true requires human_approved"
            )
        if not authority.get("approved_actions"):
            report.errors.append(
                "authority.approved_actions: external action authority requires at least one bounded action"
            )
    if authority.get("publication_status") in {"authorized", "published_by_human"}:
        if authority.get("status") != "human_approved" or authority.get("external_actions_authorized") is not True:
            report.errors.append(
                "authority: authorized/published state requires human_approved and external_actions_authorized=true"
            )

    data = case.get("data_handling", {}) if isinstance(case.get("data_handling"), dict) else {}
    if data.get("contains_personal_data") is True and data.get("participant_consent_status") in {"unknown", "required"}:
        report.warnings.append(
            "data_handling: personal data is declared while participant consent remains unresolved"
        )
    if data.get("classification") in {"sensitive", "restricted"}:
        report.warnings.append(
            "data_handling: sensitive/restricted case requires user-chosen private custody outside the installed skill"
        )

    try:
        created = _parse_timestamp(case.get("created_at", ""))
        updated = _parse_timestamp(case.get("updated_at", ""))
        if updated < created:
            report.errors.append("updated_at: cannot precede created_at")
    except (TypeError, ValueError) as exc:
        report.errors.append(f"timestamps: {exc}")

    stage = case.get("current_state", {}).get("stage") if isinstance(case.get("current_state"), dict) else None
    if stage == "evaluated" and evaluation.get("status") not in {"evaluated", "responsibly_stopped"}:
        report.errors.append("current_state.stage: evaluated requires a completed or responsibly stopped evaluation")
    if stage == "responsibly_stopped" and not case.get("current_state", {}).get("reentry_condition"):
        report.errors.append("current_state.reentry_condition: responsibly_stopped requires a re-entry condition")


def validate_case(
    case_path: Path,
    schema_path: Path = DEFAULT_SCHEMA,
    *,
    require_artifacts: bool = False,
) -> ValidationReport:
    case_file = case_path.resolve()
    schema_file = schema_path.resolve()
    report = ValidationReport(target=str(case_file), schema=str(schema_file))
    if case_path.is_symlink():
        report.errors.append("case record must not be a symbolic link")
        return report
    try:
        schema = load_strict_json(schema_file)
        case = load_strict_json(case_file)
    except (OSError, ValueError) as exc:
        report.errors.append(str(exc))
        return report
    if not isinstance(schema, dict):
        report.errors.append("schema root must be an object")
        return report
    if not isinstance(case, dict):
        report.errors.append("case root must be an object")
        return report
    try:
        report.errors.extend(_schema_errors(case, schema, schema))
    except ValueError as exc:
        report.errors.append(f"schema engine: {exc}")
        return report
    if not report.errors:
        _semantic_checks(case, case_file, report, require_artifacts)
    report.errors = sorted(set(report.errors))
    report.warnings = sorted(set(report.warnings))
    return report


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate a Arcweft UI/UX Forge experience case.")
    parser.add_argument("case", type=Path, help="Path to experience-case.json")
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument(
        "--require-artifacts",
        action="store_true",
        help="Require draft/created/reviewed/accepted local artifact paths to exist and verify declared hashes.",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    report = validate_case(args.case, args.schema, require_artifacts=args.require_artifacts)
    if args.json:
        print(json.dumps(report.as_dict(), ensure_ascii=True, indent=2, sort_keys=True))
    else:
        status = "PASS" if report.valid else "FAIL"
        print(
            f"{status} experience-case: errors={len(report.errors)} "
            f"warnings={len(report.warnings)} checked_artifacts={report.checked_artifacts}"
        )
        for error in report.errors:
            print(f"ERROR: {error}")
        for warning in report.warnings:
            print(f"WARNING: {warning}")
        print(f"BOUNDARY: {BOUNDARY}")
    return 0 if report.valid else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
