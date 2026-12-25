from __future__ import annotations

import json
from pathlib import Path
from typing import Any

TIMESTAMP = "2026-08-14T12:00:00Z"


def valid_case() -> dict[str, Any]:
    return {
        "schema_version": "cd-experience-case/v1",
        "case_id": "case.example",
        "title": "Example experience case",
        "entry_mode": "journey_design",
        "scope": {
            "dominant_journey": "Complete one bounded task",
            "in_scope": ["The requested interface responsibility"],
            "out_of_scope": ["Production deployment"],
            "non_goals": ["Claiming unobserved outcomes"],
        },
        "fidelity": {
            "level": "specification",
            "claim": "A specification template exists and has not been executed or rendered.",
            "executed": False,
            "rendered": False,
            "evidence_ids": [],
            "limitations": ["No target-runtime or participant evaluation has run."],
        },
        "authority": {
            "status": "draft",
            "owner": "user",
            "external_actions_authorized": False,
            "publication_status": "not_authorized",
            "approved_actions": [],
        },
        "data_handling": {
            "classification": "synthetic",
            "contains_personal_data": False,
            "participant_consent_status": "not_applicable",
            "rights_status": "not_applicable",
            "notes": ["Fixture data only."],
        },
        "evidence": [
            {
                "id": "evidence.assumed_scope",
                "claim": "The supplied journey is the current working target.",
                "label": "assumed",
                "source": None,
                "as_of": TIMESTAMP,
                "consequence": "Confirm or revise the journey before higher-fidelity work.",
                "notes": [],
            }
        ],
        "artifacts": [],
        "state_inventory": [],
        "evaluation": {
            "status": "not_started",
            "scenarios": [],
            "untested_boundaries": ["Rendered and assistive-technology behavior"],
        },
        "decisions": [],
        "risks": [],
        "current_state": {
            "stage": "intake",
            "blockers": [],
            "next_move": "Confirm the experience contract and evidence boundary.",
            "reentry_condition": None,
        },
        "created_at": TIMESTAMP,
        "updated_at": TIMESTAMP,
    }


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )