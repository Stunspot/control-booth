#!/usr/bin/env python3
"""Shared Signalhouse creator-record helpers using only the standard library."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


STATUSES = ("drafted", "reviewed", "approved", "scheduled", "published", "measured", "learned")
HUMAN_ONLY = {"approved", "scheduled", "published"}
EVIDENCE_STATUSES = {"observed", "inferred", "stale", "unknown"}
OFFER_FIT = {"yes", "no", "not_yet"}
REQUIRED_TOP = (
    "signalhouse_version", "creator", "inputs", "audience", "platform",
    "strategy", "content_items", "participation", "business",
    "measurement", "governance", "learnings",
)


def load_record(path: Path) -> dict[str, Any]:
    """Load JSON-compatible YAML. JSON is a valid YAML subset."""
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{path} must use the bundled JSON-compatible YAML form; parse error: {exc}"
        ) from exc
    if not isinstance(value, dict):
        raise ValueError("creator record root must be an object")
    return value


def save_record(path: Path, record: dict[str, Any]) -> None:
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def validate_record(record: dict[str, Any], workspace: Path | None = None) -> list[str]:
    errors: list[str] = []
    for key in REQUIRED_TOP:
        if key not in record:
            errors.append(f"missing top-level field: {key}")
    if record.get("signalhouse_version") != "0.2.0":
        errors.append("signalhouse_version must be 0.2.0")
    if not isinstance(record.get("content_items", []), list):
        errors.append("content_items must be an array")
        return errors

    ids: set[str] = set()
    for index, item in enumerate(record.get("content_items", [])):
        label = f"content_items[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label} must be an object")
            continue
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id.strip():
            errors.append(f"{label}.id must be a non-empty string")
        elif item_id in ids:
            errors.append(f"duplicate content item id: {item_id}")
        else:
            ids.add(item_id)
        status = item.get("status")
        if status not in STATUSES:
            errors.append(f"{label}.status must be one of {', '.join(STATUSES)}")
        for required in ("lineage", "channel", "currentness", "rights_status", "disclosure_status", "human_approval"):
            if required not in item:
                errors.append(f"{label} missing {required}")
        if status in HUMAN_ONLY and item.get("human_approval") is not True:
            errors.append(f"{label} status {status} requires human_approval true")
        if item.get("rights_status") not in {"clear", "unclear", "not_applicable"}:
            errors.append(f"{label}.rights_status must be clear, unclear, or not_applicable")
        if item.get("disclosure_status") not in {"complete", "needed", "not_applicable", "unknown"}:
            errors.append(f"{label}.disclosure_status invalid")
        if item.get("currentness") not in EVIDENCE_STATUSES:
            errors.append(f"{label}.currentness must be observed, inferred, stale, or unknown")
        artifact = item.get("artifact")
        if workspace and artifact:
            target = (workspace / artifact).resolve()
            try:
                target.relative_to(workspace.resolve())
            except ValueError:
                errors.append(f"{label}.artifact escapes workspace")
            else:
                if not target.is_file():
                    errors.append(f"{label}.artifact not found: {artifact}")

    business = record.get("business")
    if isinstance(business, dict) and business.get("offer_fit") not in OFFER_FIT:
        errors.append("business.offer_fit must be yes, no, or not_yet")

    schedule: dict[tuple[str, str], str] = {}
    for item in record.get("content_items", []):
        if not isinstance(item, dict) or item.get("status") not in {"scheduled", "published", "measured", "learned"}:
            continue
        when = item.get("scheduled_for")
        channel = item.get("channel")
        if when and channel:
            key = (str(channel).casefold(), str(when))
            if key in schedule:
                errors.append(f"calendar collision: {schedule[key]} and {item.get('id')} at {channel} {when}")
            else:
                schedule[key] = str(item.get("id"))
    return errors
