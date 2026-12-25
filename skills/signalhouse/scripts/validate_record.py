#!/usr/bin/env python3
"""Validate a Signalhouse creator record and its referenced local artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path

from recordlib import load_record, validate_record


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    record_path = args.record.resolve()
    try:
        record = load_record(record_path)
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}")
        return 2
    errors = validate_record(record, record_path.parent)
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"FAIL: {len(errors)} creator-record error(s)")
        return 1
    print("PASS: creator record satisfies Signalhouse static contract")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
