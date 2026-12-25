#!/usr/bin/env python3
"""Live local stack and boolean-only API key presence probe (stdlib only)."""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

CLI_CHECKS = [
    ("python", ["python", "--version"]),
    ("git", ["git", "--version"]),
    ("node", ["node", "--version"]),
    ("npm", ["npm", "--version"]),
    ("pnpm", ["pnpm", "--version"]),
    ("bun", ["bun", "--version"]),
    ("blender", ["blender", "--version"]),
    ("godot", ["godot", "--version"]),
    ("rojo", ["rojo", "--version"]),
    ("ffmpeg", ["ffmpeg", "-version"]),
    ("nvidia_smi", ["nvidia-smi", "--version"]),
    ("claude", ["claude", "--version"]),
    ("codex", ["codex", "--version"]),
]

ENV_PRESENCE_ONLY = [
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "GEMINI_API_KEY",
    "ELEVENLABS_API_KEY",
    "TRIPO_API_KEY",
    "MESHY_API_KEY",
]


def _probe_cli(cmd: list[str]) -> dict:
    exe = shutil.which(cmd[0])
    if not exe:
        return {"installed": False, "version": None}
    try:
        res = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, timeout=3)
        line = (res.stdout or res.stderr or "").strip().splitlines()
        return {"installed": True, "version": line[0][:100] if line else "installed"}
    except Exception:
        return {"installed": True, "version": "installed"}


def _detect_engines(root: Path) -> list[str]:
    detected: list[str] = []
    if (root / "package.json").is_file():
        try:
            pkg = (root / "package.json").read_text(encoding="utf-8", errors="ignore").lower()
            if "three" in pkg:
                detected.append("web-threejs")
            elif "phaser" in pkg:
                detected.append("web-phaser")
            elif "pixi" in pkg:
                detected.append("web-pixi")
            else:
                detected.append("web-node")
        except OSError:
            detected.append("web-node")
    if (root / "default.project.json").is_file() or any(root.glob("*.rbxl*")):
        detected.append("roblox-studio")
    if (root / "project.godot").is_file():
        detected.append("godot4")
    if any(root.glob("*.uproject")):
        detected.append("unreal-engine")
    if (root / "ProjectSettings" / "ProjectVersion.txt").is_file():
        detected.append("unity")
    if any(root.glob("*.blend")):
        detected.append("blender")
    return detected


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Probe installed creative/dev stack (boolean-only env presence)")
    parser.add_argument("--root", default=".", help="Optional workspace root to inspect for engine markers")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    tools = {name: _probe_cli(cmd) for name, cmd in CLI_CHECKS}
    # Strictly boolean presence — never read, slice, or print secret values.
    env_wired = {var: bool(os.environ.get(var)) for var in ENV_PRESENCE_ONLY}
    engines = _detect_engines(root) if root.is_dir() else []

    print(json.dumps({
        "platform": platform.system(),
        "python": platform.python_version(),
        "detected_project_engines": engines,
        "tools": tools,
        "env_keys_present": env_wired,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
