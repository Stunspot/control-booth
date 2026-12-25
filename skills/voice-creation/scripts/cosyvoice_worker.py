"""Run a separately installed CosyVoice3 snapshot; never download during inference."""
import argparse
import json
import os
from pathlib import Path
import random
import sys


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--request", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--evidence", required=True)
    args = p.parse_args()
    r = json.loads(Path(args.request).read_text(encoding="utf-8"))
    b = r["backend"]
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_DATASETS_OFFLINE="1")
    if b["device"] == "cpu":
        os.environ["CUDA_VISIBLE_DEVICES"] = ""
    # Repository code and HyperPyYAML are executable dependencies. Use only a
    # trusted, explicitly installed source/snapshot, not an arbitrary upload.
    source = Path(b["source_dir"]).resolve()
    sys.path[:0] = [str(source), str(source / "third_party/Matcha-TTS")]
    import numpy as np
    import soundfile as sf
    import torch
    from cosyvoice.cli.cosyvoice import CosyVoice3

    if b["device"] == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but unavailable; choose CPU explicitly or repair this environment")
    torch.set_num_threads(r["controls"]["threads"])
    model = CosyVoice3(model_dir=b["model_dir"], load_trt=False, load_vllm=False, fp16=False)
    # The model YAML seeds initialization; reseed after construction for the take.
    random.seed(r["seed"]); np.random.seed(r["seed"]); torch.manual_seed(r["seed"])
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(r["seed"])
    direction = r["direction"].strip()
    common = dict(stream=False, speed=r["controls"]["speed"], text_frontend=False)
    if direction:
        instruction = "You are a helpful assistant. " + direction + "<|endofprompt|>"
        chunks = model.inference_instruct2(r["text"], instruction, r["reference_audio"], **common)
        method = "inference_instruct2"
    else:
        instruction = None
        prompt = "You are a helpful assistant.<|endofprompt|>" + r["reference_text"]
        chunks = model.inference_zero_shot(r["text"], prompt, r["reference_audio"], **common)
        method = "inference_zero_shot"
    audio = [chunk["tts_speech"].detach().cpu() for chunk in chunks]
    if not audio:
        raise RuntimeError("CosyVoice3 returned no audio chunks")
    signal = torch.cat(audio, dim=1).squeeze(0).numpy()
    if not np.isfinite(signal).all():
        raise RuntimeError("CosyVoice3 produced non-finite audio")
    sf.write(args.output, signal, model.sample_rate, subtype="PCM_16", format="WAV")
    evidence = {"format": "voice-creation-worker/v1", "method": method,
                "instruction": instruction, "reference_text_applied": not bool(direction),
                "text_frontend": False, "speed": r["controls"]["speed"],
                "source_dir": str(source), "torch": torch.__version__,
                "provider_observation": {"kind": "model-device", "device": str(model.model.device),
                    "tokenizer_providers": model.frontend.speech_tokenizer_session.get_providers()},
                "listening": "unobserved"}
    Path(args.evidence).write_text(json.dumps(evidence, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
