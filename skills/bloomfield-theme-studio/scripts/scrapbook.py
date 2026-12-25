#!/usr/bin/env python3
"""Portable discovery, onboarding init, versioned theme saves, and offline visual gallery for Scrapbook."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import unicodedata
import uuid

MANIFEST = ".scrapbook-capture.json"
THEME_MANIFEST = ".scrapbook-theme.json"
POINTER_NAME = ".scrapbook-path"
GALLERY_NAME = "Gallery.html"
MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".mp4", ".webm", ".mp3", ".wav", ".flac", ".ogg"}
IMAGE_MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
MAX_TEXT = 2 * 1024 * 1024
STATES = {"working", "owner-approved", "implemented", "retained", "rejected"}
LOCK = ".scrapbook-write.lock"


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def pointer_file() -> Path:
    return skill_root() / POINTER_NAME


def normalize(value: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", value.casefold(), re.UNICODE))


def reject_link(path: Path) -> None:
    info = path.lstat()
    if path.is_symlink() or getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400):
        raise ValueError(f"Symlink/reparse point is outside this helper's scope: {path}")


def checked_path(path: Path, trusted_root: Path | None = None) -> Path:
    if trusted_root is not None and path.is_relative_to(trusted_root):
        cur = path
        while cur != trusted_root:
            if cur.exists() or cur.is_symlink():
                reject_link(cur)
            cur = cur.parent
        return path
    path = path.expanduser().absolute()
    for part in (path, *path.parents):
        if part.exists() or part.is_symlink():
            reject_link(part)
    return path.resolve()


def strict_json(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            if key in value:
                raise ValueError("Duplicate JSON field: " + key)
            value[key] = item
        return value

    def finite(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("JSON numbers must be finite")
        return number

    def invalid(value):
        raise ValueError("Non-JSON number: " + value)

    try:
        return json.loads(raw, object_pairs_hook=pairs, parse_float=finite, parse_constant=invalid)
    except RecursionError as error:
        raise ValueError("JSON nesting is too deep") from error


def metadata(path, trusted_root: Path | None = None):
    value = strict_json(read_text(checked_path(path, trusted_root)))
    if not isinstance(value, dict):
        raise ValueError("Metadata must be a JSON object: " + str(path))
    return value


def portable_names(names):
    used, parents, spelling = set(), set(), {}
    devices = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10)), "COM¹", "COM²", "COM³", "LPT¹", "LPT²", "LPT³"}
    for name in names:
        if not isinstance(name, str) or not name or "\\" in name:
            raise ValueError("Use relative portable file paths")
        parts = name.split("/")
        for part in parts:
            if not part or part in {".", ".."} or part[-1] in ". " or any(ord(c) < 32 or c in '<>:"|?*' for c in part) or part.split(".")[0].upper() in devices or len(part.encode("utf-8")) > 255:
                raise ValueError("Nonportable file path: " + name)
        key = unicodedata.normalize("NFC", name).casefold()
        if key in used or key in parents:
            raise ValueError("File path collision: " + name)
        for i in range(1, len(parts)):
            parent = unicodedata.normalize("NFC", "/".join(parts[:i])).casefold()
            if parent in used:
                raise ValueError("File/directory collision: " + name)
            original = "/".join(parts[:i])
            if parent in spelling and spelling[parent] != original:
                raise ValueError("Directory spelling collision: " + name)
            spelling[parent] = original
            parents.add(parent)
        used.add(key)


def declared_state(state, evidence):
    if not isinstance(state, str) or state not in STATES or not isinstance(evidence, str):
        raise ValueError("Unknown declared state or nontext evidence reference")
    if state in {"owner-approved", "implemented", "rejected"} and not evidence.strip():
        raise ValueError("That declared state needs its actual evidence reference; otherwise use working or retained.")


def validate_manifest(value):
    if value.get("format") != "scrapbook-theme/v1":
        raise ValueError("Unrecognized managed theme format")
    for key in ("theme", "scope"):
        if not isinstance(value.get(key), str) or not normalize(value[key]):
            raise ValueError("Managed identity needs a meaningful " + key)
    if not isinstance(value.get("revisions"), list) or not isinstance(value.get("current_revision"), str):
        raise ValueError("Managed revisions/current pointer have invalid types")
    ids = set()
    for revision in value["revisions"]:
        if not isinstance(revision, dict):
            raise ValueError("Revision must be an object")
        rid = revision.get("id")
        if not isinstance(rid, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,100}", rid) or rid in ids:
            raise ValueError("Invalid or duplicate revision identity")
        ids.add(rid)
        declared_state(revision.get("state"), revision.get("evidence"))
        for key in ("created_at", "source", "note"):
            if not isinstance(revision.get(key), str):
                raise ValueError("Revision " + key + " must be text")
        files = revision.get("files")
        if not isinstance(files, list) or not files:
            raise ValueError("Revision needs an explicit nonempty file inventory")
        for row in files:
            if not isinstance(row, dict) or not isinstance(row.get("path"), str) or not row["path"].startswith(("source/", "assets/")):
                raise ValueError("Revision files need contained source/ or assets/ paths")
            if type(row.get("bytes")) is not int or row["bytes"] < 0 or not isinstance(row.get("sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
                raise ValueError("Revision file size/hash is invalid")
        portable_names([row["path"] for row in files])
    if (value["current_revision"] and value["current_revision"] not in ids) or (ids and not value["current_revision"]):
        raise ValueError("Current pointer does not identify a recorded revision")
    return value


def revision_entry(manifest, rid=None):
    return next((r for r in manifest["revisions"] if r["id"] == (rid or manifest["current_revision"])), None)


def verify_revision(folder, entry, full=True, trusted_root: Path | None = None):
    base = checked_path(folder / "Revisions" / entry["id"], trusted_root)
    if not base.is_dir():
        raise ValueError("Saved revision is missing: " + str(base))
    expected = {row["path"] for row in entry["files"]}
    actual = {p.relative_to(base).as_posix() for p in walk_files(base, strict=True)}
    if actual != expected:
        raise ValueError("Saved revision inventory differs; preserve and inspect: " + str(base))
    for row in entry["files"]:
        path = checked_path(base / row["path"], base)
        if not path.is_relative_to(base) or path.stat().st_size != row["bytes"] or ((full or path.suffix.casefold() == ".md") and digest(path) != row["sha256"]):
            raise ValueError("Saved revision bytes differ; preserve and inspect: " + str(path))
    return base


def managed_index(root, warnings=None, strict=False, verify_current=True):
    root = checked_path(root)
    records = {}
    for marker in walk_files(root, strict=strict, warnings=warnings):
        if marker.name != THEME_MANIFEST:
            continue
        key = marker.parent.relative_to(root).as_posix()
        try:
            record = validate_manifest(metadata(marker, root))
            entry = revision_entry(record)
            if entry and verify_current:
                verify_revision(marker.parent, entry, full=False, trusted_root=root)
            records[key] = record
            revision_root = checked_path(marker.parent / "Revisions", root)
            committed = {entry["id"] for entry in record["revisions"]}
            extra = [p.name for p in revision_root.iterdir() if p.name not in committed] if revision_root.is_dir() else []
            if extra and warnings is not None:
                warnings.append({"path": str(marker.parent), "reason": "Uncommitted revisions retained for recovery: " + ", ".join(extra)})
        except (OSError, ValueError, UnicodeError) as error:
            if strict:
                raise
            records[key] = None
            if warnings is not None:
                warnings.append({"path": str(marker), "reason": str(error)})
    return records


def managed_for(relative, records):
    candidates = [(key, value) for key, value in records.items() if relative.startswith(key + "/")]
    return max(candidates, key=lambda item: len(item[0])) if candidates else (None, None)


def visible_current(relative, records):
    collection, record = managed_for(relative, records)
    return collection is None or bool(record and record["current_revision"] and relative.startswith(collection + "/Revisions/" + record["current_revision"] + "/"))


@contextmanager
def mutation(root):
    root = checked_path(root)
    if not root.is_dir():
        raise ValueError("Library must be an existing directory")
    path = checked_path(root / LOCK)
    token = uuid.uuid4().hex
    try:
        handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as error:
        raise ValueError("Another Scrapbook write is active or interrupted. Inspect " + str(path) + "; retry after it finishes. Preserve a stale lock for recovery; do not override a running writer.") from error
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            json.dump({"pid": os.getpid(), "token": token, "started_at": datetime.now(timezone.utc).isoformat()}, out)
        yield
    finally:
        if path.exists() and metadata(path).get("token") == token:
            path.unlink()


def atomic_metadata(path, value):
    path = checked_path(path)
    temp = checked_path(path.with_name(path.name + ".pending-" + uuid.uuid4().hex))
    with temp.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
        out.flush()
        os.fsync(out.fileno())
    checked_path(path)
    temp.replace(path)


def library_path(explicit: str | None) -> Path:
    value = explicit or os.environ.get("BLOOMFIELD_SCRAPBOOK_HOME") or os.environ.get("NOVA_SCRAPBOOK_HOME")
    if not value and os.environ.get("NOVA_DATA_ROOT"):
        estate = checked_path(Path(os.environ["NOVA_DATA_ROOT"]))
        registry = estate / "estate" / "path-selectors.json"
        values = metadata(registry)["active_values"] if registry.exists() else {"NOVA_DATA_ROOT": str(estate)}
        if not isinstance(values, dict):
            raise ValueError("Estate active_values must be an object")
        value = values.get("NOVA_SCRAPBOOK_HOME")
        if not value:
            value = str(Path(values["NOVA_DATA_ROOT"]) / "archive" / "Scrapbook")
    if not value:
        ptr = pointer_file()
        if ptr.is_file():
            saved = read_text(checked_path(ptr)).strip()
            if saved:
                value = saved
    if not value:
        raise ValueError("Choose an existing library with --library PATH, run 'scrapbook.py init <path>', or set BLOOMFIELD_SCRAPBOOK_HOME.")
    result = checked_path(Path(value))
    if not result.is_dir():
        raise ValueError(f"Library is not an existing directory: {result}")
    return result


def walk_files(root: Path, strict: bool = False, warnings: list | None = None):
    """Never follow links. Reads skip them; captures reject them."""
    def onerror(error):
        if strict:
            raise error
        if warnings is not None:
            warnings.append({"path": str(getattr(error, "filename", root)), "reason": str(error)})

    for base, dirs, files in os.walk(root, followlinks=False, onerror=onerror):
        safe_dirs = []
        for name in sorted(dirs):
            child = Path(base) / name
            try:
                reject_link(child)
            except (ValueError, OSError) as error:
                if strict:
                    raise
                if warnings is not None:
                    warnings.append({"path": str(child), "reason": str(error)})
                continue
            safe_dirs.append(name)
        dirs[:] = safe_dirs
        for name in sorted(files):
            child = Path(base) / name
            try:
                reject_link(child)
            except (ValueError, OSError) as error:
                if strict:
                    raise
                if warnings is not None:
                    warnings.append({"path": str(child), "reason": str(error)})
                continue
            if child.is_file():
                yield child
            elif strict:
                raise ValueError(f"Not a regular file: {child}")


def read_text(path: Path) -> str:
    if path.stat().st_size > MAX_TEXT:
        raise ValueError(f"Text exceeds {MAX_TEXT} byte read limit; inspect directly: {path}")
    return path.read_text(encoding="utf-8-sig")


def theme_name(body: str, fallback: str) -> tuple[str, bool]:
    lead = body.lstrip()
    if lead.startswith("```"):
        lead = lead.partition("\n")[2].lstrip()
    standalone = bool(re.match(r"(?i)(?:#{1,3}[ \t]*)?THEME[ \t]*[-–—:]|(?:🎨[ \t]*)?NAME[ \t]*:", lead))
    found = re.search(r"(?im)^[ \t]*(?:🎨[ \t]*)?(?:\*\*)?NAME(?:\*\*)?[ \t]*:[ \t]*(.+?)[ \t]*$", body)
    if found:
        name = found.group(1).strip(" *`")
        if name.startswith("["):
            return fallback, False
        return name, standalone
    found = re.search(r"(?im)^\s*#{1,3}\s*THEME\s*[-–—:]\s*(.+?)\s*$", body)
    if found:
        return found.group(1).strip(" *`"), standalone
    return fallback, False


def documents(root: Path, warnings: list | None = None, managed=None):
    current = managed if managed is not None else managed_index(root, warnings)
    for path in walk_files(root, warnings=warnings):
        relative = path.relative_to(root).as_posix()
        if not visible_current(relative, current) or (path.suffix.casefold() != ".md" and path.name != MANIFEST):
            continue
        try:
            body = read_text(path)
            if path.name == MANIFEST:
                record = metadata(path)
                if record.get("format") != "scrapbook-capture/v1":
                    raise ValueError("Unrecognized capture metadata")
                text = "\n".join(f"{key}: {record.get(key, '')}" for key in ("source", "kind", "theme", "parent", "note", "status"))
                yield {"path": relative, "name": path.parent.name, "is_theme": False, "kind": "capture", "text": text, "scope": path.parent.name, "state": record.get("status", "unknown")}
                continue
        except (UnicodeError, OSError, ValueError) as error:
            if warnings is not None:
                warnings.append({"path": str(path), "reason": str(error)})
            continue
        title, is_theme = theme_name(body, path.stem)
        collection, record = managed_for(relative, current)
        entry = revision_entry(record) if record else None
        yield {"path": relative, "name": title, "is_theme": is_theme, "kind": "theme" if is_theme else "note", "text": body,
               "scope": record["scope"] if record else path.parent.relative_to(root).as_posix(), "state": entry["state"] if entry else "unrecorded",
               "collection": collection, "revision": entry["id"] if entry else None}


def discover(root: Path, query: str | None = None, limit: int = 30, offset: int = 0, kind: str | None = None, scope: str | None = None, state: str | None = None) -> dict:
    root = checked_path(root)
    if type(limit) is not int or limit < 1 or type(offset) is not int or offset < 0:
        raise ValueError("Limit must be positive and offset nonnegative")
    words = normalize(query or "").split()
    stopwords = {"a", "an", "the", "of", "in", "on", "and", "or", "for", "with", "to", "at", "from"}
    words = [word for word in words if word not in stopwords] or words
    if query is not None and not words:
        raise ValueError("Search needs at least one word.")
    hits, warnings = [], []
    managed = managed_index(root, warnings)
    entries = list(documents(root, warnings=warnings, managed=managed))
    if query is not None:
        for path in walk_files(root, warnings=warnings):
            relative = path.relative_to(root).as_posix()
            if path.suffix.casefold() in MEDIA and visible_current(relative, managed):
                collection, record = managed_for(relative, managed)
                entry = revision_entry(record) if record else None
                entries.append({"path": relative, "name": path.stem, "is_theme": False, "kind": "media", "text": "", "scope": record["scope"] if record else path.parent.relative_to(root).as_posix(), "state": entry["state"] if entry else "unrecorded", "collection": collection, "revision": entry["id"] if entry else None})
    for doc in entries:
        if query is None and not doc["is_theme"]:
            continue
        if kind and doc["kind"] != kind or scope and normalize(doc.get("scope", "")) != normalize(scope) or state and doc.get("state") != state:
            continue
        haystack = normalize(doc["text"])
        title = normalize(doc["name"] + " " + doc["path"])
        score = sum((3 if word in title else 0) + (1 if word in haystack else 0) for word in words)
        if words and not score:
            continue
        if words and normalize(query) in title:
            score += 10
        excerpt = next((line.strip() for line in doc["text"].splitlines() if re.search(r"MOOD:|MOTIF:|Identity:|note:", line, re.I)), " ".join(doc["text"].split()))[:220]
        hits.append({key: doc.get(key) for key in ("path", "name", "kind", "scope", "state", "collection", "revision")} | {"score": score, "excerpt": excerpt, "state_basis": "recorded declaration; not independently verified"})
    hits.sort(key=lambda item: (-item["score"], item["name"].casefold(), item["path"]))
    end = offset + limit
    return {"library": str(root), "method": "lexical; read and view sources before interpreting", "total_matches": len(hits), "offset": offset, "limit": limit,
            "next_offset": end if end < len(hits) else None, "results": hits[offset:end], "coverage": "partial" if warnings else "readable supported files", "warnings": warnings}


def show(root: Path, selector: str) -> dict:
    root = checked_path(root)
    warnings = []
    managed = managed_index(root, warnings)
    candidate = root / Path(selector)
    if candidate.exists():
        path = checked_path(candidate)
        if not path.is_relative_to(root) or path.suffix.casefold() != ".md" or not path.is_file():
            raise ValueError("Show requires a Markdown file inside the selected library.")
        body = read_text(path)
        name, _ = theme_name(body, path.stem)
    else:
        matches = [d for d in documents(root, warnings=warnings, managed=managed) if d["is_theme"] and normalize(d["name"]) == normalize(selector)]
        if len(matches) != 1:
            raise ValueError(json.dumps({"message": "Use one exact relative Markdown path; name missing or ambiguous.", "matches": [d["path"] for d in matches], "warnings": warnings}, ensure_ascii=False))
        doc = matches[0]
        path, body, name = root / doc["path"], doc["text"], doc["name"]
    relative = path.relative_to(root).as_posix()
    collection, record = managed_for(relative, managed)
    result = {"library": str(root), "path": relative, "name": name, "text": body, "warnings": warnings}
    if collection:
        if record is None:
            raise ValueError("Managed collection metadata/current files need recovery before use: " + collection)
        tail = relative[len(collection) + 1:].split("/")
        entry = revision_entry(record, tail[1]) if len(tail) > 2 and tail[0] == "Revisions" else None
        if not entry:
            raise ValueError("File is not a committed managed revision; preserve it for recovery.")
        base = verify_revision(root / collection, entry)
        assets = [{**row, "path": (base / row["path"]).relative_to(root).as_posix(), "association_basis": "declared in this exact managed revision"} for row in entry["files"] if Path(row["path"]).suffix.casefold() in MEDIA]
        result.update({"asset_candidates": [row["path"] for row in assets], "assets": assets, "association_status": "Managed revision file association; visual identity still requires viewing.",
                       "scope": record["scope"], "state": entry["state"], "evidence": entry["evidence"], "state_basis": "caller-declared; evidence reference is not authenticated by this helper",
                       "revision": entry["id"], "is_current": entry["id"] == record["current_revision"], "integrity": "exact recorded file inventory and hashes checked",
                       "packet": {"collection": collection, "revision_root": base.relative_to(root).as_posix(), "files": entry["files"], "source": entry["source"], "note": entry["note"], "created_at": entry["created_at"]},
                       "visual_state": entry.get("visual_state", "unrecorded"), "visual_verification": "not performed by filesystem helper"})
    else:
        phrase = normalize(name)
        candidates = [p.relative_to(root).as_posix() for p in walk_files(root, warnings=warnings) if p.suffix.casefold() in MEDIA and phrase and phrase in normalize(p.stem) and visible_current(p.relative_to(root).as_posix(), managed)]
        result.update({"asset_candidates": sorted(candidates), "association_status": "Filename candidates only; inspect before asserting a theme relationship.", "state": "unrecorded", "integrity": "unmanaged source; no saved manifest to verify"})
    return result


def digest(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def collection_name(value: str) -> str:
    reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10)), "COM¹", "COM²", "COM³", "LPT¹", "LPT²", "LPT³"}
    if not value or len(value) > 80 or value[0] in ". " or value[-1] in ". " or any(ord(c) < 32 or c in '<>:"/\\|?*' for c in value) or value.split(".")[0].upper() in reserved:
        raise ValueError("Choose a plain collection name (1–80 characters), without path separators, reserved names, or trailing dots/spaces.")
    return value


def safe_collection_slug(value: str) -> str:
    cleaned = value.replace("—", "-").replace("–", "-").replace("’", "'")
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")[:72].strip(" .")
    return collection_name(cleaned or "Theme")


def capture(root: Path, source: Path, collection: str, kind: str, theme: str, note: str, parent: str) -> dict:
    root = checked_path(root)
    collection_name(collection)
    with mutation(root):
        res = _capture(root, source, collection, kind, theme, note, parent)
    if (root / GALLERY_NAME).is_file():
        build_gallery(root)
    return res


def _capture(root: Path, source: Path, collection: str, kind: str, theme: str, note: str, parent: str) -> dict:
    collection_name(collection)
    source = checked_path(source)
    if not source.exists() or not (source.is_file() or source.is_dir()):
        raise ValueError("Capture source must be an existing regular file or directory.")
    destination = checked_path(root / "Collections" / collection)
    if destination.is_relative_to(source) or source == destination:
        raise ValueError("The capture destination cannot be inside its source.")
    files = [source] if source.is_file() else list(walk_files(source, strict=True))
    if not files:
        raise ValueError("The source has no regular files to capture.")
    records = []
    for path in files:
        relative = path.name if source.is_file() else path.relative_to(source).as_posix()
        if Path(relative).name.casefold() in {MANIFEST.casefold(), THEME_MANIFEST.casefold(), LOCK.casefold()}:
            raise ValueError(f"Source contains reserved capture metadata: {MANIFEST}")
        records.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)})
    portable_names([row["path"] for row in records])
    capture_metadata = {"source": str(source), "kind": kind, "theme": theme, "note": note, "parent": parent}
    if destination.exists():
        manifest_path = destination / MANIFEST
        old = metadata(manifest_path) if manifest_path.is_file() else {}
        if old.get("status") != "complete" or any(old.get(k) != v for k, v in capture_metadata.items()) or old.get("files") != records:
            raise ValueError(f"Collection exists and differs or is incomplete; choose a fresh name: {destination}")
        expected = {r["path"] for r in records} | {MANIFEST}
        actual = {p.relative_to(destination).as_posix() for p in walk_files(destination, strict=True)}
        if actual != expected:
            raise ValueError(f"Existing collection files changed; choose a fresh name: {destination}")
        for record in records:
            stored = checked_path(destination / record["path"])
            if not stored.is_file() or digest(stored) != record["sha256"]:
                raise ValueError(f"Existing captured file differs: {stored}")
        return {"status": "already_present", "destination": str(destination), "files": len(records)}
    destination.mkdir(parents=True, exist_ok=False)
    manifest = {"format": "scrapbook-capture/v1", "status": "incomplete", "captured_at": datetime.now(timezone.utc).isoformat(), **capture_metadata, "files": records}
    manifest_path = destination / MANIFEST
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        for path, record in zip(files, records):
            reject_link(path)
            target = checked_path(destination / record["path"])
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                raise ValueError(f"Unexpected destination collision: {target}")
            shutil.copy2(path, target)
            if digest(target) != record["sha256"] or digest(path) != record["sha256"]:
                raise ValueError(f"Source changed or copy differs: {path}")
        if source.is_dir():
            current_names = {p.relative_to(source).as_posix() for p in walk_files(source, strict=True)}
            if current_names != {r["path"] for r in records}:
                raise ValueError("Source file inventory changed during capture")
        manifest["status"] = "complete"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except Exception as error:
        raise ValueError(f"Capture incomplete at {destination}; originals unchanged. {error}") from error
    return {"status": "complete", "destination": str(destination), "files": len(records), "bytes": sum(r["bytes"] for r in records)}


def sync_theme(root: Path, source: Path, collection: str, theme: str, scope: str,
               assets: list[Path], state: str, note: str, evidence: str) -> dict:
    root = checked_path(root)
    collection_name(collection)
    declared_state(state, evidence)
    if not isinstance(theme, str) or not isinstance(scope, str) or not normalize(theme) or not normalize(scope):
        raise ValueError("Theme name and product/scope are required for a stable identity.")
    if not isinstance(note, str):
        raise ValueError("Revision note must be text")
    with mutation(root):
        res = _sync_theme(root, source, collection, theme, scope, assets, state, note, evidence)
    if (root / GALLERY_NAME).is_file():
        build_gallery(root)
    return res


def _sync_theme(root, source, collection, theme, scope, assets, state, note, evidence):
    source = checked_path(source)
    if not source.exists() or not (source.is_file() or source.is_dir()):
        raise ValueError("Theme source must be an existing regular file or directory.")
    destination = checked_path(root / "Collections" / collection)
    if source == destination or source.is_relative_to(destination) or destination.is_relative_to(source):
        raise ValueError("Keep the working theme source outside its Scrapbook collection.")
    managed = managed_index(root, verify_current=False)
    for key, old in managed.items():
        if old and normalize(old["theme"]) == normalize(theme) and normalize(old["scope"]) == normalize(scope) and checked_path(root / key) != destination:
            raise ValueError("This theme/scope already has a stable collection; reuse: " + key)
    source_files = [source] if source.is_file() else list(walk_files(source, strict=True))
    md_files = [p for p in source_files if p.suffix.casefold() == ".md"]
    identities = [(p, theme_name(read_text(p), p.stem)) for p in md_files]
    named = [p for p, (name, yes) in identities if yes and normalize(name) == normalize(theme)]
    if len(named) != 1 or sum(yes for _, (_, yes) in identities) != 1:
        raise ValueError("A managed revision needs exactly one unambiguous standalone theme identity matching --theme.")
    selected_assets = [checked_path(p) for p in assets]
    for asset in selected_assets:
        if not asset.is_file() or asset.suffix.casefold() not in MEDIA:
            raise ValueError("Asset must be a regular supported media file: " + str(asset))
        if asset.is_relative_to(destination):
            raise ValueError("Keep the working media outside its managed collection.")
    files = []
    for path in source_files:
        relative = path.name if source.is_file() else path.relative_to(source).as_posix()
        if Path(relative).name.casefold() in {MANIFEST.casefold(), THEME_MANIFEST.casefold(), LOCK.casefold()}:
            raise ValueError("Source contains reserved Scrapbook metadata.")
        files.append((path, "source/" + relative))
    files.extend((path, "assets/" + path.name) for path in selected_assets)
    portable_names([name for _, name in files])
    records = [{"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)} for path, relative in files]
    visual = any(Path(row["path"]).suffix.casefold() in IMAGE_MEDIA for row in records)
    manifest_path = checked_path(destination / THEME_MANIFEST)
    if destination.exists():
        if not manifest_path.is_file():
            raise ValueError("Collection exists but has no valid managed marker; preserve it and inspect before choosing a new collection: " + str(destination))
        manifest = validate_manifest(metadata(manifest_path))
        if manifest["theme"] != theme or manifest["scope"] != scope:
            raise ValueError("Managed collection identity differs; use its original theme and scope or a new collection.")
    else:
        destination.mkdir(parents=True, exist_ok=False)
        manifest = {"format": "scrapbook-theme/v1", "theme": theme, "scope": scope, "current_revision": "", "revisions": []}
        atomic_metadata(manifest_path, manifest)
    manifest_hash = digest(manifest_path)
    current = revision_entry(manifest)
    if current:
        verify_revision(destination, current)
    fingerprint = {"files": records, "state": state, "note": note, "evidence": evidence}
    if current and all(current.get(key) == value for key, value in fingerprint.items()):
        return {"status": "already_current", "theme": theme, "scope": scope, "revision": current["id"], "destination": str(destination), "visual_state": "image_present" if visual else "no_image_supplied", "visual_verification": "not performed by filesystem helper"}
    revision_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + hashlib.sha256(json.dumps(fingerprint, sort_keys=True).encode("utf-8")).hexdigest()[:8]
    revision_dir = checked_path(destination / "Revisions" / revision_id)
    stage = checked_path(destination / "Revisions" / (".incomplete-" + revision_id))
    stage.mkdir(parents=True, exist_ok=False)
    try:
        for path, relative in files:
            checked_path(path)
            target = checked_path(stage / relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb"):
                pass
            shutil.copy2(path, target)
        current_source_files = [source] if source.is_file() else list(walk_files(source, strict=True))
        if set(current_source_files) != set(source_files):
            raise ValueError("Source file inventory changed during update")
        for (path, relative), row in zip(files, records):
            if checked_path(path).stat().st_size != row["bytes"] or digest(path) != row["sha256"] or digest(checked_path(stage / relative)) != row["sha256"]:
                raise ValueError("Source changed or copied bytes differ: " + str(path))
        if digest(checked_path(manifest_path)) != manifest_hash:
            raise ValueError("Manifest changed during update; no current pointer advanced")
        if current:
            verify_revision(destination, current)
        checked_path(revision_dir)
        if revision_dir.exists():
            raise ValueError("Revision identity collision")
        stage.replace(revision_dir)
        entry = {"id": revision_id, "created_at": datetime.now(timezone.utc).isoformat(), "source": str(source), **fingerprint,
                 "visual_state": "image_present" if visual else "no_image_supplied", "visual_verification": "not performed by filesystem helper", "state_basis": "caller-declared; evidence not authenticated"}
        manifest["revisions"].append(entry)
        manifest["current_revision"] = revision_id
        atomic_metadata(manifest_path, manifest)
    except (OSError, ValueError) as error:
        raise ValueError("Update incomplete; previous pointer preserved. Retain and inspect " + str(stage if stage.exists() else revision_dir) + ". " + str(error)) from error
    return {"status": "updated" if current else "created", "theme": theme, "scope": scope, "revision": revision_id, "destination": str(destination),
            "revisions": len(manifest["revisions"]), "visual_state": entry["visual_state"], "visual_verification": entry["visual_verification"]}


def save_theme(root: Path, source: Path, assets: list[Path], scope: str | None = None,
               collection: str | None = None, theme: str | None = None,
               state: str = "working", note: str = "", evidence: str = "") -> dict:
    """Ergonomic theme save that infers theme/collection/scope from the packet or existing library."""
    root = checked_path(root)
    source = checked_path(source)
    if not source.exists() or not (source.is_file() or source.is_dir()):
        raise ValueError("Theme source must be an existing regular file or directory.")
    source_files = [source] if source.is_file() else list(walk_files(source, strict=True))
    md_files = [p for p in source_files if p.suffix.casefold() == ".md"]
    identities = [(p, theme_name(read_text(p), p.stem)) for p in md_files]
    standalone = [(p, name) for p, (name, yes) in identities if yes]
    if len(standalone) != 1:
        raise ValueError("Source must contain exactly one standalone '# THEME - ...' Markdown packet.")
    inferred_name = standalone[0][1]
    resolved_theme = theme or inferred_name
    managed = managed_index(root, verify_current=False)
    matching = [
        (Path(key).name, rec)
        for key, rec in managed.items()
        if rec and key.startswith("Collections/") and normalize(rec["theme"]) == normalize(resolved_theme)
        and (scope is None or normalize(rec["scope"]) == normalize(scope))
    ]
    if len(matching) == 1:
        existing_col, existing_rec = matching[0]
        resolved_col = collection or existing_col
        resolved_scope = scope or existing_rec["scope"]
        resolved_theme = existing_rec["theme"]
    elif len(matching) > 1 and not (collection and scope):
        raise ValueError("Multiple scopes exist for this theme; pass --scope and --collection explicitly.")
    else:
        resolved_scope = scope or "Studio"
        resolved_col = collection or safe_collection_slug(resolved_theme)
    return sync_theme(root, source, resolved_col, resolved_theme, resolved_scope, assets, state, note, evidence)


def _parse_theme_fields(body: str) -> dict:
    palette = []
    in_palette = False
    for line in body.splitlines():
        stripped = line.strip()
        if re.match(r"^(?:🌈\s*)?(?:\*\*)?COLOR PALETTE", stripped, re.I):
            in_palette = True
            continue
        if in_palette:
            if stripped.startswith(("🧠", "❤️", "🔤", "🔍", "💬", "🌀", "📦", "##", "```")):
                in_palette = False
            else:
                m = re.search(r"([A-Za-z][A-Za-z0-9 _/-]{0,24})\s*:\s*(#[0-9A-Fa-f]{6})\b(.*)$", stripped.lstrip("*-• "))
                if m:
                    palette.append({"role": m.group(1).strip(), "hex": m.group(2).upper(), "note": m.group(3).strip(" ()—–-")})
                continue
    if not palette:
        for h in re.findall(r"#[0-9A-Fa-f]{6}", body)[:5]:
            palette.append({"role": "Color", "hex": h.upper(), "note": ""})

    def grab(pattern: str) -> str:
        m = re.search(pattern, body, re.I | re.M)
        if not m:
            return ""
        val = m.group(1).strip()
        if val:
            return val
        after = body[m.end():].lstrip("\n")
        first = after.splitlines()[0].strip() if after.splitlines() else ""
        return first if not first.startswith(("🌈", "🧠", "❤️", "🔤", "🔍", "💬", "🌀", "📦", "#")) else ""

    return {
        "palette": palette[:6],
        "mood": grab(r"^[ \t]*(?:🧠[ \t]*)?(?:\*\*)?MOOD(?:\*\*)?[ \t]*:?[ \t]*(.*)$"),
        "emotion": grab(r"^[ \t]*(?:❤️[ \t]*)?(?:\*\*)?EMOTION(?:\*\*)?[ \t]*:?[ \t]*(.*)$"),
        "font": grab(r"^[ \t]*(?:🔤[ \t]*)?(?:\*\*)?FONT PREFERENCE(?:\*\*)?[ \t]*:?[ \t]*(.*)$"),
        "motif": grab(r"^[ \t]*(?:🔍[ \t]*)?(?:\*\*)?VISUAL MOTIF(?:\*\*)?[ \t]*:?[ \t]*(.*)$"),
        "tags": grab(r"^[ \t]*(?:💬[ \t]*)?(?:\*\*)?VIBE TAGS(?:\*\*)?[ \t]*:?[ \t]*(.*)$"),
        "effects": grab(r"^[ \t]*(?:🌀[ \t]*)?(?:\*\*)?ANIMATED EFFECTS(?:\*\*)?[ \t]*:?[ \t]*(.*)$"),
        "use_case": grab(r"^[ \t]*(?:📦[ \t]*)?(?:\*\*)?USE CASES?(?:\*\*)?[ \t]*:?[ \t]*(.*)$"),
    }


GALLERY_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bloomfield Theme Studio — Scrapbook Lookbook</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,500;1,600&family=Poppins:wght@400;500;600;700&family=Syne:wght@700;800&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #080b10;
    --panel: #101620;
    --panel-hover: #151e2c;
    --surface: #0c1119;
    --border: rgba(180, 212, 232, 0.11);
    --border-strong: rgba(72, 203, 232, 0.38);
    --text: #f3f6fa;
    --muted: #94a6b8;
    --cd-cyan: #48cbe8;
    --cd-cyan-soft: rgba(72, 203, 232, 0.13);
    --cd-slate: #193449;
    --warm-gold: #e8a849;
    --radius: 14px;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: "Poppins", "Segoe UI Variable Text", -apple-system, BlinkMacSystemFont, sans-serif;
    line-height: 1.55;
    min-height: 100vh;
    -webkit-font-smoothing: antialiased;
  }
  .prism-bar {
    height: 3px;
    background: linear-gradient(90deg, #48cbe8 0%, #3b82f6 26%, #ec4899 54%, #f59e0b 78%, #48cbe8 100%);
  }
  .masthead {
    position: relative;
    overflow: hidden;
    background:
      radial-gradient(ellipse 80% 130% at 10% -10%, rgba(72, 203, 232, 0.16), transparent 58%),
      radial-gradient(ellipse 65% 120% at 92% 0%, rgba(236, 72, 153, 0.10), transparent 52%),
      radial-gradient(ellipse 55% 100% at 75% 100%, rgba(232, 168, 73, 0.09), transparent 55%),
      linear-gradient(180deg, #0c1622 0%, #080b10 100%);
    border-bottom: 1px solid var(--border);
    padding: 26px 28px 28px;
  }
  .masthead::before {
    content: "";
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(72, 203, 232, 0.035) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(72, 203, 232, 0.035) 1px, transparent 1px);
    background-size: 36px 36px;
    mask-image: linear-gradient(180deg, rgba(0,0,0,0.85), transparent 92%);
    pointer-events: none;
  }
  .masthead-inner {
    position: relative;
    max-width: 1640px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }
  .cd-lockup {
    display: inline-flex;
    align-items: center;
    gap: 13px;
  }
  .cd-logo {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    box-shadow: 0 0 22px rgba(72, 203, 232, 0.22), 0 4px 12px rgba(0, 0, 0, 0.45);
    flex-shrink: 0;
  }
  .cd-wordmark {
    display: flex;
    flex-direction: column;
    line-height: 1.22;
  }
  .cd-company {
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--cd-cyan);
  }
  .cd-sub {
    font-size: 0.72rem;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: var(--muted);
  }
  .hero-row {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    justify-content: space-between;
    gap: 24px;
  }
  .hero-copy {
    max-width: 780px;
  }
  .hero-title {
    margin: 0;
    font-family: "Syne", "Poppins", "Bahnschrift", sans-serif;
    font-weight: 800;
    font-size: clamp(1.85rem, 3vw, 2.65rem);
    letter-spacing: 0.03em;
    line-height: 1.08;
    text-transform: uppercase;
    background: linear-gradient(100deg, #ffffff 0%, #dff5fc 52%, #9adff0 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .hero-title span {
    font-family: "Cormorant Garamond", Georgia, serif;
    font-style: italic;
    font-weight: 600;
    text-transform: none;
    letter-spacing: 0.01em;
    font-size: 0.88em;
    background: linear-gradient(90deg, #f6d28b, #48cbe8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-left: 8px;
  }
  .hero-tagline {
    margin: 8px 0 0;
    color: #c5d3e0;
    font-size: 0.95rem;
    font-weight: 400;
  }
  .hero-tagline em {
    font-family: "Cormorant Garamond", Georgia, serif;
    font-style: italic;
    font-size: 1.14em;
    color: #ffffff;
    margin-right: 4px;
  }
  .stat-cluster {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
  }
  .stat-pill {
    background: rgba(16, 25, 37, 0.78);
    border: 1px solid rgba(72, 203, 232, 0.2);
    border-radius: 12px;
    padding: 8px 16px;
    min-width: 108px;
    backdrop-filter: blur(10px);
  }
  .stat-num {
    display: block;
    font-family: "Syne", "Poppins", sans-serif;
    font-size: 1.25rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.15;
  }
  .stat-lbl {
    font-size: 0.68rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--cd-cyan);
    font-weight: 600;
  }
  .toolbar {
    position: sticky;
    top: 0;
    z-index: 30;
    background: rgba(8, 11, 16, 0.86);
    backdrop-filter: blur(18px);
    border-bottom: 1px solid var(--border);
    padding: 12px 28px;
  }
  .toolbar-inner {
    max-width: 1640px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    align-items: center;
    justify-content: space-between;
  }
  .active-count {
    color: var(--muted);
    font-size: 0.82rem;
    font-weight: 500;
    letter-spacing: 0.02em;
  }
  .controls {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    margin-left: auto;
  }
  .tabs {
    display: inline-flex;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 3px;
    gap: 3px;
  }
  button {
    font: inherit;
    color: var(--text);
    background: transparent;
    border: 1px solid transparent;
    cursor: pointer;
    transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease;
  }
  button:focus-visible, input:focus-visible, select:focus-visible {
    outline: 2px solid var(--cd-cyan);
    outline-offset: 2px;
  }
  .tab-btn {
    padding: 6px 16px;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    color: var(--muted);
  }
  .tab-btn[aria-pressed="true"] {
    background: linear-gradient(180deg, #193449 0%, #122636 100%);
    color: #ffffff;
    border-color: rgba(72, 203, 232, 0.48);
    box-shadow: 0 2px 10px rgba(72, 203, 232, 0.15);
  }
  .search-input, .scope-select {
    background: var(--surface);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 8px 16px;
    font-family: inherit;
    font-size: 0.84rem;
  }
  .search-input:hover, .scope-select:hover {
    border-color: rgba(72, 203, 232, 0.3);
  }
  .search-input {
    min-width: 270px;
    max-width: 390px;
    width: 100%;
  }
  main {
    max-width: 1640px;
    margin: 0 auto;
    padding: 28px;
  }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 22px;
  }
  .card {
    background: linear-gradient(180deg, #121925 0%, #0d121b 100%);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    display: flex;
    flex-direction: column;
    transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
  }
  .card:hover {
    transform: translateY(-3px);
    border-color: var(--border-strong);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45), 0 0 0 1px rgba(72, 203, 232, 0.12);
  }
  .thumb-wrap {
    position: relative;
    aspect-ratio: 16 / 9;
    background: #06080c;
    overflow: hidden;
    cursor: pointer;
  }
  .thumb-wrap img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    transition: transform 0.35s ease;
  }
  .card:hover .thumb-wrap img {
    transform: scale(1.025);
  }
  .thumb-placeholder {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    text-align: center;
    color: var(--muted);
    font-size: 0.85rem;
  }
  .media-badge {
    position: absolute;
    bottom: 9px;
    right: 9px;
    background: rgba(9, 14, 22, 0.84);
    border: 1px solid rgba(72, 203, 232, 0.35);
    color: #e6f6fb;
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 3px 9px;
    border-radius: 999px;
    backdrop-filter: blur(8px);
  }
  .card-body {
    padding: 15px 18px 17px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    flex: 1;
  }
  .card-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
  }
  .card-title {
    margin: 0;
    font-size: 0.98rem;
    font-weight: 600;
    letter-spacing: 0.025em;
    color: #ffffff;
  }
  .scope-pill {
    font-size: 0.68rem;
    font-weight: 500;
    letter-spacing: 0.04em;
    color: var(--cd-cyan);
    background: rgba(25, 52, 73, 0.55);
    border: 1px solid rgba(72, 203, 232, 0.22);
    padding: 2px 9px;
    border-radius: 999px;
    white-space: nowrap;
  }
  .mood {
    margin: 0;
    color: #c4d0de;
    font-family: "Cormorant Garamond", Georgia, serif;
    font-style: italic;
    font-size: 1.02rem;
    line-height: 1.38;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .swatches {
    display: flex;
    gap: 6px;
    align-items: center;
    margin-top: auto;
    padding-top: 8px;
  }
  .swatch {
    width: 20px;
    height: 20px;
    border-radius: 5px;
    border: 1px solid rgba(255,255,255,0.24);
    flex-shrink: 0;
  }
  .card-actions {
    display: flex;
    gap: 7px;
    margin-left: auto;
  }
  .btn-sm {
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    padding: 4px 11px;
    border-radius: 7px;
    background: var(--surface);
    border: 1px solid var(--border);
  }
  .btn-sm:hover {
    background: var(--cd-cyan-soft);
    border-color: var(--cd-cyan);
    color: #fff;
  }
  .empty {
    text-align: center;
    padding: 64px 20px;
    color: var(--muted);
  }
  dialog {
    background: var(--panel);
    color: var(--text);
    border: 1px solid var(--border-strong);
    border-radius: 16px;
    max-width: 1080px;
    width: calc(100% - 32px);
    max-height: 90vh;
    padding: 0;
    overflow: hidden;
    box-shadow: 0 24px 64px rgba(0, 0, 0, 0.75);
  }
  dialog::backdrop {
    background: rgba(4, 7, 12, 0.84);
    backdrop-filter: blur(7px);
  }
  .modal-inner {
    display: flex;
    flex-direction: column;
    max-height: 90vh;
    overflow-y: auto;
  }
  .modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 24px;
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    background: var(--panel);
    z-index: 5;
  }
  .modal-header h2 { margin: 0; font-size: 1.2rem; letter-spacing: 0.03em; }
  .modal-body {
    padding: 24px;
    display: grid;
    gap: 20px;
  }
  .modal-visuals {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 14px;
  }
  .modal-visuals figure {
    margin: 0;
    background: #07080b;
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
  }
  .modal-visuals img {
    width: 100%;
    display: block;
  }
  .modal-visuals figcaption {
    padding: 7px 12px;
    font-size: 0.75rem;
    color: var(--muted);
  }
  .palette-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }
  .palette-chip {
    display: flex;
    align-items: center;
    gap: 8px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 6px 11px;
    font-size: 0.8rem;
  }
  pre.packet {
    margin: 0;
    background: #080a0f;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px;
    overflow-x: auto;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.83rem;
    white-space: pre-wrap;
    color: #dfe5f0;
  }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { transition: none !important; }
  }
</style>
</head>
<body>
<div class="prism-bar"></div>
<header class="masthead">
  <div class="masthead-inner">
    <div class="cd-lockup">
      <img class="cd-logo" src="data:image/webp;base64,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" alt="Collaborative Dynamics emblem">
      <div class="cd-wordmark">
        <span class="cd-company">Collaborative Dynamics</span>
        <span class="cd-sub">We Speak AI · Visual Identity Systems</span>
      </div>
    </div>
    <div class="hero-row">
      <div class="hero-copy">
        <h1 class="hero-title">Bloomfield <span>Scrapbook</span></h1>
        <p class="hero-tagline"><em>Make it unmistakable.</em> Explore generative theme packets, 16:9 semantic beacons, and atmospheric plates—ready to inspect or copy straight into your studio.</p>
      </div>
      <div class="stat-cluster" aria-label="Vault totals">
        <div class="stat-pill"><span class="stat-num" id="totalThemes">0</span><span class="stat-lbl">Themes</span></div>
        <div class="stat-pill"><span class="stat-num" id="totalLabels">0</span><span class="stat-lbl">Labels</span></div>
        <div class="stat-pill"><span class="stat-num" id="totalBgs">0</span><span class="stat-lbl">Backgrounds</span></div>
      </div>
    </div>
  </div>
</header>
<nav class="toolbar" aria-label="Scrapbook filters">
  <div class="toolbar-inner">
    <span class="active-count" id="stats"></span>
    <div class="controls">
      <div class="tabs" role="group" aria-label="Collection view">
        <button type="button" class="tab-btn" data-view="themes" aria-pressed="true">Themes</button>
        <button type="button" class="tab-btn" data-view="labels" aria-pressed="false">Labels</button>
        <button type="button" class="tab-btn" data-view="backgrounds" aria-pressed="false">Backgrounds</button>
      </div>
      <select id="scopeFilter" class="scope-select" aria-label="Filter by scope">
        <option value="">All collections</option>
      </select>
      <input type="search" id="searchInput" class="search-input" placeholder="Search mood, motif, hex, font, name..." aria-label="Search Scrapbook">
    </div>
  </div>
</nav>
<main>
  <div class="grid" id="grid"></div>
  <div class="empty" id="emptyState" hidden>No matching items in this view.</div>
</main>
<dialog id="inspector" aria-labelledby="modalTitle">
  <div class="modal-inner">
    <div class="modal-header">
      <h2 id="modalTitle">Theme Inspector</h2>
      <div style="display:flex;gap:8px;">
        <button type="button" class="btn-sm" id="modalCopyBtn">Copy Theme Packet</button>
        <button type="button" class="btn-sm" id="modalCloseBtn">Close</button>
      </div>
    </div>
    <div class="modal-body" id="modalBody"></div>
  </div>
</dialog>
<script id="scrapbookData" type="application/json">__SCRAPBOOK_JSON__</script>
<script>
(() => {
  const DATA = JSON.parse(document.getElementById('scrapbookData').textContent);
  const grid = document.getElementById('grid');
  const emptyState = document.getElementById('emptyState');
  const stats = document.getElementById('stats');
  const scopeFilter = document.getElementById('scopeFilter');
  const searchInput = document.getElementById('searchInput');
  const dialog = document.getElementById('inspector');
  const modalTitle = document.getElementById('modalTitle');
  const modalBody = document.getElementById('modalBody');
  const modalCopyBtn = document.getElementById('modalCopyBtn');
  const modalCloseBtn = document.getElementById('modalCloseBtn');

  document.getElementById('totalThemes').textContent = DATA.themes.length;
  document.getElementById('totalLabels').textContent = DATA.labels.length;
  document.getElementById('totalBgs').textContent = DATA.backgrounds.length;

  let currentView = 'themes';
  let activePacket = '';

  const scopes = [...new Set(DATA.themes.map(t => t.scope).filter(Boolean))].sort();
  for (const s of scopes) {
    const opt = document.createElement('option');
    opt.value = s;
    opt.textContent = s;
    scopeFilter.appendChild(opt);
  }

  function esc(s) {
    const d = document.createElement('div');
    d.textContent = s || '';
    return d.innerHTML;
  }

  async function copyText(text, btn) {
    try {
      await navigator.clipboard.writeText(text);
      const prev = btn.textContent;
      btn.textContent = 'Copied!';
      setTimeout(() => { btn.textContent = prev; }, 1400);
    } catch (_) {}
  }

  function openTheme(theme) {
    modalTitle.textContent = theme.name;
    activePacket = theme.raw;
    modalCopyBtn.hidden = false;
    let visuals = '';
    if (theme.bg || theme.label) {
      visuals = '<div class="modal-visuals">';
      if (theme.bg) {
        visuals += `<figure><img src="${encodeURI(theme.bg)}" alt="${esc(theme.name)} background"><figcaption>Background — ${esc(theme.bg)}</figcaption></figure>`;
      }
      if (theme.label) {
        visuals += `<figure><img src="${encodeURI(theme.label)}" alt="${esc(theme.name)} label"><figcaption>Showcase Label — ${esc(theme.label)}</figcaption></figure>`;
      }
      visuals += '</div>';
    }
    let chips = '';
    if (theme.palette && theme.palette.length) {
      chips = '<div class="palette-row">' + theme.palette.map(c =>
        `<div class="palette-chip"><span class="swatch" style="background:${esc(c.hex)}"></span><strong>${esc(c.role)}</strong> <code>${esc(c.hex)}</code> ${c.note ? '<span style="color:var(--muted)">' + esc(c.note) + '</span>' : ''}</div>`
      ).join('') + '</div>';
    }
    modalBody.innerHTML = `${visuals}${chips}<pre class="packet">${esc(theme.raw)}</pre>`;
    dialog.showModal();
  }

  function openMedia(item, kindLabel) {
    modalTitle.textContent = item.title;
    activePacket = '';
    modalCopyBtn.hidden = true;
    const themeNote = item.theme ? `<p style="margin:0;color:var(--muted)">Paired theme: <strong>${esc(item.theme)}</strong></p>` : '';
    modalBody.innerHTML = `<div class="modal-visuals"><figure><img src="${encodeURI(item.path)}" alt="${esc(item.title)}"><figcaption>${esc(kindLabel)} — ${esc(item.path)}</figcaption></figure></div>${themeNote}`;
    dialog.showModal();
  }

  modalCopyBtn.addEventListener('click', () => { if (activePacket) copyText(activePacket, modalCopyBtn); });
  modalCloseBtn.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (e) => { if (e.target === dialog) dialog.close(); });

  function render() {
    const q = searchInput.value.trim().toLowerCase();
    const sc = scopeFilter.value;
    scopeFilter.hidden = currentView !== 'themes';
    grid.innerHTML = '';

    if (currentView === 'themes') {
      const filtered = DATA.themes.filter(t => {
        if (sc && t.scope !== sc) return false;
        if (!q) return true;
        return t.search.includes(q);
      });
      stats.textContent = sc || q
        ? `Showing ${filtered.length} of ${DATA.themes.length} themes`
        : `Showing all ${DATA.themes.length} curated themes`;
      emptyState.hidden = filtered.length > 0;
      for (const t of filtered) {
        const card = document.createElement('article');
        card.className = 'card';
        const imgSrc = t.bg || t.label;
        const badge = (t.bg && t.label) ? '<span class="media-badge">BG + Label</span>' : (t.label && !t.bg ? '<span class="media-badge">Label</span>' : '');
        const gradient = t.palette.length >= 2 ? `linear-gradient(135deg, ${t.palette[0].hex}, ${t.palette[1].hex})` : '#141822';
        const thumbHtml = imgSrc
          ? `<img src="${encodeURI(imgSrc)}" loading="lazy" alt="${esc(t.name)} preview">${badge}`
          : `<div class="thumb-placeholder" style="background:${gradient}"><span>${esc(t.motif || t.mood || t.name)}</span></div>`;
        const swatchHtml = t.palette.slice(0, 5).map(c =>
          `<span class="swatch" style="background:${esc(c.hex)}" title="${esc(c.role + ' ' + c.hex)}"></span>`
        ).join('');
        card.innerHTML = `
          <div class="thumb-wrap">${thumbHtml}</div>
          <div class="card-body">
            <div class="card-head">
              <h2 class="card-title">${esc(t.name)}</h2>
              <span class="scope-pill">${esc(t.scope)}</span>
            </div>
            <p class="mood">${esc(t.mood || t.motif)}</p>
            <div class="swatches">
              ${swatchHtml}
              <div class="card-actions">
                <button type="button" class="btn-sm inspect-btn">Inspect</button>
                <button type="button" class="btn-sm copy-btn">Copy</button>
              </div>
            </div>
          </div>`;
        card.querySelector('.thumb-wrap').addEventListener('click', () => openTheme(t));
        card.querySelector('.inspect-btn').addEventListener('click', () => openTheme(t));
        card.querySelector('.copy-btn').addEventListener('click', (e) => copyText(t.raw, e.currentTarget));
        grid.appendChild(card);
      }
    } else {
      const sourceList = currentView === 'labels' ? DATA.labels : DATA.backgrounds;
      const kindName = currentView === 'labels' ? 'Label' : 'Background';
      const filtered = sourceList.filter(item => !q || item.search.includes(q));
      stats.textContent = q
        ? `Showing ${filtered.length} of ${sourceList.length} ${currentView}`
        : `Showing all ${sourceList.length} ${currentView}`;
      emptyState.hidden = filtered.length > 0;
      for (const item of filtered) {
        const card = document.createElement('article');
        card.className = 'card';
        card.innerHTML = `
          <div class="thumb-wrap">
            <img src="${encodeURI(item.path)}" loading="lazy" alt="${esc(item.title)}">
            ${item.theme ? `<span class="media-badge">${esc(item.theme)}</span>` : ''}
          </div>
          <div class="card-body">
            <div class="card-head">
              <h2 class="card-title">${esc(item.title)}</h2>
              <span class="scope-pill">${esc(item.source)}</span>
            </div>
          </div>`;
        card.querySelector('.thumb-wrap').addEventListener('click', () => openMedia(item, kindName));
        grid.appendChild(card);
      }
    }
  }

  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
      currentView = btn.dataset.view;
      render();
    });
  });
  scopeFilter.addEventListener('change', render);
  searchInput.addEventListener('input', render);
  render();
})();
</script>
</body>
</html>
"""

def build_gallery(root: Path, output: Path | None = None) -> dict:
    root = checked_path(root)
    if not root.is_dir():
        raise ValueError("Library must be an existing directory")
    target = checked_path(output) if output else checked_path(root / GALLERY_NAME)
    warnings = []
    managed = managed_index(root, warnings=warnings)
    docs = list(documents(root, warnings=warnings, managed=managed))

    themes_data = []
    labels_data = []
    backgrounds_data = []
    claimed_media = set()

    for doc in sorted(docs, key=lambda d: d["name"].casefold()):
        if not doc["is_theme"]:
            continue
        fields = _parse_theme_fields(doc["text"])
        bg_rel, lbl_rel = None, None
        col = doc.get("collection")
        if col and managed.get(col):
            entry = revision_entry(managed[col])
            if entry:
                rev_base = f"{col}/Revisions/{entry['id']}/"
                for row in entry["files"]:
                    if Path(row["path"]).suffix.casefold() in IMAGE_MEDIA:
                        full_rel = rev_base + row["path"]
                        claimed_media.add(full_rel)
                        if "label" in Path(row["path"]).stem.casefold() and lbl_rel is None:
                            lbl_rel = full_rel
                        elif bg_rel is None:
                            bg_rel = full_rel
                        elif lbl_rel is None:
                            lbl_rel = full_rel
        else:
            phrase = normalize(doc["name"])
            for p in walk_files(root, warnings=warnings):
                rel = p.relative_to(root).as_posix()
                if p.suffix.casefold() in IMAGE_MEDIA and visible_current(rel, managed) and phrase and phrase in normalize(p.stem):
                    claimed_media.add(rel)
                    if "label" in p.parent.name.casefold() or "label" in p.stem.casefold():
                        if lbl_rel is None:
                            lbl_rel = rel
                    elif bg_rel is None:
                        bg_rel = rel

        if bg_rel:
            backgrounds_data.append({"title": doc["name"], "path": bg_rel, "theme": doc["name"], "source": "Theme Background",
                                     "search": f"{doc['name']} {fields['mood']} {fields['motif']} {fields['tags']}".lower()})
        if lbl_rel:
            labels_data.append({"title": doc["name"], "path": lbl_rel, "theme": doc["name"], "source": "Theme Label",
                                "search": f"{doc['name']} {fields['mood']} {fields['motif']} {fields['tags']}".lower()})

        search_blob = " ".join([
            doc["name"], doc.get("scope", ""), fields["mood"], fields["emotion"],
            fields["font"], fields["motif"], fields["tags"], fields["use_case"],
            " ".join(c["hex"] + " " + c["role"] for c in fields["palette"]),
        ]).lower()
        themes_data.append({
            "name": doc["name"],
            "scope": doc.get("scope", ""),
            "state": doc.get("state", ""),
            "path": doc["path"],
            "bg": bg_rel,
            "label": lbl_rel,
            **fields,
            "raw": doc["text"].strip(),
            "search": search_blob,
        })

    for p in walk_files(root, warnings=warnings):
        rel = p.relative_to(root).as_posix()
        if p.suffix.casefold() not in IMAGE_MEDIA or not visible_current(rel, managed) or rel in claimed_media:
            continue
        top = rel.split("/", 1)[0].casefold()
        item = {"title": p.stem, "path": rel, "theme": "", "source": "Standalone", "search": f"{p.stem} {rel}".lower()}
        if top == "labels" or "label" in p.stem.casefold():
            labels_data.append(item)
        else:
            backgrounds_data.append(item)

    payload = json.dumps({"themes": themes_data, "labels": labels_data, "backgrounds": backgrounds_data}, ensure_ascii=False).replace("</", "<\\/")
    html_text = GALLERY_TEMPLATE.replace("__SCRAPBOOK_JSON__", payload)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = checked_path(target.with_name(target.name + ".pending-" + uuid.uuid4().hex))
    temp.write_text(html_text, encoding="utf-8", newline="\n")
    temp.replace(target)
    return {
        "status": "generated",
        "gallery": str(target),
        "themes": len(themes_data),
        "labels": len(labels_data),
        "backgrounds": len(backgrounds_data),
        "warnings": warnings,
    }


def _default_bundle_seed() -> Path | None:
    candidate = skill_root().parents[1] / "Scrapbook"
    try:
        resolved = checked_path(candidate)
    except (OSError, ValueError):
        return None
    return resolved if resolved.is_dir() and (resolved / "Collections").is_dir() else None


def init_library(target: Path, seed: Path | None = None, use_auto_seed: bool = True, remember: bool = True) -> dict:
    target = checked_path(target)
    if target.exists() and not target.is_dir():
        raise ValueError(f"Destination exists and is not a directory: {target}")
    target.mkdir(parents=True, exist_ok=True)
    for sub in ("Collections", "Labels", "Backgrounds"):
        checked_path(target / sub).mkdir(exist_ok=True)

    seed_dir = checked_path(seed) if seed else (_default_bundle_seed() if use_auto_seed else None)
    seeded_collections = 0
    seeded_labels = 0
    seeded_backgrounds = 0
    if seed_dir and seed_dir != target:
        if not seed_dir.is_dir():
            raise ValueError(f"Seed Scrapbook directory does not exist: {seed_dir}")
        src_cols = seed_dir / "Collections"
        if src_cols.is_dir():
            for col in sorted(src_cols.iterdir()):
                reject_link(col)
                if not col.is_dir():
                    continue
                dest_col = checked_path(target / "Collections" / col.name, target)
                if not dest_col.exists():
                    for src_file in walk_files(col, strict=True):
                        rel = src_file.relative_to(col)
                        dst_file = checked_path(dest_col / rel, target)
                        dst_file.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src_file, dst_file)
                    seeded_collections += 1
        for folder_name, counter_name in (("Labels", "labels"), ("Backgrounds", "backgrounds")):
            src_sub = seed_dir / folder_name
            if src_sub.is_dir():
                for f in sorted(src_sub.iterdir()):
                    reject_link(f)
                    if f.is_file() and f.suffix.casefold() in MEDIA:
                        dst_f = checked_path(target / folder_name / f.name, target)
                        if not dst_f.exists():
                            shutil.copy2(f, dst_f)
                            if counter_name == "labels":
                                seeded_labels += 1
                            else:
                                seeded_backgrounds += 1
        src_readme = seed_dir / "README.md"
        if src_readme.is_file() and not (target / "README.md").exists():
            reject_link(src_readme)
            shutil.copy2(src_readme, target / "README.md")

    gallery_info = build_gallery(target)
    remembered = False
    if remember:
        try:
            ptr = checked_path(pointer_file())
            ptr.write_text(str(target) + "\n", encoding="utf-8", newline="\n")
            remembered = True
        except OSError:
            remembered = False

    return {
        "status": "initialized",
        "library": str(target),
        "seeded_from": str(seed_dir) if seed_dir and seed_dir != target else None,
        "seeded_collections": seeded_collections,
        "seeded_labels": seeded_labels,
        "seeded_backgrounds": seeded_backgrounds,
        "themes": gallery_info["themes"],
        "labels": gallery_info["labels"],
        "backgrounds": gallery_info["backgrounds"],
        "gallery": gallery_info["gallery"],
        "remembered": remembered,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", help="Existing user-owned Scrapbook directory")
    commands = parser.add_subparsers(dest="command", required=True)

    init_cmd = commands.add_parser("init", help="Initialize or connect a user Scrapbook, optionally seeding from the bundled vault")
    init_cmd.add_argument("target", nargs="?", help="Destination Scrapbook folder (or pass --library)")
    init_cmd.add_argument("--seed", type=Path, help="Explicit starter Scrapbook directory to copy non-destructively")
    init_cmd.add_argument("--empty", action="store_true", help="Create an empty Scrapbook without copying the bundled starter vault")
    init_cmd.add_argument("--no-remember", action="store_true", help="Do not write .scrapbook-path inside the installed skill folder")

    listing = commands.add_parser("list", help="List recognized theme blocks")
    listing.add_argument("--limit", type=int, default=200)
    search = commands.add_parser("search", help="Search Markdown names and text (lexical)")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=30)
    for browse in (listing, search):
        browse.add_argument("--offset", type=int, default=0, help="Continue at next_offset from the previous result")
        browse.add_argument("--scope", help="Exact recorded product/collection scope")
        browse.add_argument("--state", choices=[*sorted(STATES), "unrecorded", "complete", "incomplete"])
    search.add_argument("--kind", choices=["theme", "note", "media", "capture"])

    showing = commands.add_parser("show", help="Read an exact theme name or relative Markdown path")
    showing.add_argument("selector")

    gallery_cmd = commands.add_parser("gallery", help="Generate or refresh offline Gallery.html inside the Scrapbook")
    gallery_cmd.add_argument("--output", type=Path, help="Optional alternate HTML output path")

    quick_save = commands.add_parser("save", help="Save or update a theme packet, inferring theme/collection/scope automatically")
    quick_save.add_argument("--source", type=Path, required=True, help="Markdown theme packet or folder containing it")
    quick_save.add_argument("--asset", type=Path, action="append", default=[], help="Background, label, or companion media; repeat as needed")
    quick_save.add_argument("--scope", help="Optional scope (defaults to existing scope or 'Studio')")
    quick_save.add_argument("--collection", help="Optional collection folder name")
    quick_save.add_argument("--theme", help="Optional explicit theme name override")
    quick_save.add_argument("--state", choices=sorted(STATES), default="working")
    quick_save.add_argument("--note", default="")
    quick_save.add_argument("--evidence", default="")

    saving = commands.add_parser("capture", help="Copy a source into a new collection, preserving originals")
    saving.add_argument("--source", type=Path, required=True)
    saving.add_argument("--collection", required=True)
    saving.add_argument("--kind", choices=["source", "reference", "variant", "application"], default="reference")
    saving.add_argument("--theme", default="")
    saving.add_argument("--note", default="")
    saving.add_argument("--parent", default="")

    managed = commands.add_parser("sync-theme", help="Create or update one stable theme identity with immutable revisions")
    managed.add_argument("--source", type=Path, required=True, help="Markdown theme record or folder containing it")
    managed.add_argument("--collection", required=True, help="Stable collection name, reused for edits")
    managed.add_argument("--theme", required=True, help="Exact theme name in the Markdown block")
    managed.add_argument("--scope", required=True, help="Product or other identity scope")
    managed.add_argument("--asset", type=Path, action="append", default=[], help="Additional image/media; repeat as needed")
    managed.add_argument("--state", choices=sorted(STATES), default="working")
    managed.add_argument("--note", default="")
    managed.add_argument("--evidence", default="", help="Approval or implementation evidence pointer, when claimed")

    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            raw_target = args.target or args.library
            if not raw_target:
                raise ValueError("Pass a destination path to 'init <path>' or '--library <path>'.")
            result = init_library(Path(raw_target), seed=args.seed, use_auto_seed=not args.empty, remember=not args.no_remember)
        else:
            root = library_path(args.library)
            if args.command in {"search", "list"}:
                if args.limit < 1:
                    raise ValueError("Limit must be positive.")
                result = discover(root, getattr(args, "query", None), args.limit, args.offset, getattr(args, "kind", None), args.scope, args.state)
            elif args.command == "show":
                result = show(root, args.selector)
            elif args.command == "gallery":
                result = build_gallery(root, args.output)
            elif args.command == "save":
                result = save_theme(root, args.source, args.asset, args.scope, args.collection, args.theme, args.state, args.note, args.evidence)
            elif args.command == "capture":
                result = capture(root, args.source, args.collection, args.kind, args.theme, args.note, args.parent)
            else:
                if args.state in {"owner-approved", "implemented", "rejected"} and not args.evidence.strip():
                    raise ValueError("That state needs an evidence pointer; otherwise use working or retained.")
                result = sync_theme(root, args.source, args.collection, args.theme, args.scope,
                                    args.asset, args.state, args.note, args.evidence)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
