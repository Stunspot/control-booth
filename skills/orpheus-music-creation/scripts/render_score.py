#!/usr/bin/env python3
"""Render trusted self-contained LilyPond in a fresh folder. Not a sandbox.

Python 3.10+, standard library only. Requires an external LilyPond compiler.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def executable(value):
    name = value or os.environ.get("ORPHEUS_LILYPOND") or "lilypond"
    found = shutil.which(name)
    if not found:
        raise ValueError("LilyPond was not found. Install from https://lilypond.org/download.html; use --lilypond, ORPHEUS_LILYPOND, or PATH.")
    return str(Path(found).resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path)
    parser.add_argument("--output", type=Path, help="New directory; existing directories are refused.")
    parser.add_argument("--lilypond", help="Executable path; overrides ORPHEUS_LILYPOND and PATH.")
    parser.add_argument("--doctor", action="store_true", help="Check compiler discovery/version without writing files.")
    parser.add_argument("--trusted-source", action="store_true", help="Acknowledge source/includes are authored or reviewed trusted code.")
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()
    report = {"status": "failed"}
    out = None
    try:
        if args.timeout < 1:
            raise ValueError("--timeout must be positive.")
        if not args.doctor:
            if not args.source or not args.output:
                raise ValueError("Provide source.ly and --output NEW_DIRECTORY.")
            if not args.trusted_source:
                raise ValueError("Review source before execution, then pass --trusted-source. LilyPond can execute code; this helper is not a sandbox.")
            source = args.source.resolve(strict=True)
            if not source.is_file() or source.suffix.lower() != ".ly":
                raise ValueError("Source must be an existing .ly file.")
            source_bytes = source.read_bytes()
            source_bytes.decode("utf-8-sig")
            output = args.output.resolve()
            if output.exists():
                raise ValueError("Output already exists. Choose a new revision directory; existing files are never replaced.")
        compiler = executable(args.lilypond)
        version = subprocess.run([compiler, "--version"], capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", timeout=15, check=True)
        report.update(compiler=compiler, compiler_version=version.stdout.splitlines()[0])
        if args.doctor:
            report["status"] = "compiler_available"
            return 0
        output.mkdir(parents=True, exist_ok=False)
        out = output
        copied = out / "composition.ly"
        copied.write_bytes(source_bytes)
        report.update(source=str(source), source_sha256=hashlib.sha256(source_bytes).hexdigest(),
                      output=str(out), musical_review="not performed by this helper")
        # The retained copy fixes source identity. External relative includes are
        # intentionally not copied: provide self-contained music.
        command = [compiler, "--pdf", "-dwarning-as-error", "-dno-point-and-click",
                   "-dmidi-extension=mid", "-o", str(out / "score"), str(copied)]
        report["command"] = command
        result = subprocess.run(command, cwd=out, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=args.timeout)
        (out / "lilypond.log").write_text(result.stdout + result.stderr, encoding="utf-8")
        report["compiler_exit"] = result.returncode
        if result.returncode:
            raise ValueError("LilyPond rejected the source or reported a warning. Read lilypond.log, repair the source and render into a new directory.")
        pdfs = sorted(out.glob("*.pdf"))
        midis = sorted(out.glob("*.mid"))
        if not pdfs or not midis:
            raise ValueError("Both PDF and MIDI are required. Include layout and MIDI score blocks.")
        if any(not p.read_bytes().startswith(b"%PDF-") for p in pdfs):
            raise ValueError("Invalid PDF signature.")
        if any(not p.read_bytes().startswith(b"MThd") for p in midis):
            raise ValueError("Invalid MIDI signature.")
        report["files"] = [{"name": p.name, "bytes": p.stat().st_size,
                            "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                           for p in [copied, *pdfs, *midis]]
        report["status"] = "rendered"
        return 0
    except (OSError, ValueError, UnicodeError, subprocess.SubprocessError) as exc:
        report["error"] = str(exc)
        return 1
    finally:
        payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if out is not None:
            (out / "render-result.json").write_text(payload, encoding="utf-8")
        print(payload, end="")


if __name__ == "__main__":
    sys.exit(main())
