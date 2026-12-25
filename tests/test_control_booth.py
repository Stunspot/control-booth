#!/usr/bin/env python3
"""End-to-end CLI-boundary & adversarial verification tests for Control Booth (stdlib only)."""
from __future__ import annotations

import http.server
import json
import os
import shutil
import socketserver
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
import zlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "skills" / "control-booth" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import onair_scrub  # noqa: E402
import precut_gate  # noqa: E402
import rig_headroom  # noqa: E402
import showboard  # noqa: E402


def _png_chunk(ctype: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
    return struct.pack(">I4s", len(data), ctype) + data + struct.pack(">I", crc)


def _make_png(
    path: Path,
    width: int,
    height: int,
    mode: str,
    *,
    bit_depth: int = 8,
    color_type: int = 2,
    interlace: int = 0,
    corrupt_idat: bool = False,
) -> None:
    """Create valid or deliberately adversarial PNGs using Python stdlib only."""
    ihdr = struct.pack(">IIBBBBB", width, height, bit_depth, color_type, 0, 0, interlace)
    extra_chunks = b""

    if corrupt_idat:
        if color_type == 3:
            extra_chunks = _png_chunk(b"PLTE", bytes([0, 0, 0, 255, 255, 255]))
        png = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + extra_chunks + _png_chunk(b"IDAT", b"CORRUPT") + _png_chunk(b"IEND", b"")
        path.write_bytes(png)
        return

    rows = bytearray()
    if color_type == 3:
        # 2-color palette: index 0 = black, index 1 = bright cyan
        extra_chunks = _png_chunk(b"PLTE", bytes([0, 0, 0, 20, 220, 240]))
        for y in range(height):
            rows.append(0)
            for x in range(width):
                rows.append(0 if mode == "black" else (1 if (x // 8 + y // 8) % 2 == 0 else 0))
    elif color_type == 6 and bit_depth == 8:
        for y in range(height):
            rows.append(0)
            for x in range(width):
                if mode == "transparent":
                    rows.extend(((x * 7) % 256, (y * 5) % 256, 200, 0))
                else:
                    rows.extend(((x * 4) % 256, (y * 4) % 256, 180, 255))
    elif color_type == 2 and bit_depth == 16:
        for y in range(height):
            rows.append(0)
            for x in range(width):
                if mode == "black":
                    rows.extend((0, 0, 0, 0, 0, 0))
                else:
                    hi = (x * 4) % 256
                    rows.extend((hi, 0, (y * 4) % 256, 0, 180, 0))
    else:
        for y in range(height):
            rows.append(0)
            for x in range(width):
                if mode == "black":
                    rows.extend((0, 0, 0))
                elif mode == "white":
                    rows.extend((255, 255, 255))
                elif mode == "flat_magenta":
                    rows.extend((255, 0, 255))
                else:
                    r = (x * 4) % 256
                    g = (y * 4) % 256
                    b = 200 if ((x // 8 + y // 8) % 2 == 0) else 30
                    rows.extend((r, g, b))

    idat = zlib.compress(bytes(rows))
    png = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + extra_chunks + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")
    path.write_bytes(png)


class TestOnAirScrub(unittest.TestCase):
    def test_catches_all_adversarial_secret_and_path_formats_without_preview_leaks(self) -> None:
        fake_ant = "sk-" + "ant-" + "api03-" + ("A1b2C3d4E5f6" * 3)
        fake_gh = "ghp" + "_" + ("Z9y8X7w6V5u4" * 2)
        fake_rblx = "_|WARNING:-DO-NOT-SHARE-THIS.--" + ("FAKECOOKIE998877" * 2)
        fake_discord = "MTIzNDU2Nzg5MDEyMzQ1Njc4OQ" + "." + "GhIjKl" + "." + ("a" * 30)
        fake_discord_o = "OTIzNDU2Nzg5MDEyMzQ1Njc4OQ" + "." + "AbCdEf" + "." + ("b" * 30)
        fake_twitch = "live_" + "123456789_" + "aBcDeFgHiJkLmNoPqRsTuVwXyZ1234"
        fake_short_user = "xQc"
        fake_spaced_user = "Alex Mercer"
        fake_pass = "MyPass123"
        fake_spaced_pass = "my secret pass 123"
        fake_json_key = "my_super_secret_prod_key_99"
        fake_hyphen_key = "my_hyphen_api_value_123"
        fake_bare_tok = "my_secret_bot_token_value_12345"
        fake_pem_tail = "ShortTailKeyBytes=="

        win_short = "C:" + "\\Users\\" + fake_short_user + "\\app.ts"
        win_json = "C:" + "\\\\Users\\\\" + "AlexMercer" + "\\\\Desktop\\\\app.ts"
        win_spaced = "C:" + "\\Users\\" + fake_spaced_user + "\\project\\main.ts"
        win_eol = "HOME=" + "C:" + "\\Users\\" + fake_spaced_user
        wsl_path = "/mnt/c" + "/Users/" + "WslRealName/project/main.ts:10"
        gitbash_path = "/c" + "/Users/" + "GitBashReal/project/main.ts:10"

        sample = "\n".join([
            f"ANTHROPIC_API_KEY={fake_ant}",
            f"token: {fake_gh}",
            f"cookie={fake_rblx}",
            f"Error in {win_short}:12",
            f'{{"file": "{win_json}"}}',
            f"Trace: {win_spaced}",
            win_eol,
            wsl_path,
            gitbash_path,
            f'{{"api_key": "{fake_json_key}", "password": "{fake_pass}", "x-api-key": "{fake_hyphen_key}"}}',
            f'PASSWORD="{fake_spaced_pass}"',
            '{"Authorization": "Bearer json_bearer_secret_123456"}',
            '{"Authorization": "Basic dXNlcjpwYXNzd29yZA=="}',
            f"DISCORD_TOKEN={fake_bare_tok}",
            f"bot={fake_discord}",
            f"bot2={fake_discord_o}",
            f"rtmp://live.twitch.tv/app/{fake_twitch}",
            "LAN host 192.168.1.42 vs loopback 127.0.0.1:5173",
            "contact: private.user@example.org",
            "Authorization: Bearer super_secret_token_value_123456",
            "-----BEGIN RSA PRIVATE KEY-----",
            "MIIEowIBAAKCAQEA0123456789abcdef",
            fake_pem_tail,
            "-----END RSA PRIVATE KEY-----",
        ])

        scrubbed, findings = onair_scrub.scrub_text(sample, source="adversarial.log")
        rules = {f["rule"] for f in findings}
        for expected_rule in (
            "anthropic_key",
            "github_token",
            "roblox_cookie",
            "windows_user_path",
            "wsl_or_gitbash_user_path",
            "secret_assignment",
            "discord_bot_token",
            "twitch_stream_key",
            "private_lan_ip",
            "email_address",
            "bearer_header",
            "private_key_block",
        ):
            self.assertIn(expected_rule, rules, f"Missing rule {expected_rule} in {rules}")

        # Verify ZERO leaked raw secrets, usernames, or PEM tails in BOTH scrubbed output AND finding previews.
        previews_blob = json.dumps(findings)
        for sensitive in (
            fake_ant,
            fake_gh,
            fake_rblx,
            fake_discord,
            fake_discord_o,
            fake_twitch,
            fake_short_user,
            "AlexMercer",
            "Mercer",
            "WslRealName",
            "GitBashReal",
            fake_pass,
            fake_spaced_pass,
            fake_json_key,
            fake_hyphen_key,
            "json_bearer_secret_123456",
            "dXNlcjpwYXNzd29yZA==",
            fake_bare_tok,
            fake_pem_tail,
            "MIIEowIBAAKCAQEA",
            "END RSA PRIVATE KEY",
            "192.168.1.42",
        ):
            self.assertNotIn(sensitive, scrubbed, f"Leaked into scrubbed text: {sensitive}")
            self.assertNotIn(sensitive, previews_blob, f"Leaked into findings preview: {sensitive}")

        self.assertIn("127.0.0.1:5173", scrubbed)

    def test_catches_powershell_utf16le_logs_and_fails_closed_on_zero_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            logs = Path(td) / "logs"
            logs.mkdir()
            fake_ant = "sk-" + "ant-" + "api03-" + ("A1b2C3d4E5f6" * 3)
            # PowerShell 5.1 default UTF-16LE with BOM containing NUL bytes
            (logs / "ps_transcript.log").write_bytes(f"ANTHROPIC_API_KEY={fake_ant}\r\n".encode("utf-16"))
            (logs / "clean.log").write_text("Server ok on 127.0.0.1:5173\n", encoding="utf-8")

            res = subprocess.run([sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--check", str(logs)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertFalse(payload["clean"])
            self.assertEqual(payload["scanned_files"], 2)
            self.assertNotIn(fake_ant, res.stdout)

            # Empty directory must fail closed (never exit 0 with scanned_files=0).
            empty = Path(td) / "empty"
            empty.mkdir()
            empty_res = subprocess.run([sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--check", str(empty)], capture_output=True, text=True)
            self.assertEqual(empty_res.returncode, 2)
            self.assertFalse(json.loads(empty_res.stdout)["clean"])

    def test_spaced_usernames_crlf_quotes_powershell_prompt_and_non_overredaction(self) -> None:
        win_esc = "C:" + "\\\\Users\\\\" + "Alex Mercer"
        win_raw = "C:" + "\\Users\\" + "Alex Mercer"
        wsl_raw = "/mnt/c" + "/Users/" + "Alex Mercer"
        mac_raw = "/Users/" + "Alex Mercer"
        prose_user = "C:" + "\\Users\\" + "Alice"

        crlf_payload = (
            f'{{"home": "{win_esc}"}}\r\n'
            f'{{"home": "{win_esc}", "ok": true}}\n'
            f"PS {win_raw}> python app.py\r\n"
            f'HOME="{win_raw}"\r\n'
            f'{{"home": "{wsl_raw}"}}\r\n'
            f'cd "{mac_raw}" && ls\r\n'
            f'Error at {prose_user} says "boom"\r\n'
        )
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "crlf.log"
            f.write_bytes(crlf_payload.encode("utf-8"))
            chk = subprocess.run([sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--check", str(f)], capture_output=True, text=True)
            self.assertEqual(chk.returncode, 2)
            self.assertNotIn("Mercer", chk.stdout)
            self.assertNotIn("Alice", chk.stdout)

            red = subprocess.run([sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--redact", str(f)], capture_output=True)
            self.assertEqual(red.returncode, 0, red.stderr.decode("utf-8", errors="replace"))
            self.assertNotIn(b"\r\r\n", red.stdout)
            red_text = red.stdout.decode("utf-8")
            self.assertEqual(len(red_text.splitlines()), 7)
            self.assertNotIn("Mercer", red_text)
            self.assertNotIn("Alex", red_text)
            self.assertNotIn("Alice", red_text)
            # Matched non-over-redaction control: unquoted prose after username survives intact.
            self.assertIn('Error at <USER_HOME> says "boom"', red_text)
            self.assertIn('"ok": true', red_text)
            self.assertIn("python app.py", red_text)

            # Also verify --redact --out preserves exact CRLF bytes (no \r\r\n inflation) and exact line count.
            out_file = Path(td) / "scrubbed.log"
            red_out = subprocess.run([sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--redact", str(f), "--out", str(out_file)], capture_output=True)
            self.assertEqual(red_out.returncode, 0, red_out.stderr.decode("utf-8", errors="replace"))
            out_bytes = out_file.read_bytes()
            self.assertNotIn(b"\r\r\n", out_bytes)
            self.assertEqual(len(out_bytes.decode("utf-8").splitlines()), 7)
            self.assertNotIn(b"Mercer", out_bytes)

            # Verify --redact --out write error fails cleanly with zero host path leak.
            bad_out = Path(td) / "SecretUserFolder" / "missing_dir" / "out.log"
            bad_res = subprocess.run([sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--redact", str(f), "--out", str(bad_out)], capture_output=True, text=True)
            self.assertEqual(bad_res.returncode, 1)
            self.assertNotIn("SecretUserFolder", bad_res.stderr)
            self.assertNotIn("Traceback", bad_res.stderr)

    def test_oversized_and_oserror_targets_fail_closed_without_host_path_leaks(self) -> None:
        from unittest import mock

        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "SecretUserFolder"
            d.mkdir()
            (d / "clean.log").write_text("all clear\n", encoding="utf-8")
            big_log = d / "huge.log"
            with big_log.open("wb") as fh:
                fh.seek(onair_scrub.MAX_SCAN_BYTES + 10)
                fh.write(b"x")

            res = subprocess.run([sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--check", str(d)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 2, res.stdout)
            payload = json.loads(res.stdout)
            self.assertFalse(payload["clean"])
            self.assertEqual(payload["unscanned_error_count"], 1)
            self.assertNotIn("SecretUserFolder", res.stdout)

            # Verify OSError path non-leak in both scan_paths and --redact CLI.
            locked = d / "locked.log"
            locked.write_text("ok\n", encoding="utf-8")
            err = PermissionError(13, "Permission denied", str(locked))
            with mock.patch.object(Path, "read_bytes", side_effect=err):
                scan_res = onair_scrub.scan_paths([locked])
                self.assertFalse(scan_res["clean"])
                self.assertEqual(scan_res["unscanned_error_count"], 1)
                self.assertNotIn("SecretUserFolder", json.dumps(scan_res))

                import io
                buf_err = io.StringIO()
                with mock.patch.object(sys, "stderr", buf_err):
                    rc = onair_scrub.main(["--redact", str(locked)])
                self.assertEqual(rc, 1)
                self.assertNotIn("SecretUserFolder", buf_err.getvalue())
                self.assertNotIn("Traceback", buf_err.getvalue())

    def test_scans_inside_explicit_control_booth_subdir(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            logs_dir = Path(td) / ".control-booth" / "logs"
            logs_dir.mkdir(parents=True)
            (logs_dir / "dirty.log").write_text("DISCORD_TOKEN=my_secret_bot_token_value_12345\n", encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--check", str(logs_dir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["scanned_files"], 1)
            self.assertFalse(payload["clean"])

    def test_clean_log_passes_and_redact_cli_strips_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "clean.log"
            log.write_text("Vite server live at http://127.0.0.1:5173\nBuild ok in 140ms\n", encoding="utf-8")
            res = subprocess.run([sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--check", str(log)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue(json.loads(res.stdout)["clean"])

        fake_key = "AIza" + "SyD9876543210abcdefGHIJKLMN0123456"
        red = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--redact", "--stdin"],
            input=f"key={fake_key}\nok\n",
            capture_output=True,
            text=True,
        )
        self.assertEqual(red.returncode, 0, red.stderr)
        self.assertNotIn(fake_key, red.stdout)
        self.assertIn("<REDACTED:GOOGLE_KEY>", red.stdout)

    def test_stdin_handles_crlf_utf16le_cp1252_and_binary_without_traceback_or_path_leak(self) -> None:
        win_raw = "C:" + "\\Users\\" + "Alex Mercer"
        fake_ant = "sk-ant-" + "api03-ABCDEF1234567890abcdef1234567890"

        # (a) Raw CRLF bytes via --redact --stdin must preserve exact CRLF (no \r\r\n inflation).
        crlf_bytes = (
            f"PS {win_raw}> run\r\n"
            'Error at C:\\Users\\Alice says "boom"\r\n'
        ).encode("utf-8")
        crlf_res = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--redact", "--stdin"],
            input=crlf_bytes,
            capture_output=True,
        )
        self.assertEqual(crlf_res.returncode, 0, crlf_res.stderr.decode("utf-8", errors="replace"))
        self.assertNotIn(b"\r\r\n", crlf_res.stdout)
        self.assertIn(b"\r\n", crlf_res.stdout)
        crlf_txt = crlf_res.stdout.decode("utf-8")
        self.assertEqual(len(crlf_txt.splitlines()), 2)
        self.assertNotIn("Mercer", crlf_txt)
        self.assertIn('Error at <USER_HOME> says "boom"', crlf_txt)

        # (b) PowerShell UTF-16LE BOM piped to both --check --stdin and --redact --stdin.
        utf16_bytes = f"ANTHROPIC_API_KEY={fake_ant}\r\nPS {win_raw}> dir\r\n".encode("utf-16")
        u16_chk = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--check", "--stdin"],
            input=utf16_bytes,
            capture_output=True,
        )
        self.assertEqual(u16_chk.returncode, 2, u16_chk.stderr.decode("utf-8", errors="replace"))
        self.assertNotIn(b"Traceback", u16_chk.stderr)
        u16_payload = json.loads(u16_chk.stdout.decode("utf-8"))
        self.assertFalse(u16_payload["clean"])
        self.assertGreaterEqual(u16_payload["finding_count"], 2)
        self.assertNotIn(fake_ant, u16_chk.stdout.decode("utf-8"))
        self.assertNotIn("Mercer", u16_chk.stdout.decode("utf-8"))

        u16_red = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--redact", "--stdin"],
            input=utf16_bytes,
            capture_output=True,
        )
        self.assertEqual(u16_red.returncode, 0, u16_red.stderr.decode("utf-8", errors="replace"))
        self.assertNotIn(b"Traceback", u16_red.stderr)
        self.assertNotIn(b"\r\r\n", u16_red.stdout)
        u16_red_txt = u16_red.stdout.decode("utf-8")
        self.assertIn("<REDACTED:ANTHROPIC_KEY>", u16_red_txt)
        self.assertIn("<USER_HOME>", u16_red_txt)
        self.assertNotIn(fake_ant, u16_red_txt)
        self.assertNotIn("Mercer", u16_red_txt)

        # (c) Windows cp1252 non-UTF-8 bytes piped to --redact --stdin and --check --stdin.
        cp1252_bytes = b"hello \x93smart quote\x94 C:\\Users\\Alex Mercer\\log.txt\r\n"
        cp_red = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--redact", "--stdin"],
            input=cp1252_bytes,
            capture_output=True,
        )
        self.assertEqual(cp_red.returncode, 0, cp_red.stderr.decode("utf-8", errors="replace"))
        self.assertNotIn(b"Traceback", cp_red.stderr)
        self.assertNotIn(b"\r\r\n", cp_red.stdout)
        cp_red_txt = cp_red.stdout.decode("utf-8")
        self.assertIn("<USER_HOME>", cp_red_txt)
        self.assertNotIn("Mercer", cp_red_txt)

        cp_chk = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--check", "--stdin"],
            input=cp1252_bytes,
            capture_output=True,
        )
        self.assertEqual(cp_chk.returncode, 2, cp_chk.stderr.decode("utf-8", errors="replace"))
        self.assertNotIn(b"Traceback", cp_chk.stderr)
        self.assertFalse(json.loads(cp_chk.stdout.decode("utf-8"))["clean"])
        self.assertNotIn("Mercer", cp_chk.stdout.decode("utf-8"))

        # (d) True binary stdin fails closed cleanly on --check (exit 2) and --redact (exit 1) with zero traceback.
        bin_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
        bin_chk = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--check", "--stdin"],
            input=bin_bytes,
            capture_output=True,
        )
        self.assertEqual(bin_chk.returncode, 2, bin_chk.stderr.decode("utf-8", errors="replace"))
        self.assertNotIn(b"Traceback", bin_chk.stderr)
        bin_payload = json.loads(bin_chk.stdout.decode("utf-8"))
        self.assertFalse(bin_payload["clean"])
        self.assertEqual(bin_payload["scanned_files"], 0)
        self.assertEqual(bin_payload["unscanned_error_count"], 1)
        self.assertEqual(bin_payload["skipped"], [{"path": "<stdin>", "reason": "binary"}])

        bin_red = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "onair_scrub.py"), "--redact", "--stdin"],
            input=bin_bytes,
            capture_output=True,
        )
        self.assertEqual(bin_red.returncode, 1)
        self.assertNotIn(b"Traceback", bin_red.stderr)
        self.assertIn("binary", json.loads(bin_red.stderr.decode("utf-8"))["error"].lower())


class TestRigHeadroom(unittest.TestCase):
    def test_live_probe_cli_returns_valid_schema(self) -> None:
        res = subprocess.run([sys.executable, "-B", str(SCRIPTS / "rig_headroom.py")], capture_output=True, text=True, check=True)
        data = json.loads(res.stdout)
        self.assertIn(data["status"], ("GREEN", "YELLOW", "REDLINE"))
        self.assertIn(data["vram_telemetry"], ("ok", "unavailable"))
        self.assertIn(data["ram_telemetry"], ("ok", "unavailable"))
        self.assertIsInstance(data["process_probe_ok"], bool)

    def test_honest_unavailable_telemetry_and_redline_throttling(self) -> None:
        no_gpu = rig_headroom.evaluate_headroom(16, 32768, 24000, [], [], process_probe_ok=False)
        self.assertEqual(no_gpu["vram_telemetry"], "unavailable")
        self.assertFalse(no_gpu["process_probe_ok"])
        self.assertLessEqual(no_gpu["recommended_worker_cap"], 3)

        red = rig_headroom.evaluate_headroom(
            cores=24,
            ram_total_mb=65536,
            ram_avail_mb=32000,
            gpus=[{"name": "RTX 4090", "vram_total_mb": 24576, "vram_used_mb": 22500, "vram_free_mb": 2076, "vram_used_pct": 91.6, "gpu_util_pct": 95}],
            broadcast_procs=["obs64.exe"],
        )
        self.assertEqual(red["status"], "REDLINE")
        self.assertEqual(red["recommended_worker_cap"], 1)


class TestShowboardAndCheckpointsCLI(unittest.TestCase):
    def test_showboard_preserves_worker_cap_and_handles_concurrent_reads_and_writes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            state = Path(td) / ".control-booth" / "booth-state.json"

            def run_sb(*args: str) -> dict:
                r = subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), *args], capture_output=True, text=True, check=True)
                return json.loads(r.stdout)

            run_sb("init", "--session-id", "test-stream", "--obs-live", "--worker-cap", "2")
            # Re-initializing without --worker-cap must NOT reset worker_cap back to 4.
            reinit = run_sb("init")
            self.assertEqual(reinit["session"]["worker_cap"], 2)

            run_sb("register-proto", "--id", "compact-cars", "--dir", td, "--engine", "web-threejs", "--loop", "arcade drift heist", "--url", "http://127.0.0.1:5173", "--assets", "src/vehicles/CompactCar.ts")
            run_sb("focus", "--proto", "compact-cars", "--subsystem", "lighting")
            run_sb("alias", "--action", "set", "--phrase", "hyper smell", "--meaning", "micro-detail PBR")
            loc = run_sb("locate", "--query", "CompactCar")
            self.assertEqual(len(loc["prototypes"]), 1)

            errors: list[Exception] = []

            def writer(idx: int) -> None:
                try:
                    run_sb("riff", "--action", "park", "--proto", "compact-cars", "--idea", f"concurrent idea {idx}")
                except Exception as exc:
                    errors.append(exc)

            def reader() -> None:
                try:
                    for _ in range(3):
                        run_sb("locate", "--query", "compact")
                except Exception as exc:
                    errors.append(exc)

            threads = [threading.Thread(target=writer, args=(i,)) for i in range(5)] + [threading.Thread(target=reader) for _ in range(2)]
            for th in threads:
                th.start()
            for th in threads:
                th.join()
            self.assertEqual(errors, [])
            self.assertEqual(len(showboard.load_state(state)["parked_riffs"]), 5)

    def test_git_cli_checkpoint_preserves_booth_state_real_index_and_removes_post_checkpoint_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            subprocess.run(["git", "-C", str(root), "init"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(root), "config", "user.email", "test@local"], check=True)
            subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
            (root / "src" / "lighting").mkdir(parents=True)
            (root / "src" / "vehicles").mkdir(parents=True)
            (root / "src" / "lighting" / "sun.ts").write_text("sun-v1\n", encoding="utf-8")
            (root / "src" / "vehicles" / "car.ts").write_text("car-v1\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(root), "commit", "-m", "init"], check=True, capture_output=True)

            # Stage a user change in the real Git index AND create live .control-booth/booth-state.json.
            (root / "staged_by_user.ts").write_text("staged\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "staged_by_user.ts"], check=True)
            head_before = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
            index_before = subprocess.check_output(["git", "-C", str(root), "diff", "--cached", "--name-only"], text=True).strip()

            state = root / ".control-booth" / "booth-state.json"
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "init"], check=True, capture_output=True)

            # Two back-to-back saves with the same label must yield distinct checkpoint IDs.
            s1 = json.loads(subprocess.check_output([sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "save", "--root", td, "--label", "same"], text=True))
            s2 = json.loads(subprocess.check_output([sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "save", "--root", td, "--label", "same"], text=True))
            self.assertEqual(s1["backend"], "git-ref")
            self.assertNotEqual(s1["id"], s2["id"])

            # Add a new parked riff to booth-state.json, break lighting + add a stray file in lighting, and upgrade car.ts.
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "riff", "--action", "park", "--idea", "keep-this-riff"], check=True, capture_output=True)
            (root / "src" / "lighting" / "sun.ts").write_text("BROKEN\n", encoding="utf-8")
            (root / "src" / "lighting" / "broken_new.ts").write_text("BAD\n", encoding="utf-8")
            (root / "src" / "vehicles" / "car.ts").write_text("car-v2\n", encoding="utf-8")

            rb = json.loads(subprocess.check_output(
                [sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "rollback", "--root", td, "--ref", s2["id"], "--paths", "src/lighting"],
                text=True,
            ))
            self.assertTrue(rb["ok"])
            # Lighting restored and broken_new.ts deleted; car-v2 untouched; booth-state.json kept riff; Git HEAD & real index untouched.
            self.assertEqual((root / "src" / "lighting" / "sun.ts").read_text(encoding="utf-8"), "sun-v1\n")
            self.assertFalse((root / "src" / "lighting" / "broken_new.ts").exists())
            self.assertEqual((root / "src" / "vehicles" / "car.ts").read_text(encoding="utf-8"), "car-v2\n")
            self.assertEqual(len(showboard.load_state(state)["parked_riffs"]), 1)
            self.assertEqual(subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip(), head_before)
            self.assertEqual(subprocess.check_output(["git", "-C", str(root), "diff", "--cached", "--name-only"], text=True).strip(), index_before)

    def test_parent_git_repo_subdir_uses_sidecar_and_isolates_siblings(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            parent = Path(td)
            subprocess.run(["git", "-C", str(parent), "init"], check=True, capture_output=True)
            proto_a = parent / "proto-a"
            proto_b = parent / "proto-b"
            proto_a.mkdir()
            proto_b.mkdir()
            (proto_a / "a.ts").write_text("a-v1\n", encoding="utf-8")
            (proto_b / "b.ts").write_text("b-sacred\n", encoding="utf-8")

            saved = json.loads(subprocess.check_output([sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "save", "--root", str(proto_a), "--label", "a1"], text=True))
            self.assertEqual(saved["backend"], "sidecar")

            (proto_a / "a.ts").write_text("a-broken\n", encoding="utf-8")
            (proto_a / "stray.ts").write_text("remove-me\n", encoding="utf-8")
            (proto_b / "b_new.ts").write_text("sibling-untracked\n", encoding="utf-8")

            rb = json.loads(subprocess.check_output([sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "rollback", "--root", str(proto_a), "--ref", saved["id"]], text=True))
            self.assertTrue(rb["ok"])
            self.assertEqual((proto_a / "a.ts").read_text(encoding="utf-8"), "a-v1\n")
            self.assertFalse((proto_a / "stray.ts").exists())
            # Sibling prototype in parent repo must be completely untouched.
            self.assertEqual((proto_b / "b.ts").read_text(encoding="utf-8"), "b-sacred\n")
            self.assertTrue((proto_b / "b_new.ts").exists())

            # Path traversal in --ref must be rejected cleanly.
            trav = subprocess.run([sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "rollback", "--root", str(proto_a), "--ref", "../../outside"], capture_output=True, text=True)
            self.assertNotEqual(trav.returncode, 0)

    def test_sidecar_rollback_preserves_large_binary_assets_and_rejects_empty_paths(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "script.py").write_text("v1 = True\n", encoding="utf-8")
            big_blend = root / "hero_scene.blend"
            with big_blend.open("wb") as fh:
                fh.seek(50_000_002)
                fh.write(b"\x01")

            saved = json.loads(subprocess.check_output([sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "save", "--root", td, "--label", "big-asset"], text=True))
            self.assertEqual(saved["backend"], "sidecar")
            self.assertEqual(saved["skipped_count"], 1)

            (root / "script.py").write_text("BROKEN\n", encoding="utf-8")
            (root / "temp_junk.py").write_text("junk\n", encoding="utf-8")

            # Empty --paths "" must fail closed without mutating files.
            bad = subprocess.run([sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "rollback", "--root", td, "--ref", saved["id"], "--paths", ""], capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertEqual((root / "script.py").read_text(encoding="utf-8"), "BROKEN\n")

            # Full rollback restores script.py, removes small post-checkpoint temp_junk.py, and PRESERVES untouched >50MB hero_scene.blend.
            rb = json.loads(subprocess.check_output([sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "rollback", "--root", td, "--ref", saved["id"]], text=True))
            self.assertTrue(rb["ok"])
            self.assertEqual((root / "script.py").read_text(encoding="utf-8"), "v1 = True\n")
            self.assertFalse((root / "temp_junk.py").exists())
            self.assertTrue(big_blend.exists())
            self.assertGreater(big_blend.stat().st_size, 50_000_000)

    def test_drain_subcommand_saves_checkpoint_and_pauses_lane(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "biome.ts").write_text("export const biome = 'lava';\n", encoding="utf-8")
            state = root / ".control-booth" / "booth-state.json"
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "init"], check=True, capture_output=True)
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "register-proto", "--id", "lava-beach", "--dir", td, "--engine", "web-threejs", "--loop", "explore"], check=True, capture_output=True)
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "lane", "--proto", "lava-beach", "--name", "biomes", "--status", "RUNNING"], check=True, capture_output=True)
            res = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "drain", "--root", td, "--state", str(state), "--proto", "lava-beach", "--lane", "biomes"],
                capture_output=True,
                text=True,
                check=True,
            )
            payload = json.loads(res.stdout)
            self.assertEqual(payload["final_state"], "PAUSED")
            board = showboard.load_state(state)
            lane = next(d for d in board["departments"] if d["lane"] == "biomes")
            self.assertEqual(lane["state"], "PAUSED")
            self.assertEqual(lane["cp"], payload["checkpoint"]["id"])


class TestPreCutGateAndSelfCheck(unittest.TestCase):
    def test_png_frame_detector_adversarial_matrix_and_real_assets(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            cases_fail = [
                ("black8.png", dict(mode="black", bit_depth=8, color_type=2)),
                ("white8.png", dict(mode="white", bit_depth=8, color_type=2)),
                ("flat_magenta.png", dict(mode="flat_magenta", bit_depth=8, color_type=2)),
                ("black16.png", dict(mode="black", bit_depth=16, color_type=2)),
                ("corrupt16.png", dict(mode="textured", bit_depth=16, color_type=2, corrupt_idat=True)),
                ("black_plte.png", dict(mode="black", bit_depth=8, color_type=3)),
                ("corrupt_plte.png", dict(mode="textured", bit_depth=8, color_type=3, corrupt_idat=True)),
                ("adam7.png", dict(mode="black", bit_depth=8, color_type=2, interlace=1)),
                ("transparent_rgba.png", dict(mode="transparent", bit_depth=8, color_type=6)),
            ]
            for name, kwargs in cases_fail:
                p = d / name
                _make_png(p, 128, 128, **kwargs)
                res = precut_gate.inspect_png_frame(p)
                self.assertFalse(res["ok"], f"{name} should fail closed, got {res}")

            for name, kwargs in [
                ("good8.png", dict(mode="textured", bit_depth=8, color_type=2)),
                ("good16.png", dict(mode="textured", bit_depth=16, color_type=2)),
                ("good_plte.png", dict(mode="textured", bit_depth=8, color_type=3)),
                ("good_rgba.png", dict(mode="textured", bit_depth=8, color_type=6)),
            ]:
                p = d / name
                _make_png(p, 128, 128, **kwargs)
                res = precut_gate.inspect_png_frame(p)
                self.assertTrue(res["ok"], f"{name} should pass, got {res}")

            # Real PIL-encoded filtered artwork PNGs
            self.assertTrue(precut_gate.inspect_png_frame(REPO_ROOT / "skills" / "control-booth" / "assets" / "cal-riggs-avatar.png")["ok"])
            self.assertTrue(precut_gate.inspect_png_frame(REPO_ROOT / "artwork" / "Control Booth.png")["ok"])

            # Locked/unreadable PNG frame must fail closed cleanly with zero traceback or host path leak.
            from unittest import mock
            import io

            secret_dir = d / "SecretStreamOwner"
            secret_dir.mkdir()
            locked_png = secret_dir / "capture.png"
            _make_png(locked_png, 128, 128, "textured")
            state = d / "booth-state.json"
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "init"], check=True, capture_output=True)
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "register-proto", "--id", "demo", "--dir", td, "--engine", "web", "--loop", "play"], check=True, capture_output=True)
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "checkpoint", "--proto", "demo", "--ref", "cp-01"], check=True, capture_output=True)

            err = PermissionError(13, "Permission denied", str(locked_png))
            buf_out = io.StringIO()
            buf_err = io.StringIO()
            with mock.patch.object(Path, "read_bytes", side_effect=err), mock.patch.object(sys, "stdout", buf_out), mock.patch.object(sys, "stderr", buf_err):
                rc = precut_gate.main(["--state", str(state), "--frame", str(locked_png)])
            self.assertEqual(rc, 2)
            self.assertNotIn("SecretStreamOwner", buf_out.getvalue() + buf_err.getvalue())
            self.assertNotIn("Traceback", buf_out.getvalue() + buf_err.getvalue())
            gate_payload = json.loads(buf_out.getvalue())
            self.assertEqual(gate_payload["verdict"], "HOLD_PROGRAM")
            self.assertFalse(gate_payload["checks"]["frame_sanity"]["ok"])
            self.assertIn("capture.png", gate_payload["checks"]["frame_sanity"]["error"])

    def test_precut_gate_blocks_direct_and_redirect_ssrf(self) -> None:
        self.assertFalse(precut_gate.check_loopback_url("https://example.com/")["ok"])

        class RedirectHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                if self.path == "/redir":
                    self.send_response(302)
                    self.send_header("Location", "https://example.com/steal")
                    self.end_headers()
                else:
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b"<html><body>Live Showcase OK</body></html>")

            def log_message(self, fmt: str, *args: object) -> None:
                pass

        with socketserver.TCPServer(("127.0.0.1", 0), RedirectHandler) as srv:
            port = srv.server_address[1]
            th = threading.Thread(target=srv.serve_forever, daemon=True)
            th.start()
            try:
                self.assertTrue(precut_gate.check_loopback_url(f"http://127.0.0.1:{port}/")["ok"])
                redir = precut_gate.check_loopback_url(f"http://127.0.0.1:{port}/redir")
                self.assertFalse(redir["ok"], redir)
                self.assertIn("non-loopback", redir["error"])
            finally:
                srv.shutdown()

    def test_precut_gate_cli_handles_go_dirty_empty_scrub_and_corrupt_state_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            state = root / "booth-state.json"
            clean_log = root / "stage.log"
            dirty_log = root / "leak.log"
            empty_dir = root / "empty_logs"
            empty_dir.mkdir()
            good_png = root / "frame.png"
            clean_log.write_text("Shader compiled cleanly\n", encoding="utf-8")
            dirty_log.write_text("Leaked path " + "C:" + "\\Users\\" + "xQc\\secret.txt\n", encoding="utf-8")
            _make_png(good_png, 128, 128, "textured")

            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "init"], check=True, capture_output=True)
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "register-proto", "--id", "demo", "--dir", td, "--engine", "web-threejs", "--loop", "drive"], check=True, capture_output=True)
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "checkpoint", "--proto", "demo", "--ref", "cp-01", "--note", "ok"], check=True, capture_output=True)

            go = subprocess.run([sys.executable, "-B", str(SCRIPTS / "precut_gate.py"), "--state", str(state), "--scrub", str(clean_log), "--frame", str(good_png)], capture_output=True, text=True)
            self.assertEqual(go.returncode, 0, go.stdout + go.stderr)
            self.assertEqual(json.loads(go.stdout)["verdict"], "GO")

            hold = subprocess.run([sys.executable, "-B", str(SCRIPTS / "precut_gate.py"), "--state", str(state), "--scrub", str(dirty_log), "--frame", str(good_png)], capture_output=True, text=True)
            self.assertEqual(hold.returncode, 2)
            self.assertNotIn("xQc", hold.stdout)
            self.assertEqual(json.loads(hold.stdout)["verdict"], "HOLD_PROGRAM")

            # Empty scrub dir must fail closed (never silent 0-file pass).
            empty_hold = subprocess.run([sys.executable, "-B", str(SCRIPTS / "precut_gate.py"), "--state", str(state), "--scrub", str(empty_dir)], capture_output=True, text=True)
            self.assertEqual(empty_hold.returncode, 2)
            self.assertEqual(json.loads(empty_hold.stdout)["verdict"], "HOLD_PROGRAM")

            # Corrupt syntax AND schema-corrupt JSON state files must return clean JSON HOLD_PROGRAM with zero Python traceback.
            state.write_text("{corrupt json", encoding="utf-8")
            corrupt = subprocess.run([sys.executable, "-B", str(SCRIPTS / "precut_gate.py"), "--state", str(state)], capture_output=True, text=True)
            self.assertEqual(corrupt.returncode, 2)
            self.assertNotIn("Traceback", corrupt.stderr + corrupt.stdout)
            self.assertEqual(json.loads(corrupt.stdout)["verdict"], "HOLD_PROGRAM")

            state.write_text('{"active_focus": null, "prototypes": []}', encoding="utf-8")
            schema_corrupt = subprocess.run([sys.executable, "-B", str(SCRIPTS / "precut_gate.py"), "--state", str(state)], capture_output=True, text=True)
            self.assertEqual(schema_corrupt.returncode, 2)
            self.assertNotIn("Traceback", schema_corrupt.stderr + schema_corrupt.stdout)
            self.assertEqual(json.loads(schema_corrupt.stdout)["verdict"], "HOLD_PROGRAM")

    def test_stack_probe_never_leaks_secret_values(self) -> None:
        secret = "TOP_SECRET_VALUE_SHOULD_NEVER_PRINT_99999"
        env = dict(os.environ)
        env["OPENAI_API_KEY"] = secret
        res = subprocess.run([sys.executable, "-B", str(SCRIPTS / "stack_probe.py"), "--root", str(REPO_ROOT)], env=env, capture_output=True, text=True, check=True)
        self.assertNotIn(secret, res.stdout)
        self.assertTrue(json.loads(res.stdout)["env_keys_present"]["OPENAI_API_KEY"])

    def test_self_check_passes_in_bundle_and_standalone_skill_modes_with_zero_writes(self) -> None:
        # 1. Full repo-bundle mode
        res = subprocess.run([sys.executable, "-B", str(SCRIPTS / "self_check.py")], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        data = json.loads(res.stdout)
        self.assertTrue(data["ok"], data)
        self.assertEqual(data["mode"], "repo-bundle")
        self.assertEqual(data["skill_count"], 38)
        self.assertEqual(data["faculty_core_count"], 19)

        # 2. Advertised standalone skill install mode (copied into <tmp>/host/skills/control-booth/)
        with tempfile.TemporaryDirectory() as td:
            host_dir = Path(td) / "host"
            host_dir.mkdir(parents=True, exist_ok=True)
            (host_dir / "unrelated_secret.txt").write_text("C:" + "\\Users\\" + "ShouldNotBeScanned\\x\n", encoding="utf-8")
            installed = host_dir / "skills" / "control-booth"
            shutil.copytree(REPO_ROOT / "skills" / "control-booth", installed, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            # Run self_check, precut_gate, and booth_checkpoint drain WITHOUT -B to prove zero .pyc pollution in installed skill folder.
            sa = subprocess.run([sys.executable, str(installed / "scripts" / "self_check.py")], capture_output=True, text=True)
            self.assertEqual(sa.returncode, 0, sa.stdout + sa.stderr)
            sa_data = json.loads(sa.stdout)
            self.assertTrue(sa_data["ok"], sa_data)
            self.assertEqual(sa_data["mode"], "standalone-skill")
            self.assertEqual(sa_data["faculty_core_count"], 19)

            ws = Path(td) / "workspace"
            ws.mkdir()
            (ws / "app.ts").write_text("ok\n", encoding="utf-8")
            ws_state = ws / ".control-booth" / "booth-state.json"
            subprocess.run([sys.executable, str(installed / "scripts" / "showboard.py"), "--state", str(ws_state), "init"], check=True, capture_output=True)
            subprocess.run([sys.executable, str(installed / "scripts" / "showboard.py"), "--state", str(ws_state), "register-proto", "--id", "p1", "--dir", str(ws), "--engine", "web", "--loop", "play"], check=True, capture_output=True)
            subprocess.run([sys.executable, str(installed / "scripts" / "booth_checkpoint.py"), "drain", "--root", str(ws), "--state", str(ws_state), "--proto", "p1", "--lane", "art"], check=True, capture_output=True)
            pg = subprocess.run([sys.executable, str(installed / "scripts" / "precut_gate.py"), "--state", str(ws_state)], capture_output=True, text=True)
            self.assertEqual(pg.returncode, 0, pg.stdout + pg.stderr)

            pyc_files = list(installed.rglob("*.pyc"))
            self.assertEqual(pyc_files, [], f"Scripts polluted installed skill dir with .pyc files: {pyc_files}")

    def test_precut_gate_handles_malformed_port_http_exception_without_traceback(self) -> None:
        bad = precut_gate.check_loopback_url("http://127.0.0.1:badport/")
        self.assertFalse(bad["ok"])
        self.assertIn("error", bad)

        bad_v6 = precut_gate.check_loopback_url("http://[invalid-ipv6/")
        self.assertFalse(bad_v6["ok"])
        self.assertIn("error", bad_v6)

        with tempfile.TemporaryDirectory() as td:
            state = Path(td) / "booth-state.json"
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "init"], check=True, capture_output=True)
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "register-proto", "--id", "demo", "--dir", td, "--engine", "web", "--loop", "play"], check=True, capture_output=True)
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "showboard.py"), "--state", str(state), "checkpoint", "--proto", "demo", "--ref", "cp-01"], check=True, capture_output=True)
            cli = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "precut_gate.py"), "--state", str(state), "--url", "http://[invalid-ipv6/"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(cli.returncode, 2)
            self.assertNotIn("Traceback", cli.stderr + cli.stdout)
            payload = json.loads(cli.stdout)
            self.assertEqual(payload["verdict"], "HOLD_PROGRAM")
            self.assertFalse(payload["checks"]["stage_liveness"]["ok"])

    def test_booth_checkpoint_sanitizes_oserror_and_git_stderr_without_path_leak(self) -> None:
        import booth_checkpoint
        import io
        from unittest import mock

        with tempfile.TemporaryDirectory() as td:
            secret_root = Path(td) / "SecretStreamOwner" / "proto"
            secret_root.mkdir(parents=True)
            buf_err = io.StringIO()
            err = PermissionError(13, "Permission denied", str(secret_root / "locked.txt"))
            with mock.patch.object(booth_checkpoint, "_sidecar_save", side_effect=err), mock.patch.object(sys, "stderr", buf_err):
                rc = booth_checkpoint.main(["save", "--root", str(secret_root), "--label", "test"])
            self.assertEqual(rc, 1)
            self.assertNotIn("SecretStreamOwner", buf_err.getvalue())
            self.assertNotIn("Traceback", buf_err.getvalue())
            self.assertIn("os_error:", json.loads(buf_err.getvalue())["error"])

            # Real, unmocked subprocess check_output failure inside a Git repo with canary parent path
            git_repo = Path(td) / "SecretStreamOwner" / "real_git_repo"
            git_repo.mkdir(parents=True)
            subprocess.run(["git", "-C", str(git_repo), "init"], check=True, capture_output=True)
            (git_repo / "app.ts").write_text("console.log('hi');\n", encoding="utf-8")
            bad_env = dict(os.environ)
            bad_env["GIT_AUTHOR_DATE"] = "not-a-valid-date"
            real_fail = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "booth_checkpoint.py"), "save", "--root", str(git_repo), "--label", "boom"],
                env=bad_env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(real_fail.returncode, 1)
            self.assertNotIn("fatal:", real_fail.stderr.lower())
            self.assertNotIn("SecretStreamOwner", real_fail.stderr + real_fail.stdout)
            self.assertNotIn("Traceback", real_fail.stderr + real_fail.stdout)
            self.assertEqual(json.loads(real_fail.stderr), {"ok": False, "error": "git_error:returncode=128"})


class TestNovaV7EngineMindAndLoadout(unittest.TestCase):
    def test_loadout_manifest_enforces_38_skills_19_mind_cores_mitnc11_and_exclusions(self) -> None:
        lm = json.loads((REPO_ROOT / "LOADOUT-MANIFEST.json").read_text(encoding="utf-8"))
        skill_ids = {s["id"] for s in lm["skills"]}
        self.assertEqual(len(skill_ids), 38)
        self.assertNotIn("parallax-video-editing", skill_ids)
        for must_have in (
            "control-booth",
            "nova-operations",
            "cognitive-continuity",
            "commonplace",
            "yammerknit",
            "play-foundry",
            "orpheus-music-creation",
            "voice-creation",
            "bloomfield-theme-studio",
            "signalhouse",
            "dennis-stratton-project-management",
            "beryl-it-tech",
            "cybersecurity-fieldcraft",
            "software-verification",
            "verification-reviewer",
        ):
            self.assertIn(must_have, skill_ids)

        cores_dir = REPO_ROOT / "skills" / "control-booth" / "references" / "mind" / "faculty-cores"
        self.assertEqual(len(list(cores_dir.glob("*.core.md"))), 19)

        lic = (REPO_ROOT / "LICENSE").read_text(encoding="utf-8")
        lic_md = (REPO_ROOT / "LICENSE.md").read_text(encoding="utf-8")
        self.assertIn("LicenseRef-MITNC-1.1", lic)
        self.assertIn("MIT + No Capture License (MITNC-1.1)", lic)
        self.assertIn("LicenseRef-MITNC-1.1", lic_md)

        agents_md = (REPO_ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Cal Riggs", agents_md)
        self.assertIn("MIND Prime", agents_md)
        self.assertIn("Hot Mic Behind the Glass", agents_md)
        self.assertNotIn("while remaining **Nova**", agents_md)

        mp = json.loads((REPO_ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(mp["plugins"][0]["name"], "control-booth")

        # Verify self-contained GitHub Pages Playground & local media assets
        docs_html = REPO_ROOT / "docs" / "index.html"
        self.assertTrue(docs_html.is_file())
        self.assertTrue((REPO_ROOT / "docs" / "media" / "Control Booth.png").is_file())
        self.assertTrue((REPO_ROOT / "docs" / "media" / "cal-riggs-avatar.png").is_file())
        html_txt = docs_html.read_text(encoding="utf-8")
        self.assertIn("Cal Riggs", html_txt)
        self.assertIn("media/Control Booth.png", html_txt)
        self.assertIn("media/cal-riggs-avatar.png", html_txt)
        self.assertNotIn("https://cdn.", html_txt)

    def test_nova_v7_control_booth_estate_wake_associative_memory_worldline_and_hook(self) -> None:
        ops_scripts = REPO_ROOT / "skills" / "nova-operations" / "scripts"
        est_py = ops_scripts / "nova_estate.py"
        hook_py = ops_scripts / "novarag_hook.py"

        with tempfile.TemporaryDirectory(prefix="cb_v1_test_") as td:
            root = Path(td) / "estate"
            lad = Path(td) / "localappdata"
            lad.mkdir()
            env = {
                k: v
                for k, v in os.environ.items()
                if not k.startswith(("NOVA_", "CONTROL_BOOTH_", "DUNBAR_", "CORKBOARD_", "DENNIS_"))
            }
            env["LOCALAPPDATA"] = str(lad)
            env["XDG_CONFIG_HOME"] = str(Path(td) / "xdg_config")
            env["XDG_DATA_HOME"] = str(Path(td) / "xdg_data")

            # 1. Verify isolated default Control Booth root (never collides with Nova)
            iso_cmd = (
                f"import sys; sys.path.insert(0, {str(ops_scripts)!r}); "
                "import nova_estate, novarag_engine; "
                "print(nova_estate.platform_default_root()); "
                "print(novarag_engine.platform_default_root()); "
                "print(nova_estate.current_estate_locator_path()); "
                "print(novarag_engine.current_estate_locator_path())"
            )
            iso = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", iso_cmd], capture_output=True, text=True, env=env, check=True)
            p_lines = [ln.strip() for ln in iso.stdout.strip().splitlines()]
            self.assertEqual(len(p_lines), 4)
            self.assertEqual(p_lines[0], p_lines[1])
            self.assertEqual(p_lines[2], p_lines[3])
            self.assertIn("control booth", p_lines[0].lower().replace("-", " "))
            self.assertIn("control booth", p_lines[2].lower().replace("-", " "))

            # 2. Read-only recon creates zero estate files and identifies Control Booth v1.0.0
            recon_res = subprocess.run([sys.executable, "-B", "-X", "utf8", str(est_py), "recon", "--root", str(root), "--json"], capture_output=True, text=True, env=env)
            self.assertEqual(recon_res.returncode, 0, recon_res.stderr)
            recon = json.loads(recon_res.stdout)
            self.assertEqual(recon["edition"], "Control Booth")
            self.assertEqual(recon["product_version"], "1.0.0")
            self.assertFalse(root.exists())

            # 3. Full First Wake (Self + Knowledge + Prompt Archive + Trance + NovaRAG 0-VRAM instant dual shards)
            wake_res = subprocess.run([sys.executable, "-B", "-X", "utf8", str(est_py), "wake", "--root", str(root)], capture_output=True, text=True, env=env)
            self.assertEqual(wake_res.returncode, 0, wake_res.stdout + wake_res.stderr)
            ws = json.loads(wake_res.stdout)["wake_state"]
            self.assertTrue(ws["healthy"], ws)
            self.assertEqual(ws["edition"], "Control Booth")
            self.assertEqual(ws["product_version"], "1.0.0")
            self.assertEqual(ws["novarag_rig"], "instant")
            self.assertGreaterEqual(ws["novarag_clusters"], 100)

            # 4. Associative NovaRAG dock retrieves bundled game skill + Hot-Mic wiki note in off_prem compartment
            dock_res = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(est_py), "run", "--root", str(root), "novarag", "--", "dock", "play-foundry game mechanics hot mic", "--audience", "off_prem", "--limit", "8", "--json"],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(dock_res.returncode, 0, dock_res.stderr)
            hits = json.loads(dock_res.stdout).get("hits", [])
            titles = " | ".join(str(h.get("title", "")) for h in hits)
            self.assertIn("play-foundry", titles.lower())
            self.assertIn("hot-mic", titles.lower())

            # 5. Drill MIND v2.0.0 Faculty Core in NovaRAG and confirm control-booth path binding
            drill_res = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(est_py), "run", "--root", str(root), "novarag", "--", "drill", "P1:faculty:executive-function", "--audience", "off_prem", "--json"],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(drill_res.returncode, 0, drill_res.stderr)
            self.assertIn("skills/control-booth/references/mind/faculty-cores/executive-function.core.md", drill_res.stdout)

            # 6. Opt-in Worldline capture via configure --answers, record cross-stream mark, and verify orient recalls it
            cfg_res = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(est_py), "configure", "--root", str(root), "--answers", json.dumps({"worldline_capture": "ordinary"})],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(cfg_res.returncode, 0, cfg_res.stdout + cfg_res.stderr)
            self.assertTrue(json.loads(cfg_res.stdout)["ok"])

            mark_res = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(est_py), "mark", "Swapped red coupe drift curve to snappy arcade turn-in", "--root", str(root)],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(mark_res.returncode, 0, mark_res.stdout + mark_res.stderr)

            orient_res = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(est_py), "orient", "--root", str(root)],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(orient_res.returncode, 0, orient_res.stderr)
            self.assertIn("drift curve", orient_res.stdout.lower())

            # 7. Per-turn NovaRAG peripheral whisper hook runs cleanly in fail-closed off_prem mode
            hook_payload = json.dumps({"conversation_id": "cb-test-stream-1", "prompt": "keep hot mic safe while designing arcade loops with play-foundry"})
            hook_res = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(hook_py), "--estate-root", str(root), "--harness", "claude-code", "--audience", "off_prem"],
                input=hook_payload,
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(hook_res.returncode, 0, hook_res.stderr)
            self.assertNotIn("Traceback", hook_res.stderr)
            hook_json = json.loads(hook_res.stdout)
            ctx = hook_json.get("hookSpecificOutput", {}).get("additionalContext", "")
            self.assertIn("advisory pointers only", ctx.lower())

        # 8. Dual Nova + Control Booth isolation: default wake + hook WITHOUT --estate-root ignores decoy Nova estate & NOVA_DATA_ROOT
        with tempfile.TemporaryDirectory(prefix="cb_dual_host_") as td2:
            lad2 = Path(td2) / "localappdata"
            xdg_cfg2 = Path(td2) / "xdg_config"
            xdg_dat2 = Path(td2) / "xdg_data"
            decoy_nova = Path(td2) / "SecretNovaEstate"
            for d in (lad2, xdg_cfg2, xdg_dat2, decoy_nova):
                d.mkdir(parents=True, exist_ok=True)
            # Plant decoy Nova current-estate.json locator + hostile NOVA_DATA_ROOT env var
            nova_loc_dir = lad2 / "Collaborative Dynamics" / "Nova Operations"
            nova_loc_dir.mkdir(parents=True, exist_ok=True)
            (nova_loc_dir / "current-estate.json").write_text(
                json.dumps({"format": "nova-current-estate-locator/v1", "root": str(decoy_nova)}),
                encoding="utf-8",
            )
            dual_env = {
                k: v
                for k, v in os.environ.items()
                if not k.startswith(("NOVA_", "CONTROL_BOOTH_", "DUNBAR_", "CORKBOARD_", "DENNIS_"))
            }
            dual_env["LOCALAPPDATA"] = str(lad2)
            dual_env["XDG_CONFIG_HOME"] = str(xdg_cfg2)
            dual_env["XDG_DATA_HOME"] = str(xdg_dat2)
            dual_env["NOVA_DATA_ROOT"] = str(decoy_nova)

            # Verify novarag_hook, novarag_engine, nova_estate, and wake_stage all bind to Control Booth (never decoy Nova)
            dual_check_cmd = (
                f"import sys; sys.path.insert(0, {str(ops_scripts)!r}); "
                "import nova_estate, novarag_engine, novarag_hook, wake_stage; "
                "print(nova_estate.platform_default_root()); "
                "print(novarag_engine.resolve_estate_root(None)); "
                "print(novarag_hook._resolve_estate_root_portable(None)); "
                "print(wake_stage._edition_meta())"
            )
            dc = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", dual_check_cmd], capture_output=True, text=True, env=dual_env, check=True)
            dc_lines = [ln.strip() for ln in dc.stdout.strip().splitlines()]
            self.assertEqual(dc_lines[0], dc_lines[1])
            self.assertEqual(dc_lines[0], dc_lines[2])
            self.assertNotIn("SecretNovaEstate", "\n".join(dc_lines[:3]))
            self.assertEqual(dc_lines[3], "('Control Booth', 118)")

            # Run recon before wake with non-home decoy NOVA_DATA_ROOT + custom CONTROL_BOOTH_DATA_ROOT
            recon_env = dict(dual_env)
            recon_env["NOVA_DATA_ROOT"] = "Z:\\PrivateStreamRig\\SecretNova"
            custom_booth_env = Path(td2) / "CustomBoothEnv"
            recon_env["CONTROL_BOOTH_DATA_ROOT"] = str(custom_booth_env)
            pre_recon = subprocess.run([sys.executable, "-B", "-X", "utf8", str(est_py), "recon", "--json"], capture_output=True, text=True, env=recon_env)
            self.assertEqual(pre_recon.returncode, 0, pre_recon.stderr)
            self.assertNotIn("PrivateStreamRig", pre_recon.stdout + pre_recon.stderr)
            self.assertNotIn("SecretNova", pre_recon.stdout + pre_recon.stderr)
            pre_rec_json = json.loads(pre_recon.stdout)
            self.assertEqual(pre_rec_json["edition"], "Control Booth")
            disc_sources = [e.get("source") for e in pre_rec_json.get("discovered_estates", [])]
            self.assertIn("env_CONTROL_BOOTH_DATA_ROOT", disc_sources)
            self.assertNotIn("env_NOVA_DATA_ROOT", disc_sources)

            # Run default wake (NO --root) and default novarag_hook (NO --estate-root) verbatim per INSTALL.md
            dwake = subprocess.run([sys.executable, "-B", "-X", "utf8", str(est_py), "wake"], capture_output=True, text=True, env=dual_env)
            self.assertEqual(dwake.returncode, 0, dwake.stdout + dwake.stderr)

            # Post-wake recon must classify woken estate as Control Booth (never Nova Free) and never leak decoy NOVA_DATA_ROOT
            post_recon = subprocess.run([sys.executable, "-B", "-X", "utf8", str(est_py), "recon", "--json"], capture_output=True, text=True, env=dual_env)
            self.assertEqual(post_recon.returncode, 0, post_recon.stderr)
            self.assertNotIn("SecretNovaEstate", post_recon.stdout + post_recon.stderr)
            post_rec_json = json.loads(post_recon.stdout)
            self.assertEqual(post_rec_json["existing_edition"], "Control Booth")
            plat_entries = [e for e in post_rec_json.get("discovered_estates", []) if e.get("source") == "platform_default"]
            self.assertEqual(len(plat_entries), 1)
            self.assertEqual(plat_entries[0]["edition"], "Control Booth")

            dhook = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(hook_py), "--harness", "claude-code", "--audience", "off_prem"],
                input=json.dumps({"conversation_id": "dual-host-conv-1", "prompt": "hot mic play-foundry arcade loop"}),
                capture_output=True,
                text=True,
                env=dual_env,
            )
            self.assertEqual(dhook.returncode, 0, dhook.stderr)
            dctx = json.loads(dhook.stdout).get("hookSpecificOutput", {}).get("additionalContext", "")
            self.assertIn("advisory pointers only", dctx.lower())
            self.assertNotIn("SecretNovaEstate", dhook.stdout + dhook.stderr)
            # Zero files written into decoy Nova estate
            self.assertEqual(list(decoy_nova.rglob("*")), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
