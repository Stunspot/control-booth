#!/usr/bin/env python3
"""Atomic working-memory board (booth-state.json) for Control Booth (stdlib only)."""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

SCHEMA_VERSION = "control-booth-state/v1"
VALID_LANE_STATES = {"RUNNING", "DRAINING_TO_PAUSE", "PAUSED", "DONE"}
VALID_PROTO_STATES = {"LIVE", "STANDBY", "STOPPED"}


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def default_state(session_id: str | None = None, obs_live: bool = False, worker_cap: int = 4) -> dict:
    sid = session_id or datetime.now(timezone.utc).strftime("%Y-%m-%d-booth")
    return {
        "schema": SCHEMA_VERSION,
        "updated_at": now_iso(),
        "session": {"id": sid, "obs_live": obs_live, "worker_cap": worker_cap},
        "active_focus": {"prototype_id": None, "subsystem": None},
        "last_cut": {"prototype_id": None, "surface": None, "checkpoint": None, "at": None},
        "prototypes": [],
        "departments": [],
        "parked_riffs": [],
        "living_aliases": {},
    }


@contextmanager
def file_lock(state_path: Path, timeout_s: float = 5.0) -> Iterator[None]:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = state_path.with_suffix(state_path.suffix + ".lock")
    deadline = time.monotonic() + timeout_s
    fd: int | None = None
    while True:
        try:
            fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {time.time()}\n".encode("ascii"))
            os.close(fd)
            fd = None
            break
        except FileExistsError:
            try:
                age = time.time() - lock_path.stat().st_mtime
                if age > 15.0:
                    lock_path.unlink(missing_ok=True)
                    continue
            except OSError:
                pass
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Could not acquire lock for {state_path.name} within {timeout_s}s")
            time.sleep(0.02)
    try:
        yield
    finally:
        if fd is not None:
            os.close(fd)
        lock_path.unlink(missing_ok=True)


def load_state(state_path: Path) -> dict:
    if not state_path.exists():
        return default_state()
    data = json.loads(state_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Invalid booth state file: expected JSON object")
    for key, val in default_state().items():
        data.setdefault(key, val)
    return data


def save_state_atomic(state_path: Path, data: dict) -> None:
    data["updated_at"] = now_iso()
    state_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=state_path.parent, prefix=state_path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        for attempt in range(8):
            try:
                os.replace(tmp_name, state_path)
                break
            except PermissionError:
                if attempt == 7:
                    raise
                time.sleep(0.02 * (attempt + 1))
    finally:
        if os.path.exists(tmp_name):
            try:
                os.unlink(tmp_name)
            except OSError:
                pass


def locate_items(data: dict, query: str) -> dict:
    q = query.casefold().strip()
    tokens = [t for t in q.split() if t]

    def matches(blob: str) -> bool:
        bl = blob.casefold()
        return bool(tokens) and all(t in bl for t in tokens)

    protos = [p for p in data["prototypes"] if matches(json.dumps(p))]
    lanes = [d for d in data["departments"] if matches(json.dumps(d))]
    riffs = [r for r in data["parked_riffs"] if matches(json.dumps(r))]
    aliases = {k: v for k, v in data["living_aliases"].items() if matches(f"{k} {v}")}
    return {
        "query": query,
        "active_focus": data["active_focus"],
        "prototypes": protos,
        "departments": lanes,
        "parked_riffs": riffs,
        "living_aliases": aliases,
    }


def format_talkback(data: dict) -> str:
    focus = data["active_focus"]
    focus_str = f"{focus.get('prototype_id') or 'none'}" + (f"/{focus['subsystem']}" if focus.get("subsystem") else "")
    cut = data["last_cut"]
    cut_str = f"{cut.get('prototype_id')} @ {cut.get('checkpoint') or 'unmarked'}" + (f" ({cut['surface']})" if cut.get("surface") else "") if cut.get("prototype_id") else "none yet"
    running = [f"{d['lane']}({d['state']})" for d in data["departments"] if d.get("state") in ("RUNNING", "DRAINING_TO_PAUSE", "PAUSED")]
    parked = [r["idea"] for r in data["parked_riffs"] if r.get("status") == "PARKED"]
    lines = [
        f"Focus: {focus_str} | Last cut: {cut_str}",
        f"Crews: {', '.join(running) if running else 'none active'} | Prototypes: {len(data['prototypes'])}",
    ]
    if parked:
        lines.append(f"Parked riffs ({len(parked)}): {'; '.join(parked[:3])}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Atomic working-memory board for Control Booth")
    parser.add_argument("--state", default=".control-booth/booth-state.json", help="Path to booth-state.json")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("--session-id")
    p_init.add_argument("--obs-live", action="store_true")
    p_init.add_argument("--worker-cap", type=int, default=None)

    p_focus = sub.add_parser("focus")
    p_focus.add_argument("--proto", required=True)
    p_focus.add_argument("--subsystem")

    p_proto = sub.add_parser("register-proto")
    p_proto.add_argument("--id", required=True)
    p_proto.add_argument("--dir", required=True)
    p_proto.add_argument("--engine", required=True)
    p_proto.add_argument("--loop", required=True)
    p_proto.add_argument("--url")
    p_proto.add_argument("--pid", type=int)
    p_proto.add_argument("--status", choices=sorted(VALID_PROTO_STATES), default="STANDBY")
    p_proto.add_argument("--assets", default="", help="Comma-separated key asset paths")

    p_lane = sub.add_parser("lane")
    p_lane.add_argument("--name", required=True)
    p_lane.add_argument("--proto", required=True)
    p_lane.add_argument("--status", choices=sorted(VALID_LANE_STATES), required=True)
    p_lane.add_argument("--owns", default="", help="Comma-separated path globs")
    p_lane.add_argument("--brief", default="")
    p_lane.add_argument("--cp")

    p_riff = sub.add_parser("riff")
    p_riff.add_argument("--action", choices=["park", "ratify", "drop", "list"], required=True)
    p_riff.add_argument("--id")
    p_riff.add_argument("--proto")
    p_riff.add_argument("--idea")

    p_alias = sub.add_parser("alias")
    p_alias.add_argument("--action", choices=["set", "remove", "list"], required=True)
    p_alias.add_argument("--phrase")
    p_alias.add_argument("--meaning")

    p_cp = sub.add_parser("checkpoint")
    p_cp.add_argument("--proto", required=True)
    p_cp.add_argument("--ref", required=True)
    p_cp.add_argument("--note", default="")
    p_cp.add_argument("--cut-surface")

    p_loc = sub.add_parser("locate")
    p_loc.add_argument("--query", required=True)

    p_rb = sub.add_parser("readback")
    p_rb.add_argument("--talkback", action="store_true", help="Short 2-3 line talkback format")

    args = parser.parse_args(argv)
    state_path = Path(args.state)

    if args.cmd == "locate":
        if state_path.exists():
            with file_lock(state_path):
                data = load_state(state_path)
        else:
            data = default_state()
        print(json.dumps(locate_items(data, args.query), indent=2))
        return 0

    if args.cmd == "readback":
        if state_path.exists():
            with file_lock(state_path):
                data = load_state(state_path)
        else:
            data = default_state()
        print(format_talkback(data) if args.talkback else json.dumps(data, indent=2))
        return 0

    with file_lock(state_path):
        data = load_state(state_path)
        if args.cmd == "init":
            if not state_path.exists():
                cap = max(1, args.worker_cap) if args.worker_cap is not None else 4
                data = default_state(args.session_id, args.obs_live, cap)
            else:
                if args.session_id:
                    data["session"]["id"] = args.session_id
                if args.obs_live:
                    data["session"]["obs_live"] = True
                if args.worker_cap is not None:
                    data["session"]["worker_cap"] = max(1, args.worker_cap)
            save_state_atomic(state_path, data)
            print(json.dumps({"ok": True, "state": str(state_path), "session": data["session"]}, indent=2))
            return 0

        if args.cmd == "focus":
            data["active_focus"] = {"prototype_id": args.proto, "subsystem": args.subsystem}
            save_state_atomic(state_path, data)
            print(json.dumps({"ok": True, "active_focus": data["active_focus"]}, indent=2))
            return 0

        if args.cmd == "register-proto":
            assets = [a.strip() for a in args.assets.split(",") if a.strip()]
            existing = next((p for p in data["prototypes"] if p["id"] == args.id), None)
            entry = existing or {"id": args.id, "last_good_cp": None, "key_assets": []}
            entry.update({
                "dir": args.dir,
                "engine": args.engine,
                "core_loop": args.loop,
                "surface": {"url": args.url, "pid": args.pid, "status": args.status},
            })
            if assets:
                entry["key_assets"] = list(dict.fromkeys(entry.get("key_assets", []) + assets))
            if not existing:
                data["prototypes"].append(entry)
            if not data["active_focus"].get("prototype_id"):
                data["active_focus"]["prototype_id"] = args.id
            save_state_atomic(state_path, data)
            print(json.dumps({"ok": True, "prototype": entry}, indent=2))
            return 0

        if args.cmd == "lane":
            owns = [o.strip() for o in args.owns.split(",") if o.strip()]
            existing = next((d for d in data["departments"] if d["lane"] == args.name and d["prototype_id"] == args.proto), None)
            entry = existing or {"lane": args.name, "prototype_id": args.proto, "owns": [], "brief": "", "cp": None}
            entry["state"] = args.status
            if owns:
                entry["owns"] = owns
            if args.brief:
                entry["brief"] = args.brief
            if args.cp:
                entry["cp"] = args.cp
            entry["updated_at"] = now_iso()
            if not existing:
                data["departments"].append(entry)
            save_state_atomic(state_path, data)
            print(json.dumps({"ok": True, "department": entry}, indent=2))
            return 0

        if args.cmd == "riff":
            if args.action == "list":
                print(json.dumps({"parked_riffs": data["parked_riffs"]}, indent=2))
                return 0
            if args.action == "park":
                if not args.idea:
                    parser.error("--idea required for riff --action park")
                rid = args.id or f"r{len(data['parked_riffs']) + 1}"
                riff = {"id": rid, "prototype_id": args.proto or data["active_focus"].get("prototype_id"), "idea": args.idea, "status": "PARKED", "at": now_iso()}
                data["parked_riffs"].append(riff)
                save_state_atomic(state_path, data)
                print(json.dumps({"ok": True, "riff": riff}, indent=2))
                return 0
            if not args.id:
                parser.error("--id required to ratify or drop a riff")
            target = next((r for r in data["parked_riffs"] if r["id"] == args.id), None)
            if not target:
                print(json.dumps({"ok": False, "error": f"Unknown riff id: {args.id}"}), file=sys.stderr)
                return 1
            target["status"] = "RATIFIED" if args.action == "ratify" else "DROPPED"
            target["updated_at"] = now_iso()
            save_state_atomic(state_path, data)
            print(json.dumps({"ok": True, "riff": target}, indent=2))
            return 0

        if args.cmd == "alias":
            if args.action == "list":
                print(json.dumps({"living_aliases": data["living_aliases"]}, indent=2))
                return 0
            if not args.phrase:
                parser.error("--phrase required")
            key = args.phrase.strip().casefold()
            if args.action == "set":
                if not args.meaning:
                    parser.error("--meaning required for alias --action set")
                data["living_aliases"][key] = args.meaning.strip()
            else:
                data["living_aliases"].pop(key, None)
            save_state_atomic(state_path, data)
            print(json.dumps({"ok": True, "living_aliases": data["living_aliases"]}, indent=2))
            return 0

        if args.cmd == "checkpoint":
            proto = next((p for p in data["prototypes"] if p["id"] == args.proto), None)
            if not proto:
                proto = {"id": args.proto, "dir": ".", "engine": "unknown", "core_loop": "", "surface": {"url": args.cut_surface, "pid": None, "status": "STANDBY"}, "key_assets": []}
                data["prototypes"].append(proto)
            cp_rec = {"ref": args.ref, "note": args.note, "at": now_iso()}
            proto["last_good_cp"] = cp_rec
            if args.cut_surface:
                proto.setdefault("surface", {})["url"] = args.cut_surface
                proto["surface"]["status"] = "LIVE"
                data["last_cut"] = {"prototype_id": args.proto, "surface": args.cut_surface, "checkpoint": args.ref, "at": cp_rec["at"]}
            save_state_atomic(state_path, data)
            print(json.dumps({"ok": True, "prototype_id": args.proto, "last_good_cp": cp_rec, "last_cut": data["last_cut"]}, indent=2))
            return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
