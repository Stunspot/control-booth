# Optional local setup and recovery

Voice Creation 0.3.1 separates the skill from the synthesis tool. Read [start here](start-here.md) first. This page is only for users who choose the packaged local adapters; cloud and existing-app users do not need these downloads. For directed reference speech, start with [CosyVoice3 setup](cosyvoice-setup.md). The older routes below remain useful for original design or reference-only production.

## Install the skill

Attach the product ZIP to your coding-agent workspace and say:

> Install this Augment. Keep any existing version recoverable, find the self-contained voice-creation folder, and use this host's supported skill-installation mechanism. Then confirm you can load Voice Creation and run its help command. Do not download model weights as part of this installation.

The agent should extract the archive into a normal local folder, locate the directory containing `SKILL.md`, and install that complete directory, including scripts, references and examples. It should use the current host's actual skill location rather than guess from a path in this guide. If the host requires a reload to discover newly installed skills, follow its current instructions.

Then ask:

> Use Voice Creation to plan an original fictional voice and show which local generation routes are configured.

Success at this stage means the host can find the skill and its helper starts with `python "<installed-skill>/scripts/voice.py" --help`. You can develop a voice brief without a model. Generating a WAV requires a configured synthesis route. A plain text chat without local file/process access cannot run these helpers.

## Choose a generation route

Use CosyVoice3 when you need supported direction on an authorized reference. If you need to originate a fictional reference from a description, native VoxCPM2 is an option; a generated reference can then condition CosyVoice3 or another compatible tool. Qwen3 Base remains useful when acting instructions are not required. The older native Vox-to-Qwen pairing has local execution evidence. Native Vox cloning hit a host-memory allocation assertion; the optional VoxCPM Python attempt crashed before generating audio. Both remain available only for separately qualified environments, not default continuation paths. See [backend controls](backends.md) before choosing a route.

Your agent should first inspect an existing installation and reuse it if it meets the interface. It needs the runtime paths, model snapshot identity and requested device. Job files contain local paths and settings, not API keys. Generation runs offline against configured files and does not install packages or download a missing model.

The orchestration helpers need Python 3.10 or newer and only its standard library. Keep the separate model environment outside the skill directory so reinstalling the skill does not disturb downloaded models. Keep scripts and audio in your own work folder.

## Native VoxCPM2 setup recipe

The design example targets audio.cpp v0.7.3, source commit `9c6a282337cc83f227cc10428867a478947706ad`, and the compatible audio-cpp VoxCPM2 Q8 model revision `77af7ee6a8223df27baa2a952aebe142a8a4a929`. On 2026-09-12 the Windows CPU portable build generated original speech through the packaged helper: a 2.4-second, 48 kHz mono PCM16 take in about 54 seconds end to end. A separate initial probe produced 3.84 seconds in 87 seconds. These are individual execution measurements, not a benchmark or listening verdict.

The selected take then conditioned actual new speech through native Qwen Base: 2.56 seconds of 24 kHz PCM16 audio in about 51 seconds including startup; the engine reported 1.98 seconds for synthesis stages. A subsequent three-passage production run took about 11 seconds with warm caches, reused unchanged takes, replaced only the changed middle, restored its original text, and assembled a complete ordered WAV while preserving earlier audio. Stale assembly was refused. These individual timings are not promised throughput. Do not quote synthesis-only speed as end-to-end latency. Listening, transcript fidelity and perceived voice continuity remain unobserved. This is local-host proof, not a fresh-machine installation guarantee.

On Windows, choose the [v0.7.3 CPU portable archive](https://github.com/0xShug0/audio.cpp/releases/download/v0.7.3/audio-v0.7.3-bin-windows-x64-cpu-portable.zip) and the [compatible VoxCPM2 Q8 GGUF](https://huggingface.co/audio-cpp/audio.cpp-gguf/resolve/77af7ee6a8223df27baa2a952aebe142a8a4a929/VoxCPM2-GGUF/voxcpm2-q8_0.gguf). Have the agent download them only after the local-setup choice, verify the expected digests, and extract the entire binary archive into a new runtime folder outside the skill. Preserve its companion libraries, model specifications and license files. Do not reuse a GGUF made for another runtime just because its filename contains VoxCPM2.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| CPU portable ZIP | 21,712,513 | `658c7f198b478adb570513c4ea30cfb3c1509b12ebd3acca4ac7fc544262912c` |
| VoxCPM2 Q8 GGUF | 2,955,000,480 | `c8e01ab4416011e12a28f24ede298a1aa5ce64b43f8e8aaad53b1e2fe7c96432` |

The combined download is about 2.98 GB decimal; extraction, temporary metadata and audio need additional space. This is disk size, not working-memory demand. The GGUF includes the compatible AudioVAE weights; this route does not need the original `.pth` or a Python model conversion. CPU is the only device exposed by this adapter. Other release builds exist, but GPU acceleration is not silently inferred or enabled.

Check available system memory and commit capacity before running it. The qualification host had 32 GB RAM and a 16 GB pagefile; a nearby Windows resource event attributed about 15.4 GB of committed memory to native Vox while the whole system approached its limit. The following clone attempt failed a native allocation assertion despite its short 2.4-second reference. Do not treat a 3 GB model download as a small-RAM promise, change the pagefile automatically, or kill unrelated applications. Keep useful design audio and use the explicit Qwen production route. The exact failed clone allocation was not isolated.

Ask the agent to locate the actual extracted `audiocpp_cli.exe` and run `--help`. Then copy the design example into your work folder and fill `backend.executable` with that path and `backend.model` with the GGUF path. Retain `name: voxcpm2-native`, the pinned revision and `device: cpu`. Forward slashes work in Windows JSON paths; backslashes must be doubled. Paths may contain spaces. Keep `settings.language` absent or empty and use only controls returned by `voice.py capabilities voxcpm2-native`.

Follow [make, keep and revise a voice](workflow.md) to plan, preflight and render. A launched executable or successful preflight does not prove model loading, spoken text or voice quality. Keep the first audition short and listen before committing a long script. Native packages on another operating system require a separately checked platform build; the Windows recipe is not Linux/macOS qualification evidence.

## Optional VoxCPM2 Python setup — not qualified on this Windows host

The initial pinned Windows NVIDIA attempt installed and imported successfully but crashed during model construction with a native `c10.dll` access violation, before audio existed. It is not a proven synthesis route on the release host. The native route above is the selected substitute. Retain this Python recipe only for an explicitly chosen, separately qualified environment; do not run it as the default installation path.

| Component | Pinned candidate |
|---|---|
| Environment | Python 3.12; qualification environment created with 3.12.2 |
| VoxCPM source | OpenBMB/VoxCPM commit `f772e498a45fbb5fb8e13fbf9b9c48be9fe33e69` |
| Model | openbmb/VoxCPM2 snapshot `32279effe8c19989596f05d353d1447f51d9e915` |
| PyTorch / torchaudio | 2.9.1, official CUDA 13.0 wheel route for the NVIDIA candidate |
| TorchCodec | 0.9.1 |
| Transformers | 4.57.1 |
| SoundFile | 0.13.1 |

The newer pinned Git source matters: do not replace it with the older PyPI `voxcpm==2.0.3` and assume the same design interface. Source: [pinned VoxCPM repository](https://github.com/OpenBMB/VoxCPM/tree/f772e498a45fbb5fb8e13fbf9b9c48be9fe33e69); model: [pinned VoxCPM2 snapshot](https://huggingface.co/openbmb/VoxCPM2/tree/32279effe8c19989596f05d353d1447f51d9e915).

Before downloading, your agent should check disk space, Python, Git and the intended PyTorch/device compatibility. Model weights are approximately 4.96 GB; the environment and download cache need additional space. Weight-file size is not a VRAM requirement. The NVIDIA qualification candidate uses an RTX 3090; it does not establish performance on other GPUs, CPU or macOS.

The following commands are for an explicitly chosen NVIDIA/CUDA setup. They download packages and the public model only when you or your agent run them. They do not upload your script or voice reference. If your driver/device needs a different PyTorch build, choose that build from the [official PyTorch installation guidance](https://pytorch.org/get-started/locally/) and qualify it separately; do not silently substitute CPU after a CUDA failure.

### Windows PowerShell

Python 3.12 and Git must already be available. Choose a user-writable runtime directory; this example uses your application-data folder. No administrator shell is required merely to use that directory.

```powershell
$VoiceRuntime = Join-Path $env:LOCALAPPDATA "VoiceCreation/voxcpm2"
py -3.12 -m venv "$VoiceRuntime/.venv"
$VoicePython = "$VoiceRuntime/.venv/Scripts/python.exe"
& $VoicePython -m pip install "torch==2.9.1" "torchaudio==2.9.1" --index-url "https://download.pytorch.org/whl/cu130"
& $VoicePython -m pip install "voxcpm @ git+https://github.com/OpenBMB/VoxCPM.git@f772e498a45fbb5fb8e13fbf9b9c48be9fe33e69" "torchcodec==0.9.1" "transformers==4.57.1" "soundfile==0.13.1"
& "$VoiceRuntime/.venv/Scripts/hf.exe" download openbmb/VoxCPM2 --revision 32279effe8c19989596f05d353d1447f51d9e915 --local-dir "$VoiceRuntime/model"
& $VoicePython -c "import torch, voxcpm; print(torch.__version__); print(torch.version.cuda); print(torch.cuda.is_available())"
```

Run one line at a time and stop at the first failed command. A successful final import and `True` for CUDA availability establish dependency import and device availability, not successful synthesis.

### Linux shell

Python 3.12, its venv support and Git must already be available. This is the equivalent path layout, not separately established Linux execution evidence.

```bash
VoiceRuntime="$HOME/.local/share/voice-creation/voxcpm2"
python3.12 -m venv "$VoiceRuntime/.venv"
VoicePython="$VoiceRuntime/.venv/bin/python"
"$VoicePython" -m pip install "torch==2.9.1" "torchaudio==2.9.1" --index-url "https://download.pytorch.org/whl/cu130"
"$VoicePython" -m pip install "voxcpm @ git+https://github.com/OpenBMB/VoxCPM.git@f772e498a45fbb5fb8e13fbf9b9c48be9fe33e69" "torchcodec==0.9.1" "transformers==4.57.1" "soundfile==0.13.1"
"$VoiceRuntime/.venv/bin/hf" download openbmb/VoxCPM2 --revision 32279effe8c19989596f05d353d1447f51d9e915 --local-dir "$VoiceRuntime/model"
"$VoicePython" -c 'import torch, voxcpm; print(torch.__version__); print(torch.version.cuda); print(torch.cuda.is_available())'
```

Stop at the first failure. Do not run the CUDA recipe on macOS; this adapter exposes `cpu` and `cuda`, not an Apple-specific acceleration route. CPU execution needs a deliberately selected compatible environment and a separate generation test.

### Connect the environment to a job

Ask your agent to make a working copy of [design-job.json](../examples/design-job.json) and explicitly change its backend to `name: voxcpm2`. Remove native `executable` and `model`; set `backend.python` to the venv's Python executable, `backend.model_dir` to the downloaded `model` directory, `backend.model_revision` to `32279effe8c19989596f05d353d1447f51d9e915`, and `backend.device` to the chosen `cuda` or `cpu` route. Forward slashes work in Windows JSON paths; backslashes must be doubled. Linux paths are case-sensitive. Quoted paths may contain spaces.

For VoxCPM2, leave `settings.language` absent or empty; write the script in its intended language. Default controls are `cfg_value: 2.0` and `inference_timesteps: 10`; an empty `controls` object uses them. Do not add arbitrary model options to the job. The worker deliberately disables automatic text normalization, denoising and bad-case retries, uses eager inference, and relies on local model files. Your agent owns any intentional revision or new attempt.

Follow [make, keep and revise a voice](workflow.md) to plan, preflight and generate the first audition. A newly generated valid WAV is the first execution proof. Listening to it is a separate check.

## Qwen3 Base native continuation setup

This reference-only option needs a matching `llama-tts` executable, its companion runtime libraries, a Qwen3-TTS Base GGUF and the matching `mmproj` GGUF. Keep executable and DLL/shared-library companions together. Do not point this adapter at Qwen's separate VoiceDesign model. It cannot accept acting instructions.

The recorded native candidate is [llama.cpp b10859](https://github.com/ggml-org/llama.cpp/releases/tag/b10859), commit `ca86fb222e0080d4d102f4390d5c7279dffb3277`. Its model snapshot is [ggml-org/Qwen3-TTS-12Hz-1.7B-Base-GGUF](https://huggingface.co/ggml-org/Qwen3-TTS-12Hz-1.7B-Base-GGUF/tree/ca27d74bc954b73dadab5b71ca265d87fc861a7c), revision `ca27d74bc954b73dadab5b71ca265d87fc861a7c`.

Use `Qwen3-TTS-12Hz-1.7B-Base-Q4_K_M.gguf` with `mmproj-Qwen3-TTS-12Hz-1.7B-Base-Q8_0.gguf`. Together they are about 1.48 GB before executable libraries and runtime memory. Discover an existing install first; otherwise acquire the deliberately chosen official platform archive and these exact snapshot files as a separate setup action. This guide does not claim the historical candidate is the latest release or that every build accepts the same flags.

The reference template already uses `name: qwen3-llama`. Fill its three paths: absolute `executable`, `model` and `mmproj`. Keep the correct `model_revision` and deliberately choose `device: cpu` or `cuda` to match the acquired build and available hardware. The example defaults to CPU; the current-host generation used the CUDA build and explicit offload request, without an independent accelerator trace. Use clone mode and clear all description/direction fields. The reference transcript remains provenance but is not passed to this native CLI.

Qwen defaults to `language: en`, `threads: 4`, `max_tokens: 2048` and `context_size: 4096`. Token capacity does not prove a sentence finished: audition the ending. Current limits and supported ISO language codes are available through `voice.py capabilities qwen3-llama`.

## Optional FFmpeg preparation

Basic PCM inspection and assembly do not require FFmpeg. Converting MP3/other media, cropping a reference or changing sample rate/channels requires a separately installed trusted FFmpeg executable. If it is on PATH, the helper finds it; otherwise supply its path with `--ffmpeg`.

Example from your work folder, with `VoiceScript` set as in [workflow](workflow.md):

```text
python "$VoiceScript" prepare "recording.mp3" "reference-prepared.wav" --start 2.5 --end 12.5 --sample-rate 24000 --channels 1
python "$VoiceScript" inspect "reference-prepared.wav"
```

The original is preserved. The output is PCM16 with the requested interval and format, without hidden denoising or loudness normalization. An existing output is refused. Listen to the excerpt and supply its actual transcript before cloning.

## Setup recovery

**Model download returns HTTP 416 through Xet.** Preserve the error, then retry the same pinned download using the standard HTTP route by setting `HF_HUB_DISABLE_XET=1` in that terminal session. In PowerShell use `$env:HF_HUB_DISABLE_XET = "1"`; in a shell use `export HF_HUB_DISABLE_XET=1`. This was a successful download-route recovery during qualification, not a reason to change the model revision.

**Import fails or a codec/library is missing.** Confirm the failing command used the external venv's Python, read the exact missing module/library and reconcile it against the pinned recipe. A successful pip exit is not an import test. Avoid installing arbitrary newer packages into a partly working environment; save the error and use a separate environment for a deliberate alternative.

**CUDA is unavailable or inference runs out of memory.** Confirm the chosen driver/PyTorch/device combination and what other GPU work you own is running. Do not kill unrelated tasks. Shorten the audition or reduce concurrent owned work; change to CPU only as an explicit, separately tested route choice. Do not turn GPU visibility into a claim that inference used it.

**A complete model still cannot be loaded offline.** Check that `model_dir` points to the full downloaded snapshot rather than one weight file or a cache parent. Runtime generation intentionally does not fetch missing pieces. Repair that snapshot in the explicit setup step, then try the audition again.

Support or diagnosis needs the package version, operating system, configured route/model revision, failed command, concise error and relevant local log. Remove private script/reference content before sharing a log. Keep the rest of your work; setup failure does not require deleting jobs or recordings.
