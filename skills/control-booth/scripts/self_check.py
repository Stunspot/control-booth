#!/usr/bin/env python3
"""Read-only package integrity, metadata parity, MIND/NovaRAG/38-skill loadout, and ZIP-path validator (stdlib only).

Automatically detects full repo-bundle mode vs standalone control-booth skill-unit install mode
and validates Python syntax strictly in memory (never writes __pycache__/*.pyc files to disk).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True

SKILL_REQUIRED_FILES = [
    "SKILL.md",
    "agents/openai.yaml",
    "personas/cal-riggs.md",
    "references/pragmatic-transducer.md",
    "references/sensory-to-primitives.md",
    "references/engine-stack-matrix.md",
    "references/swarm-and-critic-loop.md",
    "references/onair-hygiene-and-ip.md",
    "references/mind/mind-prime.md",
    "references/mind/faculty-field.md",
    "references/mind/faculty-runtime.md",
    "references/mind/model-agnosticism.md",
    "references/mind/value-of-inquiry.md",
    "references/mind/core-registry.json",
    "assets/booth-state.template.json",
    "assets/worker-phial.template.md",
    "assets/cal-riggs-avatar.png",
    "examples/live-stream-walkthrough.md",
    "evals/cases.md",
    "fallbacks/universal-copy-paste-booth.md",
    "scripts/onair_scrub.py",
    "scripts/rig_headroom.py",
    "scripts/showboard.py",
    "scripts/booth_checkpoint.py",
    "scripts/stack_probe.py",
    "scripts/precut_gate.py",
    "scripts/self_check.py",
    "scripts/model_agnosticism_trellis.py",
    "scripts/value_of_information.py",
]

BUNDLE_EXTRA_REQUIRED = [
    "product.json",
    "LOADOUT-MANIFEST.json",
    ".codex-plugin/plugin.json",
    ".claude-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
    "rules/AGENTS.md",
    "README.md",
    "START HERE.md",
    "QUICKSTART.md",
    "INSTALL.md",
    "PROVENANCE.md",
    "CHANGELOG.md",
    "LICENSE",
    "LICENSE.md",
    "artwork/Control Booth.png",
    "skills/nova-operations/SKILL.md",
    "skills/nova-operations/scripts/nova_estate.py",
    "skills/nova-operations/scripts/novarag_engine.py",
    "skills/nova-operations/scripts/novarag_hook.py",
    "skills/nova-operations/scripts/self_index.py",
    "skills/nova-operations/scripts/knowledge_bridge.py",
    "skills/nova-operations/scripts/trance_engine.py",
    "skills/nova-operations/scripts/wake_stage.py",
    "skills/nova-operations/scripts/launch_detached.py",
]

# Generic local path detector for Control Booth authored files (excluding angle-bracket placeholders)
PRIVATE_PATH_RE = re.compile(r"(?i)(?:[A-Z]:[/\\](?:Users[/\\](?!<)[A-Za-z0-9_.-]+|(?!Users[/\\])[A-Za-z0-9_.-]+[/\\][A-Za-z0-9_.-]+)|/(?:Users|home)/(?!<)[A-Za-z0-9_.-]+)")
# Hard build-host leak detector across ALL 38 skills (matches single or JSON/Python-escaped slashes)
BUILD_HOST_LEAK_RE = re.compile(r"(?i)(?:E:[/\\]+(?:Indranet|Github)|C:[/\\]+Users[/\\]+user(?![A-Za-z0-9_]))")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def _utf16_len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def _parse_frontmatter(skill_md: Path) -> tuple[str | None, str | None]:
    txt = skill_md.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\s*\n(.*?)\n---", txt, re.S)
    if not m:
        return None, None
    fm = m.group(1)
    nm = re.search(r"(?m)^name:\s*(.+)$", fm)
    dm = re.search(r"(?m)^description:\s*(.+)$", fm)
    name = nm.group(1).strip().strip('"').strip("'") if nm else None
    desc = None
    if dm:
        raw = dm.group(1).strip()
        if raw.startswith('"') and raw.endswith('"'):
            try:
                desc = json.loads(raw)
            except json.JSONDecodeError:
                desc = raw[1:-1]
        elif raw.startswith("'") and raw.endswith("'"):
            desc = raw[1:-1]
        else:
            desc = raw
    return name, desc


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass

    parser = argparse.ArgumentParser(description="Validate Control Booth package integrity")
    parser.add_argument("--root", help="Optional explicit bundle or skill root to validate")
    args = parser.parse_args(argv)

    if args.root:
        cand = Path(args.root).resolve()
        if (cand / "product.json").is_file() and (cand / "skills" / "control-booth" / "SKILL.md").is_file():
            root = cand
            skill_root = cand / "skills" / "control-booth"
            is_bundle = True
        else:
            root = cand
            skill_root = cand
            is_bundle = False
    else:
        skill_root = Path(__file__).resolve().parents[1]
        bundle_candidate = skill_root.parents[1] if len(skill_root.parents) >= 2 else None
        is_bundle = bool(
            bundle_candidate
            and skill_root.parent.name == "skills"
            and (bundle_candidate / "product.json").is_file()
        )
        root = bundle_candidate if is_bundle and bundle_candidate else skill_root

    mode = "repo-bundle" if is_bundle else "standalone-skill"
    errors: list[str] = []

    required = ([f"skills/control-booth/{p}" for p in SKILL_REQUIRED_FILES] + BUNDLE_EXTRA_REQUIRED) if is_bundle else SKILL_REQUIRED_FILES
    for rel in required:
        if not (root / rel).is_file():
            errors.append(f"Missing required file: {rel}")

    # MIND v2.0.0 19 Faculty Core & cryptographic custody digest verification
    mind_dir = skill_root / "references" / "mind"
    cores_dir = mind_dir / "faculty-cores"
    core_files = sorted(cores_dir.glob("*.core.md")) if cores_dir.is_dir() else []
    if len(core_files) != 19:
        errors.append(f"Expected 19 MIND v2.0.0 Faculty Cores, found {len(core_files)}")

    reg_path = mind_dir / "core-registry.json"
    ledger_path = mind_dir / "core-adaptation-ledger.json"
    if not ledger_path.is_file():
        errors.append("Missing MIND custody ledger: references/mind/core-adaptation-ledger.json")
    if reg_path.is_file():
        try:
            reg_data = json.loads(reg_path.read_text(encoding="utf-8"))
            ledger_sha = hashlib.sha256(ledger_path.read_bytes()).hexdigest().upper() if ledger_path.is_file() else None
            for core in reg_data.get("cores", []):
                cid = core.get("id", "?")
                cpath = skill_root / str(core.get("core_path", ""))
                if not cpath.is_file():
                    errors.append(f"MIND core missing on disk: {cid} ({core.get('core_path')})")
                    continue
                raw = cpath.read_bytes()
                actual_sha = hashlib.sha256(raw).hexdigest().upper()
                exp_sha = str(core.get("core_sha256", "")).upper()
                if exp_sha and actual_sha != exp_sha:
                    errors.append(f"MIND core_sha256 mismatch for {cid}: expected {exp_sha}, got {actual_sha}")
                exp_bytes = core.get("core_bytes")
                if isinstance(exp_bytes, int) and len(raw) != exp_bytes:
                    errors.append(f"MIND core_bytes mismatch for {cid}: expected {exp_bytes}, got {len(raw)}")
                exp_ledger_sha = str(core.get("custody_ledger_sha256") or "").upper()
                if exp_ledger_sha and ledger_sha and exp_ledger_sha != ledger_sha:
                    errors.append(f"MIND custody_ledger_sha256 mismatch for {cid}: expected {exp_ledger_sha}, got {ledger_sha}")
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"Invalid core-registry.json: {exc}")

    # Front-door metadata parity
    skill_md = skill_root / "SKILL.md"
    openai_yaml = skill_root / "agents/openai.yaml"
    skill_name, skill_desc = _parse_frontmatter(skill_md) if skill_md.is_file() else (None, None)
    if skill_name != "control-booth":
        errors.append(f"SKILL.md name mismatch: {skill_name!r}")

    yaml_desc = None
    if openai_yaml.is_file():
        m = re.search(r'(?m)^\s*short_description:\s*"([^"]+)"\s*$', openai_yaml.read_text(encoding="utf-8"))
        yaml_desc = m.group(1) if m else None

    plugin_desc = claude_desc = product_desc = None
    skill_count = 1
    if is_bundle:
        for rel_manifest, key_path in (
            (".codex-plugin/plugin.json", ("interface", "shortDescription")),
            (".claude-plugin/plugin.json", ("description",)),
            ("product.json", ("description",)),
        ):
            mp = root / rel_manifest
            if mp.is_file():
                try:
                    data = json.loads(mp.read_text(encoding="utf-8"))
                    cur = data
                    for k in key_path:
                        cur = cur.get(k) if isinstance(cur, dict) else None
                    if rel_manifest == ".codex-plugin/plugin.json":
                        plugin_desc = cur
                    elif rel_manifest == ".claude-plugin/plugin.json":
                        claude_desc = cur
                    else:
                        product_desc = cur
                        if data.get("id") != "control-booth":
                            errors.append(f"product.json id mismatch: {data.get('id')}")
                except json.JSONDecodeError as exc:
                    errors.append(f"Invalid {rel_manifest}: {exc}")

        # Verify LICENSE contains MITNC-1.1
        lic = root / "LICENSE"
        if lic.is_file() and "LicenseRef-MITNC-1.1" not in lic.read_text(encoding="utf-8", errors="replace"):
            errors.append("LICENSE missing LicenseRef-MITNC-1.1")

        # Verify LOADOUT-MANIFEST.json skill parity & excluded skills
        lm_path = root / "LOADOUT-MANIFEST.json"
        if lm_path.is_file():
            try:
                lm = json.loads(lm_path.read_text(encoding="utf-8"))
                listed = lm.get("skills", [])
                skill_count = len(listed)
                skills_dir = root / "skills"
                actual_dirs = sorted(d.name for d in skills_dir.iterdir() if d.is_dir()) if skills_dir.is_dir() else []
                if "parallax-video-editing" in actual_dirs:
                    errors.append("Excluded skill parallax-video-editing found in skills/")
                listed_ids = [s.get("id") for s in listed]
                if sorted(listed_ids) != actual_dirs:
                    errors.append(f"LOADOUT-MANIFEST skill mismatch: manifest={len(listed_ids)} vs disk={len(actual_dirs)}")
                for entry in listed:
                    sid = entry.get("id", "")
                    s_md = skills_dir / sid / "SKILL.md"
                    if not s_md.is_file():
                        errors.append(f"Missing SKILL.md for {sid}")
                        continue
                    sn, sd = _parse_frontmatter(s_md)
                    if sn != entry.get("name") or sd != entry.get("description"):
                        errors.append(f"Catalog parity mismatch for skill {sid}")
            except json.JSONDecodeError as exc:
                errors.append(f"Invalid LOADOUT-MANIFEST.json: {exc}")

    descs = [d for d in (skill_desc, yaml_desc, plugin_desc, claude_desc, product_desc) if d is not None]
    if not skill_desc or not yaml_desc or len(set(descs)) != 1:
        errors.append(f"Metadata description parity mismatch: {descs!r}")

    # Full-tree ZIP-path safety, collision check, in-memory Python check & leak audit
    seen_nfc: dict[str, str] = {}
    seen_nfd: dict[str, str] = {}
    extract_prefix = "C:/Users/Administrator/Downloads/Control Booth v1.0.0/control-booth/"
    max_u16 = 0
    total_files = 0
    strict_prefixes = ("skills/control-booth/", "rules/", "tests/")
    root_docs = {"README.md", "START HERE.md", "QUICKSTART.md", "INSTALL.md", "PROVENANCE.md", "CHANGELOG.md", "product.json", "LOADOUT-MANIFEST.json"}

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in (".git", "__pycache__", ".control-booth"))
        base = Path(dirpath)
        for fn in sorted(filenames):
            if fn.endswith((".pyc", ".pyo")):
                errors.append(f"Bytecode file present: {(base / fn).relative_to(root).as_posix()}")
                continue
            fpath = base / fn
            rel = fpath.relative_to(root).as_posix()
            rel_parts = fpath.relative_to(root).parts
            total_files += 1

            u16 = _utf16_len(extract_prefix + rel)
            if u16 > max_u16:
                max_u16 = u16
            if u16 >= 260:
                errors.append(f"Path exceeds Windows 260 UTF-16 budget ({u16}): {rel}")
            for comp in rel_parts:
                if len(comp.encode("utf-8")) > 255:
                    errors.append(f"Path component exceeds 255 UTF-8 bytes: {rel}")
            nfc = unicodedata.normalize("NFC", rel).casefold()
            nfd = unicodedata.normalize("NFD", rel).casefold()
            if nfc in seen_nfc:
                errors.append(f"NFC casefold collision: {rel} vs {seen_nfc[nfc]}")
            seen_nfc[nfc] = rel
            if nfd in seen_nfd:
                errors.append(f"NFD casefold collision: {rel} vs {seen_nfd[nfd]}")
            seen_nfd[nfd] = rel

            in_strict = (not is_bundle) or rel.startswith(strict_prefixes) or rel in root_docs
            in_ops_scripts = rel.startswith("skills/nova-operations/scripts/")

            if fpath.suffix == ".json" and (in_strict or rel.startswith((".claude-plugin/", ".codex-plugin/", ".agents/"))):
                try:
                    json.loads(fpath.read_text(encoding="utf-8"))
                except json.JSONDecodeError as exc:
                    errors.append(f"Invalid JSON in {rel}: {exc}")

            if fpath.suffix == ".py" and (in_strict or in_ops_scripts):
                try:
                    compile(fpath.read_text(encoding="utf-8"), rel, "exec")
                except SyntaxError as exc:
                    errors.append(f"Python syntax error in {rel}:{exc.lineno}: {exc.msg}")

            if fpath.suffix in {".md", ".json", ".yaml", ".yml", ".py", ".txt"} and fpath.stat().st_size < 1_500_000:
                txt = fpath.read_text(encoding="utf-8", errors="replace")
                for ln, line in enumerate(txt.splitlines(), 1):
                    if BUILD_HOST_LEAK_RE.search(line):
                        if fpath.name in ("self_check.py", "onair_scrub.py") and "re.compile" in line:
                            continue
                        errors.append(f"Build-host path leaked in {rel}:{ln}")
                    if in_strict and not rel.startswith("skills/control-booth/references/mind/") and not rel.startswith("tests/"):
                        if PRIVATE_PATH_RE.search(line):
                            if fpath.name in ("onair_scrub.py", "self_check.py") and ("re.compile" in line or "extract_prefix" in line):
                                continue
                            if fpath.name == "cases.md" and "RealName" in line:
                                continue
                            errors.append(f"Private local path leaked in {rel}:{ln}")
                if in_strict and fpath.suffix == ".md":
                    for m in MD_LINK_RE.finditer(txt):
                        target = unquote(m.group(1).strip().split("#")[0])
                        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                            continue
                        resolved = (fpath.parent / target).resolve()
                        try:
                            resolved.relative_to(root.resolve())
                        except ValueError:
                            errors.append(f"Link escapes package root in {rel}: {target}")
                            continue
                        if not resolved.exists():
                            errors.append(f"Broken relative link in {rel}: {target}")

    # Cal Riggs persona invariants
    cal_md = skill_root / "personas/cal-riggs.md"
    if cal_md.is_file():
        ctext = cal_md.read_text(encoding="utf-8")
        if ctext.count("[TASK]:") != 1:
            errors.append(f"personas/cal-riggs.md [TASK]: count expected 1, got {ctext.count('[TASK]:')}")
        if "\n[PERSPECTIVE:" not in ctext:
            errors.append("personas/cal-riggs.md missing standalone [PERSPECTIVE: line")

    result = {
        "ok": len(errors) == 0,
        "mode": mode,
        "root": root.name,
        "skill_count": skill_count,
        "faculty_core_count": len(core_files),
        "total_files": total_files,
        "max_extracted_utf16": max_u16,
        "description": skill_desc,
        "description_codepoints": len(skill_desc) if skill_desc else 0,
        "error_count": len(errors),
        "errors": errors[:50],
    }
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
