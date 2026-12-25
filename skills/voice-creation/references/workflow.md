# Make, keep and revise a voice

Voice Creation 0.3.1. This guide follows the packaged local command interface. Start with [location and cost choices](start-here.md). For your own app or cloud provider use [external tools](external-tools.md); those users do not need this native-engine tutorial. Runtime qualification is recorded in [setup](setup.md); configuration checks are not inference or listening tests.

## Ask for the outcome

You can start with ordinary language:

> Use Voice Creation to invent a fictional station narrator: low-mid register, lightly textured, attentive rather than grand. Make a short audition from my script, help me compare the takes, and keep the chosen voice for another passage. Use local inference. Check the existing runtime before proposing setup, and keep my source files.

Your coding agent should locate the installed skill, inspect the configured route, create the small job file, execute supported controls and present playable results. You do not need to fill out a large JSON form. Provide the brief, script and any reference-use permission; the agent handles paths and hashes. If local generation is not ready, it should tell you the specific setup requirement and retain your brief.

The remainder is the exact command path for that agent or for you if you prefer a terminal.

## Prepare a working folder

Keep job files, scripts and audio in your project folder, outside the installed skill. Ask the agent to make a configured copy of [design-job.json](../examples/design-job.json) named `design-template.json` in that folder and copy [audition.txt](../examples/audition.txt) beside it. The two uppercase path placeholders must be replaced with the native audio.cpp executable and its compatible pinned VoxCPM2 GGUF from [setup](setup.md). Keep the executable with its companion libraries. The template already carries the model revision; update it only when intentionally choosing a different verified snapshot.

Run the following commands from that working folder. Set `VoiceScript` to the actual installed script. These are path examples, not a requirement to move files.

PowerShell:

```powershell
$VoiceScript = "C:/path/to/voice-creation/scripts/voice.py"
python "$VoiceScript" --help
```

Linux/macOS shell:

```bash
VoiceScript="/path/to/voice-creation/scripts/voice.py"
python3 "$VoiceScript" --help
```

The remaining commands use `python`. On a host whose command is `python3`, use that name. This Python runs lightweight orchestration; a native model runs through `backend.executable`. CosyVoice3 and the optional Vox PyTorch route use a separate `backend.python`. A help listing confirms the script can start, not that the model is ready. Local jobs may include `policy: {"location": "local", "billing": "no-charge"}`; this is also the default for older local jobs.

## 1. Turn the audition text into a plan

```text
python "$VoiceScript" plan --template "design-template.json" --text-file "audition.txt" --out "audition-job.json"
```

Expected result: a JSON response names the new job and segment count. The default segment ceiling is 350 characters; `--max-chars 250` changes it. Planning does not synthesize audio or call a provider. It refuses to replace an existing job file.

Ask the agent to review the planned text and boundaries, preserve the words, and add concise per-line `direction` where useful. The planner intentionally starts every direction empty. It retains the original text in `canonical_text`; pronunciation substitutions are applied later to the spoken view. See [preparation](preparation.md) before changing terminology or references.

Do not place round parentheses or line breaks in VoxCPM2's description/direction fields: the adapter uses parentheses as its instruction syntax. Normal prose belongs in `segments[].text`; important literal parenthetical script should be tested for the engine's interpretation.

## 2. Check configuration, then generate

```text
python "$VoiceScript" preflight "audition-job.json"
python "$VoiceScript" render "audition-job.json"
```

Preflight should return `configured_inputs_exist: true` and `inference_executed: false` for each segment. It checks paths, formats and supported controls. It does not import the model or verify GPU readiness.

Render prints a `generated` record with each actual WAV path and ends with the manifest path. This example uses `audition-job-audio` beside its job file. Its `takes` folder holds immutable WAVs and private engine logs; `manifest.json` records exact inputs and checks. A missing dependency or timeout is an explicit failure, not a cloud fallback.

Ask to hear the returned WAVs. A mechanically valid file is not proof of a pleasant voice or complete pronunciation. Read along, especially at sentence endings. An agent without audio access should say it has not heard the take and give you a playable file. See [quality checks](QC.md).

For purposeful alternatives, create a separate audition job with a changed description, direction or seed. Rendering an unchanged job deliberately reuses its verified take; it is not a fresh random audition.

## 3. Keep a useful take as a voice card

After auditioning, choose the segment to serve as a reference:

```text
python "$VoiceScript" select "audition-job.json" line-0001 --out "chosen-voice.json" --note "Provisional station narrator; test continuity on a new passage"
```

Expected result: `chosen-voice.json` points to that generated WAV and binds its hash, exact spoken text, backend and settings. Keep the referenced WAV in place; the card does not contain a copy of the audio.

The helper always labels selection `agent-provisional`, with `owner_approved: false` and listening unobserved. Record your actual approval separately if you provide it. Creating a card does not prove that a voice met your brief or that a subsequent clone will sound identical.

## 4. Continue the identity on new text

Ask the agent to create `narration.txt` from your next passage. Then:

Choose a continuation route inside your location/cost boundary. For acting instructions, create `reference-template.json` from [cosyvoice-job.json](../examples/cosyvoice-job.json) and configure its separate environment, source and model using [CosyVoice3 setup](cosyvoice-setup.md). If no direction is needed, [reference-job.json](../examples/reference-job.json) instead supplies the older native Qwen Base route; configure its executable, main GGUF, matching mmproj, revision and device. Qwen cannot apply emotional directions. The design card records its source engine; `--use-template-backend` deliberately takes the new template's backend/settings with the card's hash-bound reference. Explain that handoff rather than silently switching engines.

```text
python "$VoiceScript" plan --template "reference-template.json" --voice-card "chosen-voice.json" --use-template-backend --text-file "narration.txt" --out "narration-job.json"
python "$VoiceScript" preflight "narration-job.json"
python "$VoiceScript" render "narration-job.json"
```

The voice card supplies clone mode and the bound reference; the template supplies the explicitly chosen route, and new text supplies fresh ordered segments. The output directory becomes `narration-job-audio`. The planner starts direction empty: add desired instructions before preflight/render when using CosyVoice3. Keep Qwen direction empty; it rejects unsupported cues. Listen to the new text to judge useful identity continuity, especially across engines; do not infer it from a hash or repeated seed. To continue on the card's own engine, omit `--use-template-backend`; backend and settings then come from the card. The destination template's location/cost policy always wins (legacy templates without one default to local/no-charge); an incompatible saved route is refused before publishing the new job. Native Vox cloning was not qualified on this release host and is not a default continuation path.

For a real-person reference instead of a generated card, start from the chosen reference template. Give the agent the exact clip transcript and your genuine use basis: `own_voice`, `permission`, `licensed`, or `original_synthetic`. The template leaves the hash and authorization fields empty on purpose. The agent inspects/prepares the reference, inserts the resulting SHA256 and records your basis. An uploaded clip or a speaker label is not proof of permission. CosyVoice3 uses the transcript only without direction; instruct2 uses direction instead. It requires non-silent PCM at least 16kHz and at most 30 seconds. Qwen retains the transcript as provenance and permits references up to 60 seconds. Vox Python permits 60 seconds; optional native Vox imposes a stricter 14.88-second implementation bound. Both Vox routes require an exact reference transcript. Use an appropriate short excerpt, not the longest permitted one.

## 5. Repair only the affected passage

Tell the agent what sounded wrong and identify the segment. It can change that segment's text or pronunciation, or direction on a route that supports it, in `narration-job.json`, then run, for example:

```text
python "$VoiceScript" render "narration-job.json" --segment line-0002
```

Use an ID actually present in your plan. A changed input produces a new take, preserving the earlier WAV. If text, controls and files are unchanged, the command reports `reused`. For a different attempt at the same text, intentionally change seed or another supported setting.

A plain `render narration-job.json` checks the whole job, reuses matching valid takes and regenerates missing, damaged or stale ones. If you changed a global voice/reference/backend/setting, rerun the whole job: every affected segment needs the new identity, not just the selected line.

## 6. Assemble the current complete sequence

```text
python "$VoiceScript" assemble "narration-job.json" "narration-v1.wav" --gap-ms 150
python "$VoiceScript" inspect "narration-v1.wav"
```

Assembly follows the job's segment order, inserts the requested gap and refuses missing, stale, corrupt or mismatched-format inputs. It does not silently drop a failed sentence or change sample rates. Use a new output name after another revision; existing final files are never overwritten.

Expected result: a final WAV plus its hash and assembly record in the manifest. Inspect reports sample rate, channels, sample width, frame count, duration, sample peak/RMS, rail-valued sample count and SHA256. These are file/signal checks, not LUFS, a speaker-similarity score or publisher approval.

Hear the assembled joins and confirm the text. Deliver the final WAV and any useful voice card/manifest, not automatically all private references and logs. Keep the dry takes for later repairs.

## Recover without discarding work

**A placeholder or missing path fails preflight.** Ask the agent to verify the actual runtime executable, pinned local model file or directory, and reference paths. Relative paths in a job resolve beside that job, not beside the skill. Output paths passed directly to `assemble`, `prepare` or `select --out` resolve from the current terminal folder.

**The model fails after preflight.** Read the named local engine log and the failed segment's manifest record. For native execution, check matching model format and companion libraries; a GGUF for another engine is not interchangeable. For PyTorch, confirm the configured Python contains the pinned environment; do not install dependencies into the unrelated orchestration Python. Preserve the exact error. Fix the named cause, then rerun the same job to reuse completed segments.

**A job is locked.** Read `OUTPUT_DIR/.render.lock` and check whether its recorded PID is still the active job. If active, let it finish or stop that job deliberately. Only after confirming it is no longer active may the agent remove that exact stale lock. Do not delete the output directory or kill unrelated GPU work.

**The reference hash changed.** Review the new audio and its use basis. A checksum update is not a substitute for source review. Either restore the intended original or prepare a new card/job with the appropriate new binding.

**Assembly says a segment is stale or missing.** Render that segment or the full job, then assemble under a new filename. Removing it from the plan would remove intended speech, not repair it.

For control limits and route differences, see [backends](backends.md). For source and model rights boundaries, see [provenance](provenance.md).

## Optional VoiceStudio connection

If VoiceStudio is already running with CosyVoice3, read [the connected local workflow](voicestudio.md) to check profiles, generate a directed line and import its WAV. This route is optional; existing native and manual workflows remain usable.
