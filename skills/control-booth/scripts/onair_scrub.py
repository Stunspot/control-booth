#!/usr/bin/env python3
"""Deterministic on-air secret, PII, home-path, and billing scrubber (stdlib only)."""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Iterable

sys.dont_write_bytecode = True

MAX_SCAN_BYTES = 5_000_000
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".control-booth"}

PEM_BEGIN_RE = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
PEM_END_RE = re.compile(r"-----END [A-Z0-9 ]*PRIVATE KEY-----")

PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    ("anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b"), "<REDACTED:ANTHROPIC_KEY>"),
    ("openai_key", re.compile(r"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}\b"), "<REDACTED:OPENAI_KEY>"),
    ("github_token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}\b"), "<REDACTED:GITHUB_TOKEN>"),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"), "<REDACTED:GOOGLE_KEY>"),
    ("aws_access_key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), "<REDACTED:AWS_KEY>"),
    ("stripe_key", re.compile(r"\b(?:sk|rk)_(?:live|test)_[0-9A-Za-z]{16,}\b"), "<REDACTED:STRIPE_KEY>"),
    ("slack_token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b"), "<REDACTED:SLACK_TOKEN>"),
    ("discord_webhook", re.compile(r"https?://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9_-]+"), "<REDACTED:DISCORD_WEBHOOK>"),
    ("discord_bot_token", re.compile(r"\b[MNO][A-Za-z\d]{23,28}\.[A-Za-z\d_-]{6}\.[A-Za-z\d_-]{27,}\b"), "<REDACTED:DISCORD_TOKEN>"),
    ("twitch_stream_key", re.compile(r"\blive_\d{6,}_[A-Za-z0-9]{20,}\b"), "<REDACTED:TWITCH_STREAM_KEY>"),
    ("roblox_cookie", re.compile(r"_\|WARNING:-DO-NOT-SHARE-THIS\.--[^\s\"'`]+"), "<REDACTED:ROBLOSECURITY>"),
    # HTTP headers and JSON-quoted Authorization: Bearer/Basic headers
    ("bearer_header", re.compile(r"(?i)([\"']?Authorization[\"']?\s*:\s*[\"']?(?:Bearer|Basic)\s+)([A-Za-z0-9._~+/=-]{12,})"), r"\1<REDACTED:AUTH_TOKEN>"),
    # Quoted secret values (including spaces inside quotes) and hyphenated keys like "x-api-key"
    ("secret_assignment_quoted", re.compile(r"(?i)([\"']?)([A-Z0-9_-]*(?:API[_-]?KEY|SECRET|TOKEN|PASSWORD|PASSWD|PRIVATE[_-]?KEY|ROBLOSECURITY)[A-Z0-9_-]*)(\1\s*[:=]\s*)([\"'])([^\"'\r\n]{8,})(\4)"), r"\1\2\3\4<REDACTED:SECRET>\6"),
    # Unquoted secret values
    ("secret_assignment", re.compile(r"(?i)([\"']?)([A-Z0-9_-]*(?:API[_-]?KEY|SECRET|TOKEN|PASSWORD|PASSWD|PRIVATE[_-]?KEY|ROBLOSECURITY)[A-Z0-9_-]*)(\1\s*[:=]\s*)([^\s\"'`,}\]]{8,})"), r"\1\2\3<REDACTED:SECRET>"),
    ("jwt_token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"), "<REDACTED:JWT>"),
    # Quoted bare home paths (handles spaced usernames inside quotes anywhere on a line without over-consuming unquoted prose)
    ("windows_user_path", re.compile(r"(?i)(?P<q>[\"'`])[A-Z]:(?:\\\\|\\|/)Users(?:\\\\|\\|/)[^\\/\r\n\"'`<>|]+(?=(?P=q))"), r"\g<q><USER_HOME>"),
    ("wsl_or_gitbash_user_path", re.compile(r"(?i)(?P<q>[\"'`])/(?:mnt/)?[a-z]/Users/[^/\r\n\"'`<>|]+(?=(?P=q))"), r"\g<q><USER_HOME>"),
    ("macos_user_path", re.compile(r"(?P<q>[\"'`])/Users/[^/\r\n\"'`<>|]+(?=(?P=q))"), r"\g<q><USER_HOME>"),
    ("linux_user_path", re.compile(r"(?P<q>[\"'`])/home/[^/\r\n\"'`<>|]+(?=(?P=q))"), r"\g<q><USER_HOME>"),
    # Unquoted home paths (spaced usernames before separator, PowerShell/CMD '>' prompt, or true EOL; single-token mid-prose)
    ("windows_user_path", re.compile(r"(?i)\b[A-Z]:(?:\\\\|\\|/)Users(?:\\\\|\\|/)(?:[^\\/\r\n\"'`<>|]+(?=(?:\\\\|\\|/|>))|[^\\/\r\n\"'`<>|]+(?=\s*[\"'`,}\]]*$)|[^\\/\s\"'`<>|]+)"), "<USER_HOME>"),
    # WSL (/mnt/<drive>/Users/<name>) and Git Bash (/<drive>/Users/<name>) home paths
    ("wsl_or_gitbash_user_path", re.compile(r"(?i)(?<![A-Za-z0-9_])/(?:mnt/)?[a-z]/Users/(?:[^/\r\n\"'`<>|]+(?=[/>])|[^/\r\n\"'`<>|]+(?=\s*[\"'`,}\]]*$)|[^/\s\"'`<>|]+)"), "<USER_HOME>"),
    ("macos_user_path", re.compile(r"(?<![A-Za-z0-9_])/Users/(?:[^/\r\n\"'`<>|]+(?=[/>])|[^/\r\n\"'`<>|]+(?=\s*[\"'`,}\]]*$)|[^/\s\"'`<>|]+)"), "<USER_HOME>"),
    ("linux_user_path", re.compile(r"(?<![A-Za-z0-9_])/home/(?:[^/\r\n\"'`<>|]+(?=[/>])|[^/\r\n\"'`<>|]+(?=\s*[\"'`,}\]]*$)|[^/\s\"'`<>|]+)"), "<USER_HOME>"),
    ("private_lan_ip", re.compile(r"\b(?:192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"), "<REDACTED:LAN_IP>"),
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "<REDACTED:EMAIL>"),
]

ENTROPY_CANDIDATE = re.compile(r"(?<![A-Za-z0-9_.-])([A-Za-z0-9+/_-]{32,})(?![A-Za-z0-9_.-])")
PURE_HEX = re.compile(r"^[0-9a-fA-F]+$")
SAFE_PLACEHOLDERS = {"true", "false", "none", "null", "example", "changeme", "your_key_here", "placeholder", "redacted"}


def shannon_entropy(value: str) -> float:
    if not value:
        return 0.0
    counts: dict[str, int] = {}
    for ch in value:
        counts[ch] = counts.get(ch, 0) + 1
    length = len(value)
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


def redact_summary(raw: str) -> str:
    """Zero-leak finding summary: never reveals prefix, suffix, username, or password characters."""
    return f"<redacted:{len(raw)}chars>"


def _looks_like_high_entropy_secret(token: str) -> bool:
    if "/" in token:
        return False
    if PURE_HEX.match(token) and len(token) in (32, 40, 64):
        return False
    classes = sum([
        any(c.islower() for c in token),
        any(c.isupper() for c in token),
        any(c.isdigit() for c in token),
    ])
    if classes < 3:
        return False
    return shannon_entropy(token) >= 4.4


def _decode_text_bytes(raw: bytes) -> str | None:
    """Decode UTF-16 BOM (PowerShell logs), UTF-8 BOM, or UTF-8 text; return None for true binary."""
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        try:
            return raw.decode("utf-16")
        except UnicodeError:
            return raw.decode("utf-16", errors="replace")
    if raw.startswith(b"\xef\xbb\xbf"):
        body = raw[3:]
        if b"\x00" in body:
            return None
        return body.decode("utf-8", errors="replace")
    if b"\x00" in raw:
        sample = raw[:256]
        if len(sample) >= 8 and len(sample) % 2 == 0:
            odd_zeros = sum(1 for i in range(1, len(sample), 2) if sample[i] == 0)
            even_printable = sum(1 for i in range(0, len(sample), 2) if sample[i] in (9, 10, 13) or 32 <= sample[i] <= 126)
            pairs = len(sample) // 2
            if odd_zeros / pairs >= 0.85 and even_printable / pairs >= 0.85:
                return raw.decode("utf-16-le", errors="replace")
        return None
    return raw.decode("utf-8", errors="replace")


def scrub_text(text: str, source: str = "<stdin>", allow_emails: set[str] | None = None) -> tuple[str, list[dict]]:
    allow_emails_cf = {e.casefold() for e in (allow_emails or set())}
    findings: list[dict] = []
    out_lines: list[str] = []
    in_pem_block = False

    for lineno, line in enumerate(text.splitlines(keepends=True), 1):
        if line.endswith("\r\n"):
            body, nl = line[:-2], "\r\n"
        elif line.endswith("\n"):
            body, nl = line[:-1], "\n"
        elif line.endswith("\r"):
            body, nl = line[:-1], "\r"
        else:
            body, nl = line, ""

        if in_pem_block:
            if PEM_END_RE.search(body):
                in_pem_block = False
                out_lines.append(f"<REDACTED:PRIVATE_KEY_END>{nl}")
            else:
                out_lines.append(f"<REDACTED:PRIVATE_KEY_BODY>{nl}")
            continue

        if PEM_BEGIN_RE.search(body):
            findings.append({"source": source, "line": lineno, "rule": "private_key_block", "preview": redact_summary(body.strip())})
            if not PEM_END_RE.search(body):
                in_pem_block = True
            out_lines.append(f"<REDACTED:PRIVATE_KEY_BLOCK>{nl}")
            continue

        current = body
        for rule, regex, replacement in PATTERNS:
            def _replace(match: re.Match[str], _rule: str = rule, _repl: str = replacement) -> str:
                matched = match.group(0)
                if _rule == "email_address" and matched.casefold() in allow_emails_cf:
                    return matched
                if _rule == "secret_assignment_quoted":
                    secret_val = match.group(5)
                    if secret_val.startswith("<REDACTED") or secret_val.strip().lower() in SAFE_PLACEHOLDERS:
                        return matched
                    findings.append({"source": source, "line": lineno, "rule": "secret_assignment", "preview": redact_summary(secret_val)})
                elif _rule == "secret_assignment":
                    secret_val = match.group(4)
                    if secret_val.startswith("<REDACTED") or secret_val.strip().lower() in SAFE_PLACEHOLDERS:
                        return matched
                    findings.append({"source": source, "line": lineno, "rule": "secret_assignment", "preview": redact_summary(secret_val)})
                elif _rule == "bearer_header":
                    secret_val = match.group(2)
                    if secret_val.startswith("<REDACTED"):
                        return matched
                    findings.append({"source": source, "line": lineno, "rule": _rule, "preview": redact_summary(secret_val)})
                else:
                    findings.append({"source": source, "line": lineno, "rule": _rule, "preview": redact_summary(matched)})
                return match.expand(_repl)

            current = regex.sub(_replace, current)

        def _entropy_replace(match: re.Match[str]) -> str:
            tok = match.group(1)
            if tok.startswith("REDACTED") or not _looks_like_high_entropy_secret(tok):
                return tok
            findings.append({"source": source, "line": lineno, "rule": "high_entropy_token", "preview": redact_summary(tok)})
            return "<REDACTED:HIGH_ENTROPY>"

        current = ENTROPY_CANDIDATE.sub(_entropy_replace, current)
        out_lines.append(current + nl)

    return "".join(out_lines), findings


def iter_targets(paths: Iterable[Path]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            for dirpath, dirnames, filenames in os.walk(p):
                dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
                base = Path(dirpath)
                for fname in sorted(filenames):
                    files.append(base / fname)
    return files


def scan_paths(paths: list[Path], allow_emails: set[str] | None = None) -> dict:
    all_findings: list[dict] = []
    scanned = 0
    skipped: list[dict] = []
    unscanned_errors: list[dict] = []
    for fpath in iter_targets(paths):
        try:
            size = fpath.stat().st_size
            if size > MAX_SCAN_BYTES:
                rec = {"path": fpath.name, "reason": "oversized"}
                skipped.append(rec)
                unscanned_errors.append(rec)
                continue
            raw = fpath.read_bytes()
            text = _decode_text_bytes(raw)
            if text is None:
                skipped.append({"path": fpath.name, "reason": "binary"})
                continue
        except OSError as exc:
            reason = exc.strerror or exc.__class__.__name__
            rec = {"path": fpath.name, "reason": f"read_error:{reason}"}
            skipped.append(rec)
            unscanned_errors.append(rec)
            continue
        scanned += 1
        _, hits = scrub_text(text, source=fpath.name, allow_emails=allow_emails)
        all_findings.extend(hits)
    clean = (len(all_findings) == 0) and (scanned > 0) and (len(unscanned_errors) == 0)
    return {
        "clean": clean,
        "scanned_files": scanned,
        "finding_count": len(all_findings),
        "findings": all_findings[:100],
        "skipped": skipped,
        "unscanned_error_count": len(unscanned_errors),
    }


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", newline="")
        except (OSError, ValueError):
            pass
    parser = argparse.ArgumentParser(description="Deterministic on-air secret, PII, and path scrubber")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Exit 0 if clean, 2 if sensitive data found or unscanned")
    mode.add_argument("--redact", action="store_true", help="Emit scrubbed text")
    parser.add_argument("paths", nargs="*", help="Files or directories to scan/redact")
    parser.add_argument("--stdin", action="store_true", help="Read input text from stdin")
    parser.add_argument("--out", help="Optional output file for --redact")
    parser.add_argument("--allow-email", action="append", default=[], help="Allowlist specific non-sensitive public email")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary (default for --check)")
    args = parser.parse_args(argv)

    allow_emails = set(args.allow_email)

    if args.stdin:
        if hasattr(sys.stdin, "buffer"):
            try:
                raw_in = sys.stdin.buffer.read()
            except OSError as exc:
                print(json.dumps({"error": f"read_error:{exc.strerror or exc.__class__.__name__}", "path": "<stdin>"}), file=sys.stderr)
                return 1
            text = _decode_text_bytes(raw_in)
            if text is None:
                if args.redact:
                    print(json.dumps({"error": "Cannot redact binary input"}), file=sys.stderr)
                    return 1
                report = {
                    "clean": False,
                    "scanned_files": 0,
                    "finding_count": 0,
                    "findings": [],
                    "skipped": [{"path": "<stdin>", "reason": "binary"}],
                    "unscanned_error_count": 1,
                }
                print(json.dumps(report, indent=2))
                return 2
        else:
            try:
                text = sys.stdin.read()
            except OSError as exc:
                print(json.dumps({"error": f"read_error:{exc.strerror or exc.__class__.__name__}", "path": "<stdin>"}), file=sys.stderr)
                return 1
        scrubbed, findings = scrub_text(text, source="<stdin>", allow_emails=allow_emails)
        if args.redact:
            if args.out:
                try:
                    Path(args.out).write_text(scrubbed, encoding="utf-8", newline="")
                except OSError as exc:
                    print(json.dumps({"error": f"write_error:{exc.strerror or exc.__class__.__name__}", "path": Path(args.out).name}), file=sys.stderr)
                    return 1
                if args.json:
                    print(json.dumps({"redacted_file": Path(args.out).name, "finding_count": len(findings)}, indent=2))
            else:
                sys.stdout.write(scrubbed)
            return 0
        report = {
            "clean": len(findings) == 0,
            "scanned_files": 1,
            "finding_count": len(findings),
            "findings": findings[:100],
            "skipped": [],
            "unscanned_error_count": 0,
        }
        print(json.dumps(report, indent=2))
        return 0 if report["clean"] else 2

    if not args.paths:
        parser.error("Provide at least one path or use --stdin")

    target_paths = [Path(p) for p in args.paths]
    missing = [p.name for p in target_paths if not p.exists()]
    if missing:
        print(json.dumps({"error": "missing paths", "missing": missing}), file=sys.stderr)
        return 1

    if args.redact:
        if len(target_paths) != 1 or not target_paths[0].is_file():
            parser.error("--redact with path expects a single file (or use --stdin)")
        try:
            raw_bytes = target_paths[0].read_bytes()
        except OSError as exc:
            print(json.dumps({"error": f"read_error:{exc.strerror or exc.__class__.__name__}", "path": target_paths[0].name}), file=sys.stderr)
            return 1
        decoded = _decode_text_bytes(raw_bytes)
        if decoded is None:
            print(json.dumps({"error": "Cannot redact binary file"}), file=sys.stderr)
            return 1
        scrubbed, findings = scrub_text(decoded, source=target_paths[0].name, allow_emails=allow_emails)
        if args.out:
            try:
                Path(args.out).write_text(scrubbed, encoding="utf-8", newline="")
            except OSError as exc:
                print(json.dumps({"error": f"write_error:{exc.strerror or exc.__class__.__name__}", "path": Path(args.out).name}), file=sys.stderr)
                return 1
            if args.json:
                print(json.dumps({"redacted_file": Path(args.out).name, "finding_count": len(findings)}, indent=2))
        else:
            sys.stdout.write(scrubbed)
        return 0

    report = scan_paths(target_paths, allow_emails=allow_emails)
    print(json.dumps(report, indent=2))
    return 0 if report["clean"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
