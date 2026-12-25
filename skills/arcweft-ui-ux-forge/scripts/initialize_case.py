#!/usr/bin/env python3
"""Initialize a private, resumable Arcweft UI/UX Forge experience case.

The initializer copies maintained runtime templates into a user-chosen location,
maps only explicit case-entry fields, validates the result, and atomically
promotes it. It never writes case data into the installed skill.
"""

from __future__ import annotations

import argparse
import sys
import hashlib
import json
import os
import re
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from validate_case import DEFAULT_SCHEMA, load_strict_json, validate_case

SKILL_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEMPLATE_ROOT = SKILL_ROOT / "assets"
CASE_FILENAME = "experience-case.json"
BOUNDARY = (
    "INITIALIZATION_ONLY: templates and declared case state were copied and "
    "structurally validated; no research, usability, accessibility, runtime, "
    "implementation, publication, or outcome claim is established."
)

ARTIFACT_TEMPLATES: tuple[tuple[str, str, str, str], ...] = (
    ("artifact.experience_contract", "experience_contract", "Experience contract", "experience-contract.md"),
    ("artifact.evidence_assumptions", "evidence_assumptions", "Evidence and assumptions", "evidence-assumptions.csv"),
    ("artifact.journey_state_model", "journey_state_model", "Journey and state model", "journey-state-model.md"),
    ("artifact.options_decision", "options_decision", "Options and decision", "options-and-decision.md"),
    ("artifact.interaction_spec", "interaction_spec", "Interaction specification", "interaction-spec.md"),
    ("artifact.evaluation_record", "evaluation_record", "Evaluation record", "evaluation-record.md"),
    ("artifact.decision_risk_log", "decision_risk_log", "Decision and risk log", "decision-risk-log.md"),
    ("artifact.handoff_acceptance", "handoff_acceptance", "Handoff and acceptance", "handoff-acceptance.md"),
)
PROTOTYPE_SOURCE = "prototype-starter"
PROTOTYPE_DESTINATION = "prototype"
_ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{1,63}$")


class InitializationError(ValueError):
    """Raised when safe initialization cannot be completed."""


def _utc_timestamp(value: str | None) -> str:
    if value is None:
        return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    candidate = value.strip()
    try:
        parsed = datetime.fromisoformat(candidate.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InitializationError("--timestamp must be an ISO 8601 timestamp with a timezone") from exc
    if parsed.tzinfo is None:
        raise InitializationError("--timestamp must include Z or a numeric timezone offset")
    return candidate


def _slugify(title: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", title.strip()).strip("-._")
    if not slug:
        slug = "experience-case"
    if not slug[0].isalpha():
        slug = f"case-{slug}"
    slug = slug[:64].rstrip("-._")
    if len(slug) < 2:
        slug = f"{slug}x"
    if not _ID_RE.fullmatch(slug):
        raise InitializationError("could not derive a schema-safe case ID; supply --case-id")
    return slug


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _assert_no_symlinks(path: Path, label: str, *, scan_descendants: bool = True) -> None:
    current = path
    while True:
        if current.is_symlink():
            raise InitializationError(f"{label} contains or traverses a symbolic link: {current}")
        if current == current.parent:
            break
        current = current.parent
    if scan_descendants and path.is_dir():
        for candidate in path.rglob("*"):
            if candidate.is_symlink():
                raise InitializationError(f"{label} contains a symbolic link: {candidate}")


def _copy_file(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise InitializationError(f"required template is missing: {source}")
    if source.is_symlink():
        raise InitializationError(f"template must not be a symbolic link: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)


def _copy_tree(source: Path, destination: Path) -> None:
    if not source.is_dir():
        raise InitializationError(f"required template directory is missing: {source}")
    _assert_no_symlinks(source, "template tree")
    destination.mkdir(parents=True, exist_ok=False)
    for candidate in sorted(source.rglob("*"), key=lambda item: item.relative_to(source).as_posix().casefold()):
        relative = candidate.relative_to(source)
        target = destination / relative
        if candidate.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        elif candidate.is_file():
            _copy_file(candidate, target)
        else:
            raise InitializationError(f"unsupported template entry: {candidate}")


def _required_object(case: dict[str, Any], key: str) -> dict[str, Any]:
    value = case.get(key)
    if not isinstance(value, dict):
        raise InitializationError(f"template field {key!r} must be an object")
    return value


def _map_case(
    template_case: dict[str, Any],
    *,
    case_id: str,
    title: str,
    entry_mode: str,
    dominant_journey: str,
    owner: str,
    classification: str,
    timestamp: str,
    case_root: Path,
) -> dict[str, Any]:
    case = json.loads(json.dumps(template_case))
    if not isinstance(case, dict):
        raise InitializationError("experience-case.json template root must be an object")

    scope = _required_object(case, "scope")
    fidelity = _required_object(case, "fidelity")
    authority = _required_object(case, "authority")
    data_handling = _required_object(case, "data_handling")
    evaluation = _required_object(case, "evaluation")
    current_state = _required_object(case, "current_state")

    case["schema_version"] = "cd-experience-case/v1"
    case["case_id"] = case_id
    case["title"] = title
    case["entry_mode"] = entry_mode
    scope["dominant_journey"] = dominant_journey
    authority["status"] = "draft"
    authority["owner"] = owner
    authority["external_actions_authorized"] = False
    authority["publication_status"] = "not_authorized"
    authority["approved_actions"] = []
    data_handling["classification"] = classification
    data_handling["contains_personal_data"] = False
    data_handling["participant_consent_status"] = "not_applicable"
    data_handling["rights_status"] = "not_applicable"
    fidelity["executed"] = False
    fidelity["rendered"] = False
    fidelity["evidence_ids"] = []
    evaluation["status"] = "not_started"
    current_state["stage"] = "intake"
    current_state["blockers"] = []
    current_state["next_move"] = "Confirm the experience contract and evidence boundary."
    current_state["reentry_condition"] = None
    case["created_at"] = timestamp
    case["updated_at"] = timestamp

    artifacts: list[dict[str, Any]] = []
    for artifact_id, kind, artifact_title, relative in ARTIFACT_TEMPLATES:
        target = case_root / relative
        artifacts.append(
            {
                "id": artifact_id,
                "kind": kind,
                "title": artifact_title,
                "status": "draft",
                "locator_type": "local_path",
                "locator": relative,
                "evidence_ids": [],
                "sha256": _sha256(target),
            }
        )
    artifacts.append(
        {
            "id": "artifact.prototype",
            "kind": "prototype",
            "title": "Interface prototype candidate",
            "status": "draft",
            "locator_type": "local_path",
            "locator": PROTOTYPE_DESTINATION,
            "evidence_ids": [],
            "sha256": None,
        }
    )
    case["artifacts"] = artifacts
    return case


def initialize_case(
    destination: Path,
    *,
    title: str,
    dominant_journey: str,
    classification: str,
    case_id: str | None = None,
    entry_mode: str = "journey_design",
    owner: str = "user",
    timestamp: str | None = None,
    template_root: Path = DEFAULT_TEMPLATE_ROOT,
    schema_path: Path = DEFAULT_SCHEMA,
) -> dict[str, Any]:
    title = title.strip()
    dominant_journey = dominant_journey.strip()
    owner = owner.strip()
    if not title or not dominant_journey or not owner:
        raise InitializationError("title, primary loop or interface responsibility, and owner must be non-empty")
    mapped_case_id = case_id.strip() if case_id else _slugify(title)
    if not _ID_RE.fullmatch(mapped_case_id):
        raise InitializationError("case ID must match ^[A-Za-z][A-Za-z0-9._-]{1,63}$")
    mapped_timestamp = _utc_timestamp(timestamp)

    skill_root = SKILL_ROOT.resolve()
    destination = destination.expanduser()
    destination_absolute = destination.absolute()
    if _is_within(destination_absolute, skill_root):
        raise InitializationError("destination must be outside the installed skill root")
    if destination.exists() or destination.is_symlink():
        raise InitializationError(f"destination already exists: {destination}")
    parent = destination.parent
    parent.mkdir(parents=True, exist_ok=True)
    _assert_no_symlinks(parent.absolute(), "destination parent", scan_descendants=False)
    parent_resolved = parent.resolve()
    destination_resolved = parent_resolved / destination.name
    if _is_within(destination_resolved, skill_root):
        raise InitializationError("destination must be outside the installed skill root")
    template_input = template_root.expanduser().absolute()
    _assert_no_symlinks(template_input, "template root")
    template_root = template_input.resolve()
    template_case_path = template_root / CASE_FILENAME
    try:
        template_case = load_strict_json(template_case_path)
    except (OSError, ValueError) as exc:
        raise InitializationError(str(exc)) from exc
    if not isinstance(template_case, dict):
        raise InitializationError("experience-case.json template root must be an object")

    temporary = Path(tempfile.mkdtemp(prefix=f".{destination.name}.initializing-", dir=parent_resolved))
    promoted = False
    try:
        for _, _, _, relative in ARTIFACT_TEMPLATES:
            _copy_file(template_root / relative, temporary / relative)
        _copy_tree(template_root / PROTOTYPE_SOURCE, temporary / PROTOTYPE_DESTINATION)

        case = _map_case(
            template_case,
            case_id=mapped_case_id,
            title=title,
            entry_mode=entry_mode,
            dominant_journey=dominant_journey,
            owner=owner,
            classification=classification,
            timestamp=mapped_timestamp,
            case_root=temporary,
        )
        case_path = temporary / CASE_FILENAME
        case_path.write_text(
            json.dumps(case, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        report = validate_case(case_path, schema_path, require_artifacts=True)
        if not report.valid:
            joined = "; ".join(report.errors)
            raise InitializationError(f"generated case failed validation: {joined}")
        os.replace(temporary, destination_resolved)
        promoted = True
        created_files = sorted(
            (
                path.relative_to(destination_resolved).as_posix()
                for path in destination_resolved.rglob("*")
                if path.is_file()
            ),
            key=str.casefold,
        )
        return {
            "format": "cd-experience-case-initialization/v1",
            "case_id": mapped_case_id,
            "destination": str(destination_resolved),
            "created_files": created_files,
            "validation": report.as_dict(),
            "boundary": BOUNDARY,
        }
    finally:
        if not promoted and temporary.exists():
            shutil.rmtree(temporary)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Initialize a private Arcweft UI/UX Forge case.")
    parser.add_argument("destination", type=Path, help="New case directory outside the installed skill")
    parser.add_argument("--title", required=True)
    parser.add_argument("--dominant-journey", required=True)
    parser.add_argument("--case-id")
    parser.add_argument(
        "--entry-mode",
        default="journey_design",
        choices=(
            "opportunity_framing",
            "journey_design",
            "experience_diagnosis",
            "prototype_creation",
            "implementation_candidate",
            "evaluation",
            "bounded_systematization",
        ),
    )
    parser.add_argument("--owner", default="user")
    parser.add_argument(
        "--classification",
        required=True,
        choices=("synthetic", "non_sensitive", "sensitive", "restricted"),
    )
    parser.add_argument(
        "--timestamp",
        help="Optional fixed ISO 8601 timestamp for reproducible initialization.",
    )
    parser.add_argument("--template-root", type=Path, default=DEFAULT_TEMPLATE_ROOT, help=argparse.SUPPRESS)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA, help=argparse.SUPPRESS)
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        result = initialize_case(
            args.destination,
            title=args.title,
            dominant_journey=args.dominant_journey,
            case_id=args.case_id,
            entry_mode=args.entry_mode,
            owner=args.owner,
            classification=args.classification,
            timestamp=args.timestamp,
            template_root=args.template_root,
            schema_path=args.schema,
        )
    except (InitializationError, OSError) as exc:
        if args.json:
            print(
                json.dumps(
                    {
                        "format": "cd-experience-case-initialization/v1",
                        "ok": False,
                        "error": str(exc),
                        "boundary": BOUNDARY,
                    },
                    ensure_ascii=True,
                    indent=2,
                    sort_keys=True,
                )
            )
        else:
            print(f"ERROR: {exc}", file=os.sys.stderr)
            print(f"BOUNDARY: {BOUNDARY}", file=os.sys.stderr)
        return 1

    if args.json:
        print(json.dumps({**result, "ok": True}, ensure_ascii=True, indent=2, sort_keys=True))
    else:
        print(f"PASS initialized case: {result['destination']}")
        print(f"FILES: {len(result['created_files'])}")
        print(f"BOUNDARY: {BOUNDARY}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
