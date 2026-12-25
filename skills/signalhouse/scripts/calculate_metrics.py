#!/usr/bin/env python3
"""Calculate bounded creator metrics from explicitly supplied counts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


NONNEGATIVE = ("impressions", "replies", "comments", "saves", "shares", "clicks", "owned_joins", "conversions")


def ratio(numerator: float, denominator: float) -> float | None:
    return None if denominator == 0 else round(numerator / denominator, 6)


def calculate(data: dict[str, object]) -> dict[str, object]:
    counts: dict[str, float] = {}
    for key in NONNEGATIVE:
        raw = data.get(key, 0)
        if not isinstance(raw, (int, float)) or isinstance(raw, bool) or raw < 0:
            raise ValueError(f"{key} must be a non-negative number")
        counts[key] = float(raw)
    meaningful = counts["replies"] + counts["comments"] + counts["saves"] + counts["shares"]
    return {
        "supplied_counts": counts,
        "derived": {
            "meaningful_interaction_rate": ratio(meaningful, counts["impressions"]),
            "click_through_rate": ratio(counts["clicks"], counts["impressions"]),
            "owned_join_rate_from_clicks": ratio(counts["owned_joins"], counts["clicks"]),
            "conversion_rate_from_clicks": ratio(counts["conversions"], counts["clicks"]),
        },
        "limits": ["No benchmark, causality, significance, or business value is inferred by this calculation."],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input_json.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("input root must be an object")
        print(json.dumps(calculate(data), indent=2))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"FAIL: {exc}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
