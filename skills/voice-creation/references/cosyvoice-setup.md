# Optional CosyVoice3: direct an authorized reference

Choose this route when you want local speech with a reference voice and supported
acting instructions. It is one option, not a prerequisite for Voice Creation.
If you already have a suitable voice app or cloud tool, use [start here](start-here.md)
and skip these downloads. This adapter does not invent a voice from description
alone; supply a permitted recording or an original synthetic reference.

**Observed on 2026-09-12:** this adapter generated two real, non-silent 24 kHz
mono PCM16 takes on Windows with Python 3.10.11, PyTorch 2.3.1+cu121 and an
RTX 3090. The same fictional synthetic reference and script were used with
happy/faster versus sad/slower instructions. The files lasted 3.24 and 3.44
seconds; the two-take run took about 176 seconds including loading and file
work. These are individual observations, not a speed benchmark. The speech
model ran on CUDA; the Windows ONNX speech tokenizer ran on CPU. That mixed
local execution is expected here, not a cloud fallback. Listening, exact words,
identity continuity and successful acting remain unobserved; audition your own
short passage. A fresh-machine install and other devices were not qualified.

## Before downloading

Ask your agent:

> Set up the optional CosyVoice3 route for Voice Creation. First check whether I
> already have a compatible installation. Keep synthesis local and avoid service
> charges. Explain the download, disk and device requirements before installing.
> Keep its environment and weights outside the skill. Test one short authorized
> reference before a long job; do not silently switch to cloud if setup fails.

The tested route below targets Windows, Python 3.10 and NVIDIA CUDA. You need Git,
Python 3.10, the `uv` package tool, network access for setup and a writable runtime
folder. Use existing installations where possible; do not assume administrator
access is required. The [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/)
and [Python downloads](https://www.python.org/downloads/) cover missing prerequisites.
`py -3.10 --version`, `git --version` and `uv --version` should succeed first.

The full pinned model snapshot is about **9.75 GB decimal**, plus source,
environment, download cache, temporary files and generated audio. It contains
optional artifacts not used by this adapter. Weight size is not a VRAM/RAM
requirement. Allow ample additional disk space and check available system memory
and GPU memory. The qualification machine has an RTX 3090 with 24 GB VRAM; that
does not establish a minimum supported GPU. Slow disks can make environment
installation and cold imports take minutes after downloads finish.

This setup downloads code and weights, not your voice reference or script.
Generation uses the configured local files with Hugging Face/Transformers offline
flags. That is not a firewall audit of every upstream dependency. A cloud-hosted
directing agent may still receive your chat inputs; local synthesis alone does
not make the whole workflow local.

Use trusted pinned sources. CosyVoice's model configuration is executable Python
configuration, not inert user data. Do not point `model_dir` at an unknown
uploaded folder. Check [source and rights notes](provenance.md) before use.

## Install one isolated runtime

Run these commands **one at a time** in PowerShell and stop at the first failure.
Replace `C:/path/to/installed/voice-creation` with the actual installed skill
directory. Choose a new runtime directory; do not reuse an unrelated environment.
Keep the source repository's submodules and license files intact.

```powershell
$VoiceSkill = "C:/path/to/installed/voice-creation"
$VoiceRuntime = Join-Path $env:LOCALAPPDATA "VoiceCreation/cosyvoice3"
py -3.10 -m venv "$VoiceRuntime/.venv"
$VoicePython = "$VoiceRuntime/.venv/Scripts/python.exe"
git clone --recursive https://github.com/QwenAudio/CosyVoice.git "$VoiceRuntime/CosyVoice"
git -C "$VoiceRuntime/CosyVoice" checkout 074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc
git -C "$VoiceRuntime/CosyVoice" submodule update --init --recursive
uv pip install --python "$VoicePython" "torch==2.3.1" "torchaudio==2.3.1" --index-url https://download.pytorch.org/whl/cu121
uv pip install --python "$VoicePython" --build-constraints "$VoiceSkill/references/cosyvoice-build-constraints.txt" -r "$VoiceSkill/references/cosyvoice-requirements.txt"
& "$VoiceRuntime/.venv/Scripts/hf.exe" download FunAudioLLM/Fun-CosyVoice3-0.5B-2512 --revision 29e01c4e8d000f4bcd70751be16fa94bf3d85a18 --local-dir "$VoiceRuntime/model"
& $VoicePython -c "import numpy, torch, torchaudio; print(numpy.__version__); print(torch.__version__); print(torch.cuda.is_available())"
```

Expected final result: successful imports and `True` for CUDA availability on this
NVIDIA route. This proves imports/device availability, not speech generation.
Wait for each installation to finish before importing or starting another install
in the same environment. The packaged requirements select the upstream inference
dependencies; they do not install training, a web server, TensorRT or vLLM.
The build constraint and runtime requirement keep a `pkg_resources`-compatible
setuptools for the pinned Whisper build and inference imports. Do not drop those
pins to chase a packaging error.

Source commit: `074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc`.
Matcha-TTS submodule: `dd9105b34bf2be2230f4aa1e4769fb586a3c824e`.
Model revision: `29e01c4e8d000f4bcd70751be16fa94bf3d85a18`.
The recipe pins direct dependencies; transitive package versions can change.
Requalify after changing a runtime, dependency or model revision.

For Linux or a different device, use the equivalent platform paths and compatible
official [PyTorch build](https://pytorch.org/get-started/previous-versions/), then
test that environment separately. The adapter exposes `cpu` and `cuda`, not Apple
acceleration. This Windows recipe is not proof of Linux, CPU or macOS operation.
CUDA requested but unavailable is an error, not permission to switch devices.

## Connect an authorized reference and generate

Create a work folder outside the skill and copy [cosyvoice-job.json](../examples/cosyvoice-job.json)
there as `my-job.json`. Fill `backend.python`, `backend.source_dir` and
`backend.model_dir` with the actual paths above; retain the pinned revision.
Use forward slashes in Windows JSON paths, or double each backslash.

Put a clean reference WAV in that folder. It must be at least 16 kHz, no more
than 30 seconds, non-silent and in a supported PCM format. Use
`voice.py prepare` from [workflow](workflow.md) if conversion is needed; preserve
the original. Set `reference_audio` to that file, `reference_text` to its exact
spoken words and `reference_sha256` to the hash from `voice.py inspect`.
Set `authorization_basis` to `own_voice`, `permission`, `licensed` or
`original_synthetic`, and record the actual basis in `authorization_note`.
Do not leave the example's authorization placeholders blank.

Keep identity in the reference and delivery in `segments[].direction`. Start
with a supported, simple instruction such as “Speak slowly and happily.”
The worker supplies CosyVoice's prompt delimiters; do not put model control tokens
in the direction. A nonempty direction uses `inference_instruct2`: the reference
audio conditions identity, but its transcript is not applied by that method.
With empty direction, `inference_zero_shot` uses both reference audio and transcript.
Keep a truthful transcript for that switch; never substitute the new script.

Set `$VoiceScript` to the installed `scripts/voice.py`, then run from your work folder:

```powershell
$VoiceScript = "$VoiceSkill/scripts/voice.py"
python "$VoiceScript" preflight "my-job.json"
python "$VoiceScript" render "my-job.json"
```

Preflight checks paths, supported fields and reference format. A successful
render returns the new take's path and retains a manifest. The adapter writes
PCM16 WAV at the model's output rate, with text normalization disabled to retain
the authored script. Listen to the entire short take and compare it with your
intent before continuing. Non-silent audio and a submitted instruction do not
prove transcript fidelity, identity continuity or convincing acting.

Only `speed` (0.5–2.0) and `threads` (1–64) are exposed numeric controls; the
example uses speed 1.0 and four threads. A speed value is not an emotion knob.
No separate `settings.language` selector is mapped; author the intended language
and verify this route can perform it. Seeds aid traceability, not guaranteed
bit-identical sound across environments. For continuation, selective repair and
assembly, follow [the local workflow](workflow.md).

## Recover without changing the user's boundary

If an import fails, first ensure installation has actually finished and use the
configured environment's Python, not the host's unrelated Python. For a
`pkg_resources` build failure, use the packaged build constraint above. If the
runtime still fails, retain the exact redacted error and stop that route; don't
reinstall random versions into the user's main environment.

If a model file is missing, resume the same pinned download during an authorized
setup action. Generation does not download missing files. A CUDA failure calls
for checking the selected device/driver and memory, not an automatic paid cloud
fallback, pagefile change or termination of other applications.

For a timeout, retain the failed-attempt record. Check whether cold loading was
still progressing; agree a larger `timeout_seconds` only when justified. Shorten
the audition before trying a long script. For a malformed/silent take or poor
acting, keep the evidence and use [quality checks](QC.md); a single real runtime
failure can justify another allowed tool instead of endless setup surgery.

Maintainer: Collaborative Dynamics, Voice Creation 0.3.1. The dated local
generation observations above are this release's qualification boundary, not a guarantee
of fresh-host installation or universal acting quality. Report the failed step,
OS, device, pinned revisions and redacted error through the distribution support
channel, without private recordings or credentials.
