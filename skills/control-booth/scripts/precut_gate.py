#!/usr/bin/env python3
"""Unified deterministic Pre-Cut Gate before cutting a build onto live Program (stdlib only)."""
from __future__ import annotations

import argparse
import http.client
import json
import struct
import sys
import urllib.error
import urllib.parse
import urllib.request
import zlib
from pathlib import Path

sys.dont_write_bytecode = True

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import onair_scrub  # noqa: E402
import rig_headroom  # noqa: E402
import showboard  # noqa: E402

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
CRASH_SIGNATURES = (
    "Internal Server Error",
    "Traceback (most recent call last)",
    "Uncaught ReferenceError",
    "Uncaught SyntaxError",
    "Failed to resolve import",
    "Plugin: vite:",
)


class _LoopbackOnlyRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        target = urllib.parse.urljoin(req.full_url, newurl)
        parsed = urllib.parse.urlparse(target)
        host = (parsed.hostname or "").lower()
        if parsed.scheme not in ("http", "https") or host not in LOOPBACK_HOSTS:
            raise urllib.error.URLError(f"Refused redirect to non-loopback host '{host}'")
        return super().redirect_request(req, fp, code, msg, headers, target)


def check_loopback_url(url: str, timeout: float = 3.0) -> dict:
    try:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return {"ok": False, "error": f"Unsupported scheme: {parsed.scheme}"}
        host = (parsed.hostname or "").lower()
        if host not in LOOPBACK_HOSTS:
            return {"ok": False, "error": f"Refused non-loopback host '{host}' (Pre-Cut liveness checks localhost/127.0.0.1 only)"}
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _LoopbackOnlyRedirectHandler())
        req = urllib.request.Request(url, headers={"User-Agent": "ControlBooth-PreCut/0.1"})
        with opener.open(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            body = resp.read(65536).decode("utf-8", errors="replace")
            crash_hits = [sig for sig in CRASH_SIGNATURES if sig in body]
            ok = (200 <= status < 400) and not crash_hits
            return {"ok": ok, "http_status": status, "crash_signatures": crash_hits}
    except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError, ValueError) as exc:
        return {"ok": False, "error": str(exc)}


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def inspect_png_frame(path: Path) -> dict:
    """Stdlib PNG integrity & non-blank frame check (8/16-bit, indexed PLTE, alpha-aware, fail-closed)."""
    if not path.is_file():
        return {"ok": False, "error": f"Frame file not found: {path.name}"}
    try:
        raw = path.read_bytes()
    except OSError as exc:
        return {"ok": False, "error": f"Unreadable frame {path.name}: {exc.strerror or exc.__class__.__name__}"}
    if len(raw) < 33 or raw[:8] != b"\x89PNG\r\n\x1a\n":
        return {"ok": False, "error": "Not a valid PNG image"}

    width = height = bit_depth = color_type = interlace = 0
    saw_ihdr = False
    idat_chunks: list[bytes] = []
    plte_bytes = b""
    trns_bytes = b""
    pos = 8
    while pos + 8 <= len(raw):
        length, ctype = struct.unpack(">I4s", raw[pos : pos + 8])
        data_start = pos + 8
        data_end = data_start + length
        if data_end + 4 > len(raw):
            return {"ok": False, "error": "Truncated PNG chunk"}
        cdata = raw[data_start:data_end]
        if ctype == b"IHDR" and length >= 13:
            width, height, bit_depth, color_type, comp, filt, interlace = struct.unpack(">IIBBBBB", cdata[:13])
            saw_ihdr = True
            if comp != 0 or filt != 0:
                return {"ok": False, "error": "Unsupported PNG compression/filter header"}
        elif ctype == b"PLTE":
            plte_bytes = cdata
        elif ctype == b"tRNS":
            trns_bytes = cdata
        elif ctype == b"IDAT":
            idat_chunks.append(cdata)
        elif ctype == b"IEND":
            break
        pos = data_end + 4

    if not saw_ihdr or not idat_chunks:
        return {"ok": False, "error": "Missing IHDR or IDAT chunk"}
    if width < 64 or height < 64:
        return {"ok": False, "width": width, "height": height, "error": "Frame smaller than 64x64"}
    if interlace != 0:
        return {"ok": False, "width": width, "height": height, "error": "Interlaced PNG unsupported for blank-frame verification; export non-interlaced PNG"}

    # Always verify IDAT decompression before any format branching.
    try:
        inflated = zlib.decompress(b"".join(idat_chunks))
    except zlib.error as exc:
        return {"ok": False, "error": f"Corrupt PNG IDAT stream: {exc}"}

    if color_type == 3:
        if bit_depth != 8:
            return {"ok": False, "width": width, "height": height, "error": f"Unsupported indexed PNG bit depth: {bit_depth}"}
        if not plte_bytes or len(plte_bytes) % 3 != 0:
            return {"ok": False, "error": "Indexed PNG missing valid PLTE palette"}
        bpp = 1
        channel_bytes = 1
    elif color_type in (0, 2, 4, 6) and bit_depth in (8, 16):
        channels = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
        channel_bytes = bit_depth // 8
        bpp = channels * channel_bytes
    else:
        return {"ok": False, "width": width, "height": height, "error": f"Unsupported PNG format (bit_depth={bit_depth}, color_type={color_type})"}

    stride = width * bpp
    expected = height * (stride + 1)
    if len(inflated) < expected:
        return {"ok": False, "error": "PNG image data shorter than IHDR dimensions"}

    palette: list[tuple[int, int, int, int]] = []
    if color_type == 3:
        for idx in range(len(plte_bytes) // 3):
            r, g, b = plte_bytes[idx * 3 : idx * 3 + 3]
            a = trns_bytes[idx] if idx < len(trns_bytes) else 255
            palette.append((r, g, b, a))

    prev_row = bytearray(stride)
    samples: list[float] = []
    transparent_count = 0
    total_sampled = 0
    row_step = max(1, height // 32)
    col_step = max(1, width // 32)

    for y in range(height):
        row_off = y * (stride + 1)
        ftype = inflated[row_off]
        if ftype > 4:
            return {"ok": False, "error": f"Corrupt PNG filter byte {ftype} on row {y}"}
        cur = bytearray(inflated[row_off + 1 : row_off + 1 + stride])
        if ftype == 1:
            for i in range(bpp, stride):
                cur[i] = (cur[i] + cur[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                cur[i] = (cur[i] + prev_row[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + ((left + prev_row[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                up = prev_row[i]
                up_left = prev_row[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + _paeth(left, up, up_left)) & 0xFF
        prev_row = cur

        if y % row_step == 0:
            for x in range(0, width, col_step):
                px = x * bpp
                total_sampled += 1
                alpha = 255
                if color_type == 3:
                    pidx = cur[px]
                    if pidx >= len(palette):
                        return {"ok": False, "error": "Palette index out of range"}
                    r, g, b, alpha = palette[pidx]
                    luma = 0.299 * r + 0.587 * g + 0.114 * b
                elif color_type == 0:
                    luma = float(cur[px])
                elif color_type == 4:
                    luma = float(cur[px])
                    alpha = cur[px + channel_bytes]
                elif color_type == 2:
                    r, g, b = cur[px], cur[px + channel_bytes], cur[px + 2 * channel_bytes]
                    luma = 0.299 * r + 0.587 * g + 0.114 * b
                else:  # color_type == 6 (RGBA)
                    r, g, b = cur[px], cur[px + channel_bytes], cur[px + 2 * channel_bytes]
                    alpha = cur[px + 3 * channel_bytes]
                    luma = 0.299 * r + 0.587 * g + 0.114 * b

                if alpha < 8:
                    transparent_count += 1
                    samples.append(0.0)
                else:
                    samples.append(luma * (alpha / 255.0))

    if not samples or total_sampled == 0:
        return {"ok": False, "error": "No pixel samples decoded"}
    if transparent_count / total_sampled >= 0.98:
        return {"ok": False, "width": width, "height": height, "error": "Fully transparent blank frame detected"}

    mean = sum(samples) / len(samples)
    variance = sum((v - mean) ** 2 for v in samples) / len(samples)
    std = variance ** 0.5
    is_blank = std < 2.0
    reason = None
    if is_blank:
        if mean < 8.0:
            reason = "Solid-black frame detected"
        elif mean > 247.0:
            reason = "Solid-white frame detected"
        else:
            reason = "Uniform flat single-color frame detected"
    return {
        "ok": not is_blank,
        "width": width,
        "height": height,
        "luma_mean": round(mean, 2),
        "luma_std": round(std, 2),
        "error": reason,
    }


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Control Booth Pre-Cut Gate before cutting to live monitor")
    parser.add_argument("--state", required=True, help="Path to booth-state.json")
    parser.add_argument("--proto", help="Prototype ID (defaults to active_focus.prototype_id)")
    parser.add_argument("--scrub", nargs="*", default=[], help="Log/preview files or dirs to scrub-check for secrets/PII")
    parser.add_argument("--url", help="Optional local loopback URL (127.0.0.1/localhost) for liveness check")
    parser.add_argument("--frame", help="Optional off-stage PNG screenshot for non-blank frame sanity check")
    parser.add_argument("--allow-email", action="append", default=[], help="Allowlist public non-sensitive email")
    parser.add_argument("--simulate-obs", action="store_true", help="Simulate active OBS encoder")
    args = parser.parse_args(argv)

    blockers: list[str] = []
    checks: dict[str, dict] = {}

    # 1. Rollback checkpoint anchor check (fail closed cleanly on corrupt/missing state)
    state_path = Path(args.state)
    if not state_path.is_file():
        checks["rollback_anchor"] = {"ok": False, "error": "booth-state.json missing"}
        blockers.append("No booth state / rollback checkpoint armed")
    else:
        try:
            with showboard.file_lock(state_path):
                data = showboard.load_state(state_path)
            active_focus = data.get("active_focus")
            if active_focus is not None and not isinstance(active_focus, dict):
                raise ValueError("active_focus must be an object or null")
            protos = data.get("prototypes")
            if not isinstance(protos, list):
                raise ValueError("prototypes must be a list")
            pid = args.proto or (active_focus.get("prototype_id") if isinstance(active_focus, dict) else None)
            proto = next((p for p in protos if isinstance(p, dict) and p.get("id") == pid), None) if pid else None
            cp = proto.get("last_good_cp") if isinstance(proto, dict) else None
            if isinstance(cp, dict) and cp.get("ref"):
                checks["rollback_anchor"] = {"ok": True, "prototype_id": pid, "checkpoint": cp["ref"]}
            else:
                checks["rollback_anchor"] = {"ok": False, "prototype_id": pid, "error": "No verified checkpoint recorded"}
                blockers.append(f"No rollback checkpoint armed for {pid or 'active prototype'}")
        except (OSError, ValueError, TypeError, AttributeError, json.JSONDecodeError) as exc:
            checks["rollback_anchor"] = {"ok": False, "error": f"Corrupt or unreadable booth state: {exc.__class__.__name__}"}
            blockers.append("Booth state file is corrupt or unreadable")

    # 2. On-air secret/PII/path scrubber
    if args.scrub:
        scrub_paths = [Path(p) for p in args.scrub]
        missing = [p.name for p in scrub_paths if not p.exists()]
        if missing:
            checks["onair_scrub"] = {"ok": False, "error": f"Missing scrub targets: {missing}"}
            blockers.append("Scrub target missing")
        else:
            res = onair_scrub.scan_paths(scrub_paths, allow_emails=set(args.allow_email))
            if res["scanned_files"] == 0:
                checks["onair_scrub"] = {"ok": False, **res, "error": "Scrub targets matched 0 readable text files"}
                blockers.append("Scrub target matched zero readable files")
            elif res.get("unscanned_error_count", 0) > 0:
                checks["onair_scrub"] = {"ok": False, **res, "error": "One or more scrub targets were oversized or unreadable"}
                blockers.append("Unreadable or oversized scrub target prevented full on-air verification")
            else:
                checks["onair_scrub"] = {"ok": res["clean"], **res}
                if not res["clean"]:
                    rules = sorted({f["rule"] for f in res["findings"]})
                    blockers.append(f"On-air secret/PII leak detected ({res['finding_count']} hit(s): {', '.join(rules)})")
    else:
        checks["onair_scrub"] = {"ok": True, "note": "No scrub files supplied"}

    # 3. Host & OBS headroom
    hr = rig_headroom.probe(simulate_obs=args.simulate_obs)
    hr_ok = hr["status"] != "REDLINE"
    checks["rig_headroom"] = {"ok": hr_ok, "status": hr["status"], "worker_cap": hr["recommended_worker_cap"], "obs_active": hr["obs_or_encoder_active"]}
    if not hr_ok:
        blockers.append(f"Rig headroom REDLINE: {'; '.join(hr['reasons'])}")

    # 4. Optional loopback liveness
    if args.url:
        live = check_loopback_url(args.url)
        checks["stage_liveness"] = live
        if not live["ok"]:
            blockers.append(f"Stage liveness failed: {live.get('error') or live.get('crash_signatures') or live.get('http_status')}")

    # 5. Optional non-blank PNG frame check
    if args.frame:
        fr = inspect_png_frame(Path(args.frame))
        checks["frame_sanity"] = fr
        if not fr["ok"]:
            blockers.append(f"Frame check failed: {fr.get('error')}")

    verdict = "GO" if not blockers else "HOLD_PROGRAM"
    talkback = (
        "Pre-Cut Gate GREEN — safe to cut live to Program."
        if verdict == "GO"
        else f"Holding Program — {blockers[0]}."
    )
    print(json.dumps({
        "verdict": verdict,
        "talkback": talkback,
        "blockers": blockers,
        "checks": checks,
    }, indent=2))
    return 0 if verdict == "GO" else 2


if __name__ == "__main__":
    raise SystemExit(main())
