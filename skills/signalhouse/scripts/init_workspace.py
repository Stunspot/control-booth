#!/usr/bin/env python3
"""Initialize a Signalhouse creator workspace without overwriting state."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "assets" / "creator-workspace.template"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    destination = args.destination.resolve()
    if destination.exists() and any(destination.iterdir()):
        print(f"FAIL: destination is not empty: {destination}")
        return 2
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copytree(TEMPLATE, destination, dirs_exist_ok=True)
    print(f"PASS: initialized Signalhouse workspace at {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
