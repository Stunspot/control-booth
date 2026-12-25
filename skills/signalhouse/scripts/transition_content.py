#!/usr/bin/env python3
"""Apply a permitted content-state transition with explicit human gates."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from recordlib import HUMAN_ONLY, STATUSES, load_record, save_record, validate_record


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path)
    parser.add_argument("item_id")
    parser.add_argument("status", choices=STATUSES)
    parser.add_argument("--human-confirmed", action="store_true")
    parser.add_argument("--reason")
    args = parser.parse_args()
    record_path = args.record.resolve()
    try:
        record = load_record(record_path)
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}")
        return 2
    matches = [item for item in record.get("content_items", []) if item.get("id") == args.item_id]
    if len(matches) != 1:
        print(f"FAIL: expected exactly one item with id {args.item_id!r}")
        return 2
    item = matches[0]
    current = item.get("status")
    if current not in STATUSES:
        print(f"FAIL: current status is invalid: {current!r}")
        return 2
    current_index = STATUSES.index(current)
    target_index = STATUSES.index(args.status)
    if target_index != current_index + 1:
        print(f"FAIL: transition must advance exactly one state: {current} -> {args.status}")
        return 2
    if args.status in HUMAN_ONLY and not args.human_confirmed:
        print(f"FAIL: {args.status} requires --human-confirmed")
        return 2
    if args.status == "approved" and (item.get("rights_status") == "unclear" or item.get("disclosure_status") in {"needed", "unknown"}):
        print("FAIL: approval denied while rights or disclosures remain unresolved")
        return 2
    item["status"] = args.status
    if args.status in HUMAN_ONLY:
        item["human_approval"] = True
    history = item.setdefault("transition_history", [])
    history.append({
        "from": current,
        "to": args.status,
        "at": datetime.now(timezone.utc).isoformat(),
        "human_confirmed": bool(args.human_confirmed),
        "reason": args.reason,
    })
    record["record_updated"] = datetime.now(timezone.utc).isoformat()
    errors = validate_record(record, record_path.parent)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print("FAIL: transition would leave an invalid record; no file written")
        return 1
    save_record(record_path, record)
    print(f"PASS: {args.item_id} transitioned {current} -> {args.status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
