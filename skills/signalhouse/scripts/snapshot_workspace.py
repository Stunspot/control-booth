#!/usr/bin/env python3
"""Create a deterministic hashed ZIP snapshot of a Signalhouse workspace."""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    if not (workspace / "creator-record.yaml").is_file():
        print("FAIL: workspace must contain creator-record.yaml")
        return 2
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = (args.output or (workspace / "checkpoints" / f"signalhouse-{timestamp}.zip")).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    files = [
        p for p in sorted(workspace.rglob("*"))
        if p.is_file()
        and p.resolve() != output
        and not (p.suffix.casefold() == ".zip" and "checkpoints" in p.relative_to(workspace).parts)
    ]
    manifest = []
    for path in files:
        relative = path.relative_to(workspace).as_posix()
        manifest.append({"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(workspace).as_posix())
        archive.writestr("snapshot-manifest.json", json.dumps({"created": timestamp, "files": manifest}, indent=2) + "\n")
    digest = hashlib.sha256(output.read_bytes()).hexdigest().upper()
    print(f"PASS: {output}")
    print(f"SHA256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
