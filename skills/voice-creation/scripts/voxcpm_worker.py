"""External-runtime VoxCPM2 worker. Invoke through engines.py, not a model installer."""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
from pathlib import Path


def run(request_path, output_path, evidence_path):
    # This worker also validates callers; validation imports only the stdlib core.
    from engines import _normalize
    request_path, output_path, evidence_path = map(Path, (request_path, output_path, evidence_path))
    if request_path.stat().st_size > 1024 * 1024:
        raise ValueError("Worker request exceeds 1 MiB")
    r = _normalize(json.loads(request_path.read_text(encoding="utf-8")))
    if r["backend"]["name"] != "voxcpm2":
        raise ValueError("This worker supports only voxcpm2")
    if output_path.exists() or evidence_path.exists():
        raise FileExistsError("Worker refuses existing output/evidence")
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_DATASETS_OFFLINE="1")
    import torch
    import soundfile as sf
    from voxcpm import VoxCPM

    b = r["backend"]
    device = "cuda:0" if b["device"] == "cuda" else "cpu"
    if device == "cuda:0" and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but unavailable in configured runtime; no CPU fallback was attempted")
    model = VoxCPM.from_pretrained(b["model_dir"], load_denoiser=False,
                                  local_files_only=True, optimize=False, device=device)
    prefix = "; ".join(x.strip() for x in (r["description"], r["direction"]) if x.strip())
    engine_text = f"({prefix}){r['text']}" if prefix else r["text"]
    applied = {"text": engine_text, "cfg_value": r["controls"]["cfg_value"],
               "inference_timesteps": r["controls"]["inference_timesteps"],
               "seed": r["seed"], "normalize": False, "denoise": False,
               "retry_badcase": False, "min_len": 2, "max_len": 4096}
    if r["mode"] == "clone":
        applied.update(reference_wav_path=r["reference_audio"],
                       prompt_wav_path=r["reference_audio"], prompt_text=r["reference_text"])
    wav = model.generate(**applied)
    sf.write(str(output_path), wav, model.tts_model.sample_rate, subtype="PCM_16")
    try:
        observed = str(next(model.tts_model.parameters()).device)
    except (AttributeError, StopIteration):
        observed = None
    evidence = {"format": "voice-creation-worker/v1", "package": "voxcpm",
                "package_version": importlib.metadata.version("voxcpm"),
                "torch_version": torch.__version__, "applied": applied,
                "load_options": {"local_files_only": True, "load_denoiser": False,
                                 "optimize": False, "device": device},
                "sample_rate": model.tts_model.sample_rate,
                "provider_observation": {"kind": "model-parameter-device" if observed else "unobserved",
                                         "device": observed},
                "seed_limit": "Seed applied; cross-runtime waveform identity is not guaranteed."}
    with evidence_path.open("x", encoding="utf-8") as stream:
        json.dump(evidence, stream, ensure_ascii=False, allow_nan=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--evidence", required=True)
    args = parser.parse_args()
    run(args.request, args.output, args.evidence)
