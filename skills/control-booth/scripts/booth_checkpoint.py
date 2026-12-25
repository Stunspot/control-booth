#!/usr/bin/env python3
"""Pre-mutation checkpoint, fast rollback, and graceful drain helper (stdlib only).

Uses a non-disruptive temporary Git index + refs/control-booth/* ONLY when root is
the exact Git repository top-level (never touching HEAD, user staging index,
sibling prototypes, or .control-booth state), and falls back cleanly to a verified
sidecar snapshot store for non-Git folders, subdirectories, and binary prototypes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True

SKIP_DIRS = {".git", ".control-booth", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next"}
MAX_SIDECAR_FILE_BYTES = 50_000_000
SLUG_RE = re.compile(r"[^a-zA-Z0-9_-]+")
SAFE_CP_ID_RE = re.compile(r"^[a-zA-Z0-9._-]+$")


def _slug(label: str) -> str:
    cleaned = SLUG_RE.sub("-", label.strip().lower()).strip("-")
    return (cleaned or "snap")[:36]


def _make_cp_id(label: str) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")[:-3] + "Z"
    return f"cp-{stamp}-{secrets.token_hex(2)}-{_slug(label)}"


def _normalize_subpaths(subpaths: list[str]) -> list[str]:
    norm: list[str] = []
    for sp in subpaths:
        if not sp or not sp.strip():
            raise ValueError("Empty rollback subpath is not allowed; omit --paths for full rollback")
        rel = Path(sp)
        if rel.is_absolute() or ".." in rel.parts or sp.startswith(("/", "\\")):
            raise ValueError(f"Invalid rollback subpath: {sp}")
        cleaned = rel.as_posix().strip("/")
        if cleaned == ".":
            continue
        norm.append(cleaned)
    return norm


def _in_scope(rel_posix: str, prefixes: list[str]) -> bool:
    if not prefixes:
        return True
    return any(rel_posix == p or rel_posix.startswith(p + "/") for p in prefixes)


def _is_git_repo_root(root: Path) -> bool:
    """Return True ONLY when root itself is the Git repository top-level (prevents parent-repo wipeouts)."""
    if not shutil.which("git"):
        return False
    res = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        timeout=5,
    )
    if res.returncode != 0 or not res.stdout.strip():
        return False
    try:
        return Path(res.stdout.strip()).resolve() == root.resolve()
    except OSError:
        return False


def _git_save(root: Path, label: str) -> dict:
    cp_id = _make_cp_id(label)
    ref = f"refs/control-booth/{cp_id}"
    with tempfile.TemporaryDirectory(prefix="cb-git-idx-") as td:
        idx_path = Path(td) / "index"
        env = dict(os.environ)
        env["GIT_INDEX_FILE"] = str(idx_path)
        env.setdefault("GIT_AUTHOR_NAME", "Control Booth")
        env.setdefault("GIT_AUTHOR_EMAIL", "booth@local")
        env.setdefault("GIT_COMMITTER_NAME", "Control Booth")
        env.setdefault("GIT_COMMITTER_EMAIL", "booth@local")

        subprocess.run(["git", "-C", str(root), "add", "-A"], env=env, check=True, capture_output=True, text=True)
        subprocess.run(
            ["git", "-C", str(root), "rm", "-r", "--cached", "--ignore-unmatch", ".control-booth"],
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        tree = subprocess.check_output(["git", "-C", str(root), "write-tree"], env=env, text=True, stderr=subprocess.PIPE).strip()
        parent_args: list[str] = []
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "HEAD"], capture_output=True, text=True)
        if head.returncode == 0 and head.stdout.strip():
            parent_args = ["-p", head.stdout.strip()]
        msg = f"control-booth checkpoint: {label or cp_id}"
        commit = subprocess.check_output(
            ["git", "-C", str(root), "commit-tree", tree, *parent_args, "-m", msg],
            env=env,
            text=True,
            stderr=subprocess.PIPE,
        ).strip()
        subprocess.run(["git", "-C", str(root), "update-ref", ref, commit], check=True, capture_output=True, text=True)
    return {"ok": True, "backend": "git-ref", "id": cp_id, "ref": ref, "commit": commit, "label": label}


def _git_list(root: Path) -> list[dict]:
    out = subprocess.check_output(
        ["git", "-C", str(root), "for-each-ref", "--sort=-committerdate", "--format=%(refname)\t%(objectname)\t%(committerdate:iso8601)\t%(subject)", "refs/control-booth/"],
        text=True,
        stderr=subprocess.PIPE,
    )
    items: list[dict] = []
    for line in out.splitlines():
        parts = line.split("\t", 3)
        if len(parts) < 4:
            continue
        ref, commit, date, subject = parts
        items.append({"backend": "git-ref", "id": ref.removeprefix("refs/control-booth/"), "ref": ref, "commit": commit, "at": date, "label": subject})
    return items


def _git_rollback(root: Path, ref_or_id: str, subpaths: list[str]) -> dict:
    if ref_or_id.startswith("refs/control-booth/"):
        cp_part = ref_or_id.removeprefix("refs/control-booth/")
    else:
        cp_part = ref_or_id
    if not SAFE_CP_ID_RE.match(cp_part):
        raise ValueError(f"Invalid checkpoint identifier: {ref_or_id}")
    ref = f"refs/control-booth/{cp_part}"
    verify = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", ref], capture_output=True, text=True)
    if verify.returncode != 0:
        raise ValueError(f"Checkpoint ref not found: {ref}")

    norm_prefixes = _normalize_subpaths(subpaths)
    safety = _git_save(root, f"pre-rollback-{_slug(cp_part)}")

    target_tree_out = subprocess.check_output(
        ["git", "-C", str(root), "ls-tree", "-r", "--name-only", "-z", ref],
        stderr=subprocess.PIPE,
    )
    target_files = {
        p.decode("utf-8", errors="surrogateescape")
        for p in target_tree_out.split(b"\x00")
        if p
    }
    target_in_scope = sorted(f for f in target_files if _in_scope(f, norm_prefixes) and not f.startswith(".control-booth/"))

    with tempfile.TemporaryDirectory(prefix="cb-git-rb-") as td:
        cur_idx = Path(td) / "cur_index"
        cur_env = dict(os.environ)
        cur_env["GIT_INDEX_FILE"] = str(cur_idx)
        subprocess.run(["git", "-C", str(root), "add", "-A"], env=cur_env, check=True, capture_output=True)
        subprocess.run(["git", "-C", str(root), "rm", "-r", "--cached", "--ignore-unmatch", ".control-booth"], env=cur_env, check=True, capture_output=True)
        cur_files_out = subprocess.check_output(["git", "-C", str(root), "ls-files", "-z"], env=cur_env, stderr=subprocess.PIPE)
        cur_files = {
            p.decode("utf-8", errors="surrogateescape")
            for p in cur_files_out.split(b"\x00")
            if p
        }

        removed_extras: list[str] = []
        for rel in sorted(cur_files):
            if _in_scope(rel, norm_prefixes) and rel not in target_files and not rel.startswith(".control-booth/"):
                fp = root / rel
                if fp.is_file() or fp.is_symlink():
                    fp.unlink()
                    removed_extras.append(rel)

        rb_idx = Path(td) / "rb_index"
        rb_env = dict(os.environ)
        rb_env["GIT_INDEX_FILE"] = str(rb_idx)
        subprocess.run(["git", "-C", str(root), "read-tree", ref], env=rb_env, check=True, capture_output=True)
        if target_in_scope:
            subprocess.run(
                ["git", "-C", str(root), "checkout-index", "-f", "--stdin", "-z"],
                input=b"\x00".join(f.encode("utf-8") for f in target_in_scope) + b"\x00",
                env=rb_env,
                check=True,
                capture_output=True,
            )

    return {
        "ok": True,
        "backend": "git-ref",
        "restored": ref,
        "subpaths": norm_prefixes,
        "restored_files": len(target_in_scope),
        "removed_post_checkpoint_files": len(removed_extras),
        "safety_backup": safety["id"],
    }


def _sidecar_dir(root: Path) -> Path:
    return root / ".control-booth" / "checkpoints"


def _sidecar_save(root: Path, label: str) -> dict:
    cp_id = _make_cp_id(label)
    dest = _sidecar_dir(root) / cp_id
    files_dir = dest / "files"
    files_dir.mkdir(parents=True, exist_ok=False)
    manifest_files: dict[str, str] = {}
    skipped: list[str] = []

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            src = Path(dirpath) / fn
            rel = src.relative_to(root).as_posix()
            try:
                if src.is_symlink() or src.stat().st_size > MAX_SIDECAR_FILE_BYTES:
                    skipped.append(rel)
                    continue
                data = src.read_bytes()
                dst = files_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
                manifest_files[rel] = hashlib.sha256(data).hexdigest()
            except OSError:
                skipped.append(rel)

    meta = {"id": cp_id, "backend": "sidecar", "label": label, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "file_count": len(manifest_files), "files": manifest_files, "skipped": skipped}
    (dest / "manifest.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return {
        "ok": True,
        "backend": "sidecar",
        "id": cp_id,
        "ref": cp_id,
        "file_count": len(manifest_files),
        "skipped_count": len(skipped),
        "skipped": skipped[:50],
        "label": label,
    }


def _sidecar_list(root: Path) -> list[dict]:
    base = _sidecar_dir(root)
    if not base.exists():
        return []
    out: list[dict] = []
    for d in sorted(base.iterdir(), reverse=True):
        mf = d / "manifest.json"
        if mf.is_file():
            try:
                m = json.loads(mf.read_text(encoding="utf-8"))
                out.append({"backend": "sidecar", "id": m["id"], "ref": m["id"], "at": m.get("at"), "label": m.get("label", ""), "file_count": m.get("file_count", 0), "skipped_count": len(m.get("skipped", []))})
            except (OSError, json.JSONDecodeError, KeyError):
                pass
    return out


def _sidecar_rollback(root: Path, cp_id: str, subpaths: list[str]) -> dict:
    if not SAFE_CP_ID_RE.match(cp_id) or cp_id in (".", ".."):
        raise ValueError(f"Invalid sidecar checkpoint id: {cp_id}")
    base = _sidecar_dir(root).resolve()
    cp_dir = (base / cp_id).resolve()
    if cp_dir.parent != base:
        raise ValueError(f"Checkpoint path escapes store: {cp_id}")
    src_root = cp_dir / "files"
    if not src_root.is_dir():
        raise ValueError(f"Sidecar checkpoint not found: {cp_id}")

    norm_prefixes = _normalize_subpaths(subpaths)

    # Preserve any large binary assets, symlinks, or previously skipped files recorded in manifest.json.
    skipped_in_manifest: set[str] = set()
    mf = cp_dir / "manifest.json"
    if mf.is_file():
        try:
            meta = json.loads(mf.read_text(encoding="utf-8"))
            if isinstance(meta.get("skipped"), list):
                skipped_in_manifest = {str(x) for x in meta["skipped"]}
        except (OSError, json.JSONDecodeError):
            pass

    safety = _sidecar_save(root, f"pre-rollback-{_slug(cp_id)}")

    snap_files: set[str] = set()
    restored: list[str] = []
    for src in sorted(src_root.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(src_root).as_posix()
        snap_files.add(rel)
        if not _in_scope(rel, norm_prefixes):
            continue
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        restored.append(rel)

    # Remove ONLY small regular post-checkpoint files inside scope; NEVER unlink large binaries, symlinks, or skipped assets.
    removed_extras: list[str] = []
    preserved_untracked_large_or_links: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            fp = Path(dirpath) / fn
            rel = fp.relative_to(root).as_posix()
            if not _in_scope(rel, norm_prefixes) or rel in snap_files:
                continue
            try:
                if rel in skipped_in_manifest or fp.is_symlink() or fp.stat().st_size > MAX_SIDECAR_FILE_BYTES:
                    preserved_untracked_large_or_links.append(rel)
                    continue
                fp.unlink()
                removed_extras.append(rel)
            except OSError:
                preserved_untracked_large_or_links.append(rel)

    return {
        "ok": True,
        "backend": "sidecar",
        "restored": cp_id,
        "subpaths": norm_prefixes,
        "restored_files": len(restored),
        "removed_post_checkpoint_files": len(removed_extras),
        "preserved_skipped_assets": preserved_untracked_large_or_links,
        "safety_backup": safety["id"],
    }


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Pre-mutation checkpoint and rollback for Control Booth")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_save = sub.add_parser("save")
    p_save.add_argument("--root", default=".")
    p_save.add_argument("--label", default="booth-save")

    p_list = sub.add_parser("list")
    p_list.add_argument("--root", default=".")

    p_rb = sub.add_parser("rollback")
    p_rb.add_argument("--root", default=".")
    p_rb.add_argument("--ref", required=True, help="Checkpoint id or git ref")
    p_rb.add_argument("--paths", nargs="*", default=[], help="Optional subsystem subpaths to scope rollback")

    p_drain = sub.add_parser("drain")
    p_drain.add_argument("--root", default=".")
    p_drain.add_argument("--state", required=True, help="Path to booth-state.json")
    p_drain.add_argument("--proto", required=True, help="Prototype ID")
    p_drain.add_argument("--lane", required=True, help="Department lane name to drain and pause")
    p_drain.add_argument("--label", default="", help="Optional checkpoint label")

    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(json.dumps({"ok": False, "error": f"Root directory not found: {root.name}"}), file=sys.stderr)
        return 1

    use_git = _is_git_repo_root(root)
    try:
        if args.cmd == "save":
            res = _git_save(root, args.label) if use_git else _sidecar_save(root, args.label)
        elif args.cmd == "list":
            res = {"backend": "git-ref" if use_git else "sidecar", "checkpoints": _git_list(root) if use_git else _sidecar_list(root)}
        elif args.cmd == "drain":
            script_dir = Path(__file__).resolve().parent
            if str(script_dir) not in sys.path:
                sys.path.insert(0, str(script_dir))
            import showboard as sb  # noqa: E402

            state_path = Path(args.state)
            with sb.file_lock(state_path):
                data = sb.load_state(state_path)
                lane_entry = next((d for d in data["departments"] if d["lane"] == args.lane and d["prototype_id"] == args.proto), None)
                if not lane_entry:
                    lane_entry = {"lane": args.lane, "prototype_id": args.proto, "owns": [], "brief": "", "cp": None}
                    data["departments"].append(lane_entry)
                lane_entry["state"] = "DRAINING_TO_PAUSE"
                lane_entry["updated_at"] = sb.now_iso()
                sb.save_state_atomic(state_path, data)

            lbl = args.label or f"drain-{args.lane}"
            snap = _git_save(root, lbl) if use_git else _sidecar_save(root, lbl)

            with sb.file_lock(state_path):
                data = sb.load_state(state_path)
                lane_entry = next((d for d in data["departments"] if d["lane"] == args.lane and d["prototype_id"] == args.proto), None)
                if lane_entry:
                    lane_entry["state"] = "PAUSED"
                    lane_entry["cp"] = snap["id"]
                    lane_entry["updated_at"] = sb.now_iso()
                proto = next((p for p in data["prototypes"] if p["id"] == args.proto), None)
                if proto:
                    proto["last_good_cp"] = {"ref": snap["id"], "note": f"drained {args.lane}", "at": sb.now_iso()}
                sb.save_state_atomic(state_path, data)
            res = {"ok": True, "lane": args.lane, "prototype_id": args.proto, "final_state": "PAUSED", "checkpoint": snap}
        else:
            res = _git_rollback(root, args.ref, args.paths) if use_git else _sidecar_rollback(root, args.ref, args.paths)
    except OSError as exc:
        print(json.dumps({"ok": False, "error": f"os_error:{exc.strerror or exc.__class__.__name__}"}), file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as exc:
        print(json.dumps({"ok": False, "error": f"git_error:returncode={exc.returncode}"}), file=sys.stderr)
        return 1
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 1

    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
