#!/usr/bin/env python3
"""Host CPU, RAM, GPU VRAM, and live OBS/encoder headroom governor (stdlib only)."""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

BROADCAST_PROCS = (
    "obs64.exe",
    "obs32.exe",
    "obs",
    "streamlabs desktop.exe",
    "streamlabs desktop",
    "streamlabs",
    "twitchstudio.exe",
    "xsplit.core.exe",
    "ffmpeg.exe",
    "ffmpeg",
)


def _memory_mb() -> tuple[int | None, int | None]:
    system = platform.system()
    if system == "Windows":
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            return int(stat.ullTotalPhys // (1024 * 1024)), int(stat.ullAvailPhys // (1024 * 1024))
    elif system == "Linux":
        meminfo = Path("/proc/meminfo")
        if meminfo.exists():
            vals: dict[str, int] = {}
            for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = line.split()
                if len(parts) >= 2 and parts[0].endswith(":"):
                    try:
                        vals[parts[0][:-1]] = int(parts[1])
                    except ValueError:
                        pass
            total_kb = vals.get("MemTotal")
            avail_kb = vals.get("MemAvailable", vals.get("MemFree"))
            if total_kb is not None and avail_kb is not None:
                return total_kb // 1024, avail_kb // 1024
    elif system == "Darwin":
        try:
            total = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], timeout=2, text=True).strip()) // (1024 * 1024)
            vm = subprocess.check_output(["vm_stat"], timeout=2, text=True)
            page_size = 4096
            m = [ln for ln in vm.splitlines() if "page size of" in ln]
            if m:
                tokens = m[0].split()
                for i, tok in enumerate(tokens):
                    if tok == "of" and i + 1 < len(tokens) and tokens[i + 1].isdigit():
                        page_size = int(tokens[i + 1])
            free_pages = 0
            for ln in vm.splitlines():
                if ln.startswith(("Pages free:", "Pages inactive:", "Pages speculative:")):
                    num = ln.split(":")[1].strip().rstrip(".")
                    if num.isdigit():
                        free_pages += int(num)
            return total, int((free_pages * page_size) // (1024 * 1024))
        except Exception:
            pass
    return None, None


def _gpu_vram() -> list[dict]:
    smi = shutil.which("nvidia-smi")
    if not smi:
        return []
    try:
        out = subprocess.check_output(
            [smi, "--query-gpu=name,memory.total,memory.used,memory.free,utilization.gpu", "--format=csv,noheader,nounits"],
            timeout=3,
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return []
    gpus: list[dict] = []
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 5:
            continue
        try:
            total = int(float(parts[1]))
            used = int(float(parts[2]))
            free = int(float(parts[3]))
            util = int(float(parts[4])) if parts[4].replace(".", "", 1).isdigit() else None
            pct = round((used / total) * 100.0, 1) if total > 0 else 0.0
            gpus.append({
                "name": parts[0],
                "vram_total_mb": total,
                "vram_used_mb": used,
                "vram_free_mb": free,
                "vram_used_pct": pct,
                "gpu_util_pct": util,
            })
        except ValueError:
            continue
    return gpus


def _active_broadcast_processes() -> tuple[list[str], bool]:
    system = platform.system()
    found: set[str] = set()
    try:
        if system == "Windows":
            out = subprocess.check_output(["tasklist", "/FO", "CSV", "/NH"], timeout=3, text=True, stderr=subprocess.DEVNULL)
            for line in out.splitlines():
                if not line.startswith('"'):
                    continue
                proc = line.split('"', 2)[1].lower()
                if proc in BROADCAST_PROCS:
                    found.add(proc)
        else:
            out = subprocess.check_output(["ps", "-eo", "comm"], timeout=3, text=True, stderr=subprocess.DEVNULL)
            for line in out.splitlines():
                proc = Path(line.strip()).name.lower()
                if proc in BROADCAST_PROCS:
                    found.add(proc)
        return sorted(found), True
    except Exception:
        return [], False


def evaluate_headroom(
    cores: int,
    ram_total_mb: int | None,
    ram_avail_mb: int | None,
    gpus: list[dict],
    broadcast_procs: list[str],
    simulate_obs: bool = False,
    process_probe_ok: bool = True,
) -> dict:
    obs_active = bool(broadcast_procs) or simulate_obs
    base_cap = min(6, max(2, cores // 4))
    reasons: list[str] = []

    if obs_active:
        base_cap = min(base_cap, 4)
        reasons.append("OBS/broadcast encoder active — reserving NVENC/CPU margin")
    if not process_probe_ok:
        base_cap = min(base_cap, 3)
        reasons.append("Process probe unavailable — applying conservative worker cap")

    max_vram_pct = max((g["vram_used_pct"] for g in gpus), default=0.0)
    min_vram_free = min((g["vram_free_mb"] for g in gpus), default=None)

    status = "GREEN"
    cap = base_cap

    if (ram_avail_mb is not None and ram_avail_mb < 4096) or max_vram_pct >= 88.0:
        status = "REDLINE"
        cap = 1
        if ram_avail_mb is not None and ram_avail_mb < 4096:
            reasons.append(f"Low free RAM ({ram_avail_mb} MB < 4096 MB)")
        if max_vram_pct >= 88.0:
            reasons.append(f"GPU VRAM redlined ({max_vram_pct}% used)")
    elif (ram_avail_mb is not None and ram_avail_mb < 8192) or max_vram_pct >= 75.0 or (obs_active and min_vram_free is not None and min_vram_free < 3072):
        status = "YELLOW"
        cap = min(cap, 2)
        if ram_avail_mb is not None and ram_avail_mb < 8192:
            reasons.append(f"Tight free RAM ({ram_avail_mb} MB)")
        if max_vram_pct >= 75.0:
            reasons.append(f"High GPU VRAM utilization ({max_vram_pct}%)")
        if obs_active and min_vram_free is not None and min_vram_free < 3072:
            reasons.append(f"Tight GPU VRAM headroom for OBS ({min_vram_free} MB free)")

    ram_telemetry = "ok" if ram_avail_mb is not None else "unavailable"
    vram_telemetry = "ok" if gpus else "unavailable"
    if not reasons:
        observed_dims = [d for d, ok in (("CPU", True), ("RAM", ram_telemetry == "ok"), ("VRAM", vram_telemetry == "ok")) if ok]
        unobserved_dims = [d for d, ok in (("RAM", ram_telemetry == "ok"), ("VRAM", vram_telemetry == "ok")) if not ok]
        note = f"Healthy {'/'.join(observed_dims)} headroom"
        if unobserved_dims:
            note += f" ({'/'.join(unobserved_dims)} telemetry unavailable)"
        reasons.append(note)

    return {
        "status": status,
        "recommended_worker_cap": cap,
        "obs_or_encoder_active": obs_active,
        "process_probe_ok": process_probe_ok,
        "broadcast_processes": broadcast_procs,
        "cpu_logical_cores": cores,
        "ram_telemetry": ram_telemetry,
        "ram_total_mb": ram_total_mb,
        "ram_avail_mb": ram_avail_mb,
        "vram_telemetry": vram_telemetry,
        "gpus": gpus,
        "reasons": reasons,
    }


def probe(simulate_obs: bool = False) -> dict:
    cores = os.cpu_count() or 4
    ram_total, ram_avail = _memory_mb()
    gpus = _gpu_vram()
    procs, proc_ok = _active_broadcast_processes()
    return evaluate_headroom(cores, ram_total, ram_avail, gpus, procs, simulate_obs=simulate_obs, process_probe_ok=proc_ok)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Live host & OBS headroom telemetry governor")
    parser.add_argument("--simulate-obs", action="store_true", help="Treat OBS/encoder as live for testing")
    parser.add_argument("--brief", action="store_true", help="Emit 1-line talkback summary")
    args = parser.parse_args(argv)

    result = probe(simulate_obs=args.simulate_obs)
    if args.brief:
        obs_tag = "OBS LIVE" if result["obs_or_encoder_active"] else ("off-air" if result["process_probe_ok"] else "encoder-unknown")
        ram_str = f"{result['ram_avail_mb']}MB free RAM" if result["ram_avail_mb"] is not None else "RAM n/a"
        gpu_str = f", GPU {result['gpus'][0]['vram_used_pct']}% VRAM" if result["gpus"] else ", VRAM n/a"
        print(f"[{result['status']}] cap={result['recommended_worker_cap']} lanes ({obs_tag}, {ram_str}{gpu_str})")
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
