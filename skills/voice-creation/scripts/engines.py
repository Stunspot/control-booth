"""Strict local engine adapters; importable with Python's standard library only.

Preflight validates configuration, not a working inference installation. Model files
and runtimes must already exist; this module never installs or downloads anything.
"""
from __future__ import annotations

import copy
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile
import time

import audio_core

MAX_TEXT_CHARS = 2000  # Conservative per-take operational bound, not a model limit.
REQUEST_FIELDS = {"backend", "mode", "text", "description", "direction",
                  "reference_audio", "reference_text", "language", "seed",
                  "timeout_seconds", "controls"}
LANGUAGES = {"zh", "en", "ja", "ko", "de", "fr", "ru", "pt", "es", "it"}
VOX_BACKENDS = {"voxcpm2", "voxcpm2-native"}
# audio.cpp v0.7.3 encoder: 240000 samples at the pinned model's 16 kHz,
# padded in 2560-sample patches. Largest fitting reference is 238080 samples.
NATIVE_MAX_REFERENCE_SECONDS = 14.88


def capabilities(name):
    common = {"backend": name, "execution": "configured-local-runtime",
              "automatic_downloads": False, "max_text_chars": MAX_TEXT_CHARS,
              "qualification": "Capability declarations are not local execution proof."}
    if name == "cosyvoice3":
        return {**common, "modes": ["clone"], "direction": True,
                "max_reference_seconds": 30, "min_reference_sample_rate": 16000,
                "languages": "Script language; no language-selector argument",
                "controls": {"speed": {"default": 1.0, "min": 0.5, "max": 2.0},
                             "threads": {"default": 4, "min": 1, "max": 64}},
                "direction_scope": "Reference plus instruction; bounded upstream emotion, speed, volume and dialect controls, not guaranteed nuanced acting",
                "reference_text_applied": "Only without direction (zero-shot); instruct2 uses instruction instead"}
    if name == "external":
        return {**common, "execution": "external-tool-handoff", "modes": ["design", "clone", "preset"],
                "direction": "Declared by the selected tool; inspect its real interface",
                "controls": {}, "qualification": "File handoff/import only; no inference or network call by this adapter"}
    if name == "voxcpm2":
        return {**common, "modes": ["design", "clone"], "direction": True,
                "languages": "Multilingual text; no language-selector argument",
                "controls": {"cfg_value": {"default": 2.0, "exclusive_min": 0, "max": 10},
                             "inference_timesteps": {"default": 10, "min": 1, "max": 100}},
                "bounds": "Adapter operational bounds, not upstream theoretical limits",
                "clone_conditioning": "reference audio plus transcript continuation"}
    if name == "voxcpm2-native":
        return {**common, "modes": ["design", "clone"], "direction": True,
                "devices": ["cpu"],
                "max_reference_seconds": NATIVE_MAX_REFERENCE_SECONDS,
                "languages": "Multilingual text; no language-selector argument",
                "controls": {"threads": {"default": 4, "min": 1, "max": 256},
                             "cfg_value": {"default": 2.0, "exclusive_min": 0, "max": 10},
                             "inference_timesteps": {"default": 10, "min": 1, "max": 100},
                             "max_tokens": {"default": 4096, "min": 2, "max": 4096}},
                "bounds": "Adapter operational bounds, not upstream theoretical limits",
                "runtime_contract": "audio.cpp v0.7.3 VoxCPM2-compatible GGUF",
                "clone_conditioning": "reference audio plus transcript continuation"}
    if name == "qwen3-llama":
        return {**common, "modes": ["clone"], "direction": False,
                "languages": sorted(LANGUAGES), "reference_text_applied": False,
                "controls": {"threads": {"default": 4, "min": 1, "max": 256},
                             "max_tokens": {"default": 2048, "min": 1, "max": 16384},
                             "context_size": {"default": 4096, "min": 512, "max": 32768}}}
    raise ValueError(f"Unsupported backend: {name!r}; choose cosyvoice3, voxcpm2, voxcpm2-native, qwen3-llama or external")


def _keys(obj, allowed, label):
    if not isinstance(obj, dict):
        raise ValueError(f"{label} must be an object")
    unknown = set(obj) - allowed
    if unknown:
        raise ValueError(f"Unsupported {label} fields: {', '.join(sorted(map(str, unknown)))}")


def _number(value, label, low, high, *, integer=False, exclusive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite {'integer' if integer else 'number'}")
    if not math.isfinite(value) or (integer and not isinstance(value, int)):
        raise ValueError(f"{label} must be a finite {'integer' if integer else 'number'}")
    if (value <= low if exclusive else value < low) or value > high:
        raise ValueError(f"{label} outside operational range {'(' if exclusive else '['}{low}, {high}]")
    return value


def _text(value, label, limit, *, required=False):
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f"{label} must be {'nonempty ' if required else ''}text")
    if len(value) > limit or "\x00" in value:
        raise ValueError(f"{label} exceeds {limit} characters or contains a NUL")
    return value


def _local(value, label, *, directory=False):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be an absolute existing local path")
    path = Path(value)
    if not path.is_absolute() or not (path.is_dir() if directory else path.is_file()):
        raise ValueError(f"{label} must be an absolute existing {'directory' if directory else 'file'}: {value}")
    return str(path.resolve())


def _normalize(request):
    _keys(request, REQUEST_FIELDS, "request")
    r = copy.deepcopy(request)
    b = r.get("backend")
    if not isinstance(b, dict):
        raise ValueError("backend must be an object")
    name = b.get("name")
    cap = capabilities(name)
    if name == "external":
        raise ValueError("External tools use voice.py handoff and import-take, not the local render adapter")
    common = {"name", "model_revision", "device"}
    fields = ({"python", "source_dir", "model_dir"} if name == "cosyvoice3" else
              {"python", "model_dir"} if name == "voxcpm2" else
              {"executable", "model"} if name == "voxcpm2-native" else
              {"executable", "model", "mmproj"})
    _keys(b, common | fields, "backend")
    b["device"] = b.get("device", "cpu")
    if not isinstance(b["device"], str) or b["device"] not in {"cpu", "cuda"}:
        raise ValueError("backend.device must be cpu or cuda")
    if name == "voxcpm2-native" and b["device"] != "cpu":
        raise ValueError("voxcpm2-native currently supports backend.device=cpu only")
    b["model_revision"] = _text(b.get("model_revision"), "model_revision", 256, required=True)
    for key in fields:
        b[key] = _local(b.get(key), f"backend.{key}", directory=key in {"model_dir", "source_dir"})
    if name == "cosyvoice3":
        for required in ("cosyvoice3.yaml", "llm.pt", "flow.pt", "hift.pt", "campplus.onnx", "speech_tokenizer_v3.onnx", "CosyVoice-BlankEN/config.json"):
            if not (Path(b["model_dir"]) / required).is_file():
                raise ValueError(f"CosyVoice3 snapshot incomplete: missing {required}; complete explicit setup first")
        if not (Path(b["source_dir"]) / "cosyvoice/cli/cosyvoice.py").is_file():
            raise ValueError("source_dir must be the separately installed CosyVoice repository")
    if r.get("mode") not in cap["modes"]:
        raise ValueError(f"{name} does not support mode={r.get('mode')!r}; supported: {cap['modes']}")
    r["text"] = _text(r.get("text"), "text", MAX_TEXT_CHARS, required=True)
    r["description"] = _text(r.get("description"), "description", 1500)
    r["direction"] = _text(r.get("direction"), "direction", 1000)
    r["reference_text"] = _text(r.get("reference_text"), "reference_text", 6000)
    r["seed"] = _number(r.get("seed", 42), "seed", 0, 2147483647, integer=True)
    r["timeout_seconds"] = _number(r.get("timeout_seconds", 600), "timeout_seconds", 1, 3600)
    controls = r.setdefault("controls", {})
    _keys(controls, set(cap["controls"]), "controls")
    for key, spec in cap["controls"].items():
        controls[key] = _number(controls.get(key, spec["default"]), key,
                                spec.get("min", spec.get("exclusive_min")), spec["max"],
                                integer=key not in {"cfg_value", "speed"}, exclusive="exclusive_min" in spec)
    if r["mode"] == "design":
        if not r["description"].strip():
            raise ValueError("Voice design requires an audible identity description")
        if r.get("reference_audio") or r["reference_text"]:
            raise ValueError("Design cannot carry reference_audio/reference_text; choose clone")
        r["reference_audio"] = None
    else:
        if r["description"]:
            raise ValueError("Clone does not accept description; use direction for delivery where supported")
        r["reference_audio"] = _local(r.get("reference_audio"), "reference_audio")
        check = audio_core.inspect_wav(r["reference_audio"])
        reference_limit = NATIVE_MAX_REFERENCE_SECONDS if name == "voxcpm2-native" else 30 if name == "cosyvoice3" else 60
        if check["silent"] or check["duration_seconds"] > reference_limit:
            raise ValueError(f"Reference must be a non-silent PCM WAV of at most {reference_limit:g} seconds; prepare an authorized excerpt")
        if name in VOX_BACKENDS and not r["reference_text"].strip():
            raise ValueError("VoxCPM2 clone requires the exact reference_text transcript")
        if name == "cosyvoice3" and check["sample_rate"] < 16000:
            raise ValueError("CosyVoice3 reference sample rate must be at least 16000 Hz")
    if name in VOX_BACKENDS:
        if r.get("language") not in (None, ""):
            raise ValueError("VoxCPM2 has no supported language-selector control; supply the script in its intended language")
        r["language"] = None
        # The parenthetical prefix is upstream's control syntax, not spoken script.
        for key in ("description", "direction"):
            if any(c in r[key] for c in "()（）\r\n"):
                raise ValueError(f"{key} cannot contain parentheses or line breaks in VoxCPM2 instruction syntax")
        if name == "voxcpm2-native":
            # v0.7.3 scans all argv entries, including values, for option names.
            # Never let literal text that is itself one CLI option become one.
            for key in ("text", "reference_text"):
                if re.fullmatch(r"--[A-Za-z0-9][A-Za-z0-9_-]*", r[key]):
                    raise ValueError(f"{key} cannot be a bare CLI option in the native runtime; spell the spoken words explicitly")
    elif name == "cosyvoice3":
        if r.get("language") not in (None, ""):
            raise ValueError("CosyVoice3 has no language-selector control; supply the script in its intended language")
        r["language"] = None
        if not r["direction"].strip() and not r["reference_text"].strip():
            raise ValueError("CosyVoice3 without direction requires the exact reference_text transcript")
        if "<|" in r["direction"] or "|>" in r["direction"]:
            raise ValueError("Supply plain direction; the adapter adds CosyVoice3 control delimiters")
    else:
        if r["description"] or r["direction"]:
            raise ValueError("Qwen Base llama route cannot apply description/direction; choose VoxCPM2 or remove that control explicitly")
        r["language"] = r.get("language") or "en"
        if not isinstance(r["language"], str) or r["language"] not in LANGUAGES:
            raise ValueError("Unsupported Qwen --tts-lang; supported ISO codes: " + ", ".join(sorted(LANGUAGES)))
        if controls["max_tokens"] > controls["context_size"]:
            raise ValueError("max_tokens cannot exceed context_size in this adapter")
    return r


def preflight(request):
    r = _normalize(request)
    return {"backend": r["backend"]["name"], "mode": r["mode"],
            "configured_inputs_exist": True, "inference_executed": False,
            "controls": r["controls"], "seed": r["seed"],
            "device_requested": r["backend"]["device"],
            "limitation": "Does not import the model, check runtime dependencies, or establish voice quality."}


def _terminate(process):
    """Terminate only our new child/process group, never unrelated GPU processes."""
    if os.name == "nt":
        try:
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           shell=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
        except (OSError, subprocess.TimeoutExpired):
            pass
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    if process.poll() is None:
        process.kill()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        raise RuntimeError("Owned engine process did not terminate; inspect its PID before retrying") from None


def _run_process(argv, log_stream, timeout, *, offline=False):
    env = os.environ.copy()
    if offline:
        env.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_DATASETS_OFFLINE="1")
    options = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {"start_new_session": True}
    process = subprocess.Popen(argv, shell=False, stdin=subprocess.DEVNULL,
                               stdout=log_stream, stderr=subprocess.STDOUT, env=env, **options)
    try:
        status = process.wait(timeout=timeout)
    except BaseException:
        _terminate(process)
        raise
    if status:
        raise RuntimeError(f"Engine exited with code {status}")
    return status


def _build_command(r, folder, staged):
    b = r["backend"]
    if b["name"] == "cosyvoice3":
        request_path, evidence = folder / "request.json", folder / "evidence.json"
        request_path.write_text(json.dumps(r, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        return [b["python"], str(Path(__file__).with_name("cosyvoice_worker.py")),
                "--request", str(request_path), "--output", str(staged),
                "--evidence", str(evidence)], evidence
    if b["name"] == "voxcpm2":
        request_path, evidence = folder / "request.json", folder / "evidence.json"
        request_path.write_text(json.dumps(r, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        return [b["python"], str(Path(__file__).with_name("voxcpm_worker.py")),
                "--request", str(request_path), "--output", str(staged),
                "--evidence", str(evidence)], evidence
    if b["name"] == "voxcpm2-native":
        # Independently authored mapping, verified against audio.cpp v0.7.3:
        # app/cli/{main,request}.cpp and src/models/voxcpm2/session.cpp.
        c = r["controls"]
        argv = [b["executable"], "--task", "tts", "--family", "voxcpm2",
                "--model", b["model"], "--backend", "cpu", "--mode", "offline",
                "--threads", str(c["threads"]), "--seed", str(r["seed"]),
                "--guidance-scale", str(c["cfg_value"]),
                "--num-inference-steps", str(c["inference_timesteps"]),
                "--max-tokens", str(c["max_tokens"]),
                "--text-chunk-size", str(MAX_TEXT_CHARS),
                "--text-chunk-mode", "tag_aware",
                "--request-option", "voxcpm2.chunk_strategy=continuation",
                "--request-option", "voxcpm2.min_tokens=2",
                "--request-option", "retry_badcase=false",
                "--text", _voxcpm_text(r), "--out", str(staged)]
        if r["mode"] == "clone":
            # The README's --voice-ref + --reference-text example is incomplete
            # for transcript conditioning: the encoder uses prompt_text only
            # when --audio populates request.audio_input. Supply both roles.
            argv += ["--audio", r["reference_audio"],
                     "--voice-ref", r["reference_audio"],
                     "--reference-text", r["reference_text"]]
        return argv, None
    script = folder / "script.txt"
    script.write_text(r["text"], encoding="utf-8")
    c = r["controls"]
    argv = [b["executable"], "-m", b["model"], "-mm", b["mmproj"],
            "-f", str(script), "--no-escape", "-o", str(staged),
            "--tts-speaker-file", r["reference_audio"], "--tts-lang", r["language"],
            "--seed", str(r["seed"]), "-t", str(c["threads"]),
            "-c", str(c["context_size"]), "-n", str(c["max_tokens"])]
    argv += ["-ngl", "99", "--mmproj-offload"] if b["device"] == "cuda" else ["-ngl", "0", "--no-mmproj-offload"]
    return argv, None


def _voxcpm_text(r):
    instruction = "; ".join(value for value in (r["description"], r["direction"]) if value)
    return (f"({instruction})" if instruction else "") + r["text"]


def _native_applied(r):
    """Record adapter-applied controls, not claimed model compliance or quality."""
    if r["backend"]["name"] != "voxcpm2-native":
        return None
    return {"task": "tts", "family": "voxcpm2", "mode": "offline",
            "text_input": _voxcpm_text(r), "min_tokens": 2,
            "text_chunk_size": MAX_TEXT_CHARS, "text_chunk_mode": "tag_aware",
            "chunk_strategy": "continuation", "retry_badcase": False,
            "reference_conditioning": "audio plus voice-ref plus reference-text" if r["mode"] == "clone" else "none",
            "output_encoding": "upstream PCM16 WAV; validated after generation"}


def _provider_observation(log_path):
    # A CUDA build/device listing alone is not proof of layer execution on CUDA.
    with log_path.open("rb") as stream:
        stream.seek(max(0, log_path.stat().st_size - 1024 * 1024))
        tail = stream.read().decode("utf-8", errors="replace")
    matches = re.findall(r"offloaded\s+(\d+)(?:/\d+)?\s+layers?\s+to\s+GPU", tail, re.I)
    if matches:
        return {"kind": "runtime-log", "gpu_layers_offloaded": max(map(int, matches)),
                "limitation": "Layer-offload report, not complete accelerator trace"}
    return {"kind": "unobserved"}


def render(request, output_path):
    r = _normalize(request)
    requested = Path(output_path)
    if requested.is_symlink():
        raise FileExistsError(f"Refusing a symlink output: {requested}")
    output = requested.resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite audio: {output}")
    if not output.parent.is_dir():
        raise ValueError("Create the take's output directory before rendering")
    log_path = output.with_suffix(output.suffix + ".engine.log")
    started = time.monotonic()
    # Exclusive local log: never replace another take's diagnostic evidence.
    with log_path.open("xb") as log_stream:
        try:
            with tempfile.TemporaryDirectory(prefix=".voice-engine-", dir=output.parent) as temporary:
                folder = Path(temporary)
                staged = folder / "generated.wav"
                argv, evidence_path = _build_command(r, folder, staged)
                _run_process(argv, log_stream, r["timeout_seconds"],
                             offline=r["backend"]["name"] in {"voxcpm2", "cosyvoice3"})
                log_stream.flush()
                if not staged.is_file():
                    raise RuntimeError("Engine returned success without a new WAV")
                check = audio_core.inspect_wav(staged)
                if check["silent"]:
                    raise RuntimeError("Engine produced an all-silent WAV")
                worker = None
                if evidence_path is not None:
                    if not evidence_path.is_file() or evidence_path.stat().st_size > 1024 * 1024:
                        raise RuntimeError("VoxCPM worker omitted valid bounded execution evidence")
                    worker = json.loads(evidence_path.read_text(encoding="utf-8"))
                    if not isinstance(worker, dict) or worker.get("format") != "voice-creation-worker/v1":
                        raise RuntimeError("VoxCPM worker evidence is incompatible")
                # Shared no-clobber publisher: atomic link when supported, otherwise
                # exclusive-create copy with cleanup of only its own partial output.
                audio_core._publish_new(staged, output)
                return {"backend": r["backend"]["name"], "mode": r["mode"],
                        "model_revision_declared": r["backend"]["model_revision"],
                        "backend_configuration": r["backend"], "text": r["text"],
                        "description": r["description"], "direction": r["direction"],
                        "reference_audio": r["reference_audio"], "reference_text": r["reference_text"],
                        "reference_text_applied": (r["backend"]["name"] in VOX_BACKENDS and r["mode"] == "clone") or (r["backend"]["name"] == "cosyvoice3" and not r["direction"].strip()),
                        "language": r["language"], "seed": r["seed"], "controls": r["controls"],
                        "device_requested": r["backend"]["device"],
                        "provider_observation": (worker.get("provider_observation") if worker else
                                                 {"kind": "unobserved"} if r["backend"]["name"] == "voxcpm2-native" else
                                                 _provider_observation(log_path)),
                        "native_applied": _native_applied(r),
                        "worker": worker, "elapsed_seconds": round(time.monotonic() - started, 3),
                        "log_path": str(log_path), "logs_private": True,
                        "checks": check, "listening": "unobserved"}
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"Engine exceeded {r['timeout_seconds']} seconds; owned process terminated. Private log: {log_path}") from exc
        except (ValueError, OSError, RuntimeError) as exc:
            raise RuntimeError(f"{exc}. Private log: {log_path}") from exc
