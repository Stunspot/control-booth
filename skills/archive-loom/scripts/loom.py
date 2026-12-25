#!/usr/bin/env python3
"""Archive Loom explicit local command line. Standard output is UTF-8 JSON."""
from __future__ import annotations
import argparse
import importlib.util
import json
from pathlib import Path
import sys
# Explicit extended Windows paths let importlib find adjacent modules after deep extraction.
_module_dir = str(Path(__file__).resolve().parent)
if sys.platform == "win32" and not _module_dir.startswith("\\\\?\\"):
    _module_dir = ("\\\\?\\UNC\\" + _module_dir[2:]) if _module_dir.startswith("\\\\") else ("\\\\?\\" + _module_dir)
sys.path.insert(0, _module_dir)
from loom_core import LoomError, MAX_TEXT_BYTES, Vault, read_json


def parser():
    result = argparse.ArgumentParser(description="Archive Loom: preserve, understand, connect and explore recorded knowledge")
    result.add_argument("--vault", required=True, help="Customer-owned new or existing vault directory")
    commands = result.add_subparsers(dest="command", required=True)
    initialize = commands.add_parser("init", help="Initialize alongside existing files without scanning or changing them")
    initialize.add_argument("--name", default="Archive Loom")
    ingest = commands.add_parser("import", help="Preserve a local transcript, media file or supporting document")
    ingest.add_argument("path")
    ingest.add_argument("--title")
    ingest.add_argument("--url")
    ingest.add_argument("--topic", action="append", default=[])
    ingest.add_argument("--origin", default="user_supplied")
    ingest.add_argument("--published-at")
    ingest.add_argument("--metadata", help="JSON file with explicit source metadata or paired transcript_path")
    commands.add_parser("catalog")
    search = commands.add_parser("search", help="Lexical title, concept, question and transcript search")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=20)
    task = commands.add_parser("task", help="Prepare grounded host-model work or show resumable tasks")
    task.add_argument("--source")
    knit = commands.add_parser("knit", help="Validate and commit a complete source Yammerknit packet")
    knit.add_argument("--source", required=True)
    knit.add_argument("--input", required=True)
    for name in ("weave", "question", "compose"):
        sub = commands.add_parser(name)
        sub.add_argument("--input", required=True, help="UTF-8 JSON packet")
    annotation = commands.add_parser("annotate", help="Preserve a verbatim owner contribution")
    annotation.add_argument("--target", required=True)
    choice = annotation.add_mutually_exclusive_group(required=True)
    choice.add_argument("--text")
    choice.add_argument("--input", help="UTF-8 plain-text file; not JSON")
    commands.add_parser("status")
    commands.add_parser("explore", help="Export a new offline explorer; reports the local index.html path")
    local = commands.add_parser("serve", help="Open a local library for playlists, playback, and progress")
    local.add_argument("--port", type=int, default=8791)
    module = None
    if importlib.util.find_spec("loom_media") is not None:
        import loom_media
        module = loom_media
        module.add_commands(commands)
    return result, module


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cli, media = parser()
    args = cli.parse_args(argv)
    try:
        if media is not None and args.command in media.MEDIA_COMMANDS:
            output = media.run_command(args)
        elif args.command == "init":
            vault = Vault.initialize(args.vault, args.name)
            output = vault.status()
        else:
            vault = Vault(args.vault)
            if args.command == "serve":
                from loom_library import serve
                serve(vault, args.port)
                return 0
            if args.command == "import":
                output = vault.import_source(args.path, title=args.title, url=args.url, topics=args.topic, origin=args.origin,
                                             published_at=args.published_at, metadata=read_json(args.metadata) if args.metadata else None)
            elif args.command == "catalog":
                output = vault.catalog()
            elif args.command == "search":
                output = vault.search(args.query, args.limit)
            elif args.command == "task":
                output = vault.prepare_task(args.source)
            elif args.command == "knit":
                output = vault.commit_knit(args.source, read_json(args.input))
            elif args.command == "weave":
                output = vault.commit_weave(read_json(args.input))
            elif args.command == "question":
                output = vault.add_question(read_json(args.input))
            elif args.command == "compose":
                output = vault.compose(read_json(args.input))
            elif args.command == "annotate":
                text = args.text
                if args.input:
                    path = Path(args.input)
                    if not path.is_file() or path.stat().st_size > MAX_TEXT_BYTES:
                        raise LoomError("Annotation file missing or too large")
                    text = path.read_text(encoding="utf-8-sig")
                output = vault.annotate(args.target, text)
            elif args.command == "status":
                output = vault.status()
            elif args.command == "explore":
                output = vault.export_explorer()
            else:
                raise LoomError("Unrecognized command")
        print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))
        return 0
    except (LoomError, OSError, UnicodeError, ValueError, TypeError, RecursionError) as exc:
        print(json.dumps({"ok": False, "error": str(exc), "command": args.command}, ensure_ascii=False))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
