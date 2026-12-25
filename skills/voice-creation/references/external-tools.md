# Use your own voice tool and keep revisable takes

Voice Creation 0.3.1 can direct an available local app or cloud tool without
installing any named model. If the agent can operate that tool, use its actual
interface. If not, it can prepare the script and direction for you to paste into
the tool. This manual workflow prepares handoffs. The optional [VoiceStudio connection](voicestudio.md) performs local CosyVoice3 HTTP generation and take import directly.

The optional helpers below export requests and import audio into the same
segment-repair and assembly workflow as native adapters. They require Python
3.10+ and file/process access, but no local inference model. A user working
entirely in a provider interface can skip them and retain equivalent records
there. Your provider account, access, quota and terms are separate prerequisites.

## Choose a template and make its policy true

Create a work folder outside the installed skill. Ask the agent to copy the
[Hume template](../examples/hume-job.json), [ElevenLabs template](../examples/elevenlabs-job.json)
or [generic tool template](../examples/external-job.json) to `my-job.json` there.
Set `VoiceScript` to the actual installed `scripts/voice.py`, as in [local workflow](workflow.md).

Replace the voice ID and tool/model labels with real values. Set
`voice.authorization_note` to your basis for using that selected voice. A named
provider TTS scaffold uses an existing voice ID; it does not upload a recording
to create a clone. Complete provider voice creation separately only if authorized.

Set `policy.location` to `local`, `cloud` or `either`. Set `policy.billing` to
`no-charge` or `paid-ok` according to your decision. These are constraints, not
descriptions of what the tool happens to do. `backend.location` and
`backend.billing` describe the selected route. Named cloud templates intentionally
start with billing `unknown`, so they fail preflight until you resolve it.

For genuinely free/included cloud usage, confirm the current remaining allowance
covers this work and that overage cannot charge you. Set backend billing to
`no-charge`, add `allowance_note` describing that checked scope, and set
`overage_disabled` to `true` only when verified. Recheck before each external
call; these declarations do not query an account or enforce its billing settings.
For metered use, agree a task budget and attempt limit, then set backend billing
to `metered` and policy billing to `paid-ok`. That flag alone is not authority
for unlimited spending. A pre-paid account does not automatically imply a free API.

The generic template also supports a licensed local app: declare any additional
charge accurately. Use `direction_support` of `prose`, `tags` or `none` according
to the real tool, not what you wish it supported. Named Hume and ElevenLabs
scaffolds check their known mode/control restrictions. Other tools need the
agent's explicit contract mapping; there is no universal voice API payload.

## Prepare one take without sending it

From the work folder:

```text
python "$VoiceScript" preflight "my-job.json"
python "$VoiceScript" handoff "my-job.json" line-0001 --out "line-0001-handoff.json"
```

Expected result: a handoff file and `network_executed: false`. No API key is read,
no account is accessed, and no audio is uploaded. A policy conflict or unsupported
direction stops before the handoff. The file retains a request fingerprint:
a digest that connects the later audio receipt to this exact job input.

The Hume scaffold pins Octave 1 and puts acting into the selected voice's
utterance `description`. Its HTTP payload requests WAV. For original Hume design,
change the voice mode to `design`, supply an identity description and leave
segment direction empty; save/select the resulting provider voice before asking
for separate acting. Selecting an imported design as a reusable card requires
that additional provider voice step; a generated file alone is not a voice ID.

The ElevenLabs scaffold puts explicit tags before the spoken text and uses
`eleven_v3`. Translate prose into suitable supported tags first and retain the
creative intent in job `notes`. It requests ordinary MP3 output without assuming
access to a paid WAV format. The canonical script remains separate from tags.
Keep job `settings` empty for external scaffolds: generic seed, language selector,
timeout and arbitrary numeric controls are not mapped to these provider payloads.

## Generate with the selected tool

Inspect the handoff. Confirm what text/reference will leave your machine, which
voice and model will be used, and the allowance or approved cost of this attempt.
Use the available connector, provider UI or API client; keep credentials in its
secret store/environment, not JSON, logs, chat or a command pasted into a report.
Do not run an HTTP request merely because the scaffold contains an endpoint.

For API use, the `http_request.json` object inside the handoff is the request body,
not the whole envelope. `url`, `method` and authentication-header name describe
the separate client call. For a provider UI, map those settings to actual controls;
do not invent a UI field. The handoff helpers do not perform this call; the separately invoked VoiceStudio connector does its documented local call.

Save the complete returned take. If it is MP3, float WAV or mismatched format,
preserve the original and create a PCM16 working copy with FFmpeg:

```text
python "$VoiceScript" prepare "provider-output.mp3" "line-0001.wav" --sample-rate 24000 --channels 1
python "$VoiceScript" inspect "line-0001.wav"
```

For already-compatible PCM WAV, simply inspect it and use its real filename.
Choose the same format for every segment you plan to assemble. Conversion is not
an audition; listen for missing words, clipped endings and incorrect delivery.

## Record and import what actually happened

Create a receipt only after the tool produced audio. Supply its actual provider,
model, request ID if available, and any conversion in `--origin`. Give the exact
direction submitted to the tool in `--applied-direction`; use an empty string
when none was applied. For the unchanged Hume example:

```text
python "$VoiceScript" receipt "line-0001-handoff.json" --audio "line-0001.wav" --origin "Hume Octave 1; actual request ID recorded separately; provider WAV" --applied-direction "Warm and reassuring, with a little anticipation." --out "line-0001-receipt.json"
python "$VoiceScript" import-take "my-job.json" line-0001 --audio "line-0001.wav" --receipt "line-0001-receipt.json"
```

Use your real origin; don't copy an illustrative claim as if it happened. For the
ElevenLabs example the applied direction is `[whispers]`. Receipts are operator
declarations plus file hashes, not authenticated provider proofs. “Applied” here
means submitted, not successfully performed. Listening remains unobserved unless
someone actually reviews the audio.

Expected result: `state: imported` and a new private take under the job output
directory. The source is copied, not moved or linked for later mutation. Identical
current audio can be reused. Reimporting the same audio with a corrected receipt
returns `receipt-updated`, retains the old declaration in history, and keeps the
audio unchanged. The request fingerprint, WAV hash and declared
direction must match; stale jobs, changed audio and unacknowledged direction loss
are rejected. Importing does not trigger another service call.

## Continue, repair and assemble

For a selected provider voice, `select my-job.json line-0001 --out my-voice.json
--note "Selected provider voice"` retains its voice ID and policy, not a new
cross-engine cloning right. Use `plan --template my-job.json --voice-card
my-voice.json --text-file narration.txt --out narration-job.json` to plan more
text. Review the new segments: the planner starts direction empty.
The destination template's location/cost policy always wins; a conflicting saved
route is refused instead of changing that policy. A provider preset cannot use
`--use-template-backend` to substitute a different provider or voice ID.

For each segment, export a handoff, generate through the authorized tool, create
its receipt and import its take. Do not use `render` for an external backend;
that command only launches native adapters. For a weak passage, revise only its
text/direction, export a newly named handoff, generate and import that replacement.
Earlier takes remain. A global voice/model change requires new takes for every
affected segment. A fresh stochastic attempt can also use the same handoff and
import a different actual WAV; its origin records the new external attempt.

When all intended segments are current:

```text
python "$VoiceScript" assemble "my-job.json" "finished-v1.wav" --gap-ms 150
python "$VoiceScript" inspect "finished-v1.wav"
```

Expected result: complete ordered PCM WAV and assembly metadata. Missing or stale
segments and mismatched formats stop assembly. Listen to joins and deliver only
the requested final audio, script and useful records—not all private logs.

## Recover without a surprise charge

**Policy refusal:** inspect local/cloud and cost fields. Choose another route
inside the boundary, or ask the user for a changed boundary; don't flip flags
just to bypass the refusal. Unknown quota remains unknown.

**Account rejection or quota exhausted:** retain the handoff and error. Check the
actual account/endpoint/allowance. Don't repeatedly submit a billed request or
retry a timeout until you know whether a charge/output already occurred.

**Direction rejected or unsupported:** translate only where the tool genuinely
supports it. If an important instruction cannot be applied, agree the loss or
choose a different allowed route. Revise the job, issue a new handoff and keep
the real submitted direction in the receipt. Do not falsely attest compliance.

**Import says stale or hash mismatch:** preserve the original handoff/audio and
compare them to the current job. Use the matching job version or generate a new
take from the changed request. Do not edit a digest to conceal a mismatch.

**Format mismatch:** convert each source to a new PCM WAV with consistent rate,
channels and bit depth; recreate the receipt for the converted file. **Locked
job:** follow the exact PID/stale-lock recovery in [workflow](workflow.md).

Maintainer: Collaborative Dynamics, 0.3.1. This file reflects packaged command
behavior and provider documentation checked 2026-09-12; live Hume/ElevenLabs generation
was not exercised. The separately documented VoiceStudio 0.5.6 local route was
exercised for 0.3.0 on 2026-09-26. Recheck endpoint controls and account terms
when either changes. Share redacted errors through the distribution support
channel; [source notes](provenance.md) explain the rights boundary.
