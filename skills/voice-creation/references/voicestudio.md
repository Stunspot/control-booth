# Generate through your running VoiceStudio app

VoiceStudio is an optional desktop speech application. This connection sends one directed passage to its local CosyVoice3 engine, saves the WAV, records the submitted direction and imports the take for Voice Creation's existing audition, repair and assembly workflow. It requires Python 3.10+ for this small standard-library client, a running VoiceStudio 0.5.6+ service, and a separately installed/configured CosyVoice3 engine. It does not download another Python environment or models.

## Start with what is already installed

Check the user's existing app before proposing setup. If needed, install [VoiceStudio](https://github.com/debpalash/VoiceStudio) and choose its runtime directory through its installer. Configure only the selected CosyVoice engine; an existing compatible CosyVoice environment/model can be reused through the app's documented external-engine configuration. Reuse is a checked setup choice, not an assumption that every environment is compatible. App, code, model and reference terms remain separate. Keep the app open while generating.

Resolve the installed skill root, then run:

```text
python "<skill-root>/scripts/voicestudio.py" check
```

This reads local health, engine availability and actual voice profile IDs. Availability is not a successful inference test. OpenAI aliases such as `nova`, `alloy` and `shimmer` map to a default; they are not distinct speaker identities. `default` explicitly chooses the app's default reference. Select a real profile ID when continuity matters and retain its authorized reference in the app. Changing a profile's reference requires fresh takes and renewed audition, even when its ID stays the same.

Copy [the job example](../examples/voicestudio-job.json) to a private work folder. Replace the demo profile, model revision and authorization note with checked values. Set the actual text and explicit nonempty segment direction. Blank direction is refused because the app can inherit profile instructions that would be absent from the receipt. The example's demo is a provisional audition, not an approved narrator or Nova identity. Keep settings empty: this connection maps canonical spoken text, profile ID and prose direction, not seed, speed, language or arbitrary numeric controls. Pronunciation substitutions use the existing job mechanism. Check the app's text-normalization preference to preserve intentional wording.

## Make and audition one take

```text
python "<skill-root>/scripts/voicestudio.py" render "my-job.json" line-0001 --out "audition-01.wav"
```

The connector verifies the job's local/no-charge policy and prose route, checks the service, requests `model: cosyvoice` explicitly, and sends direction through `instructions`. It preserves a handoff, WAV and receipt beside the chosen filename, then imports the take into the job output directory. The recorded model revision is the operator's checked declaration; the service does not attest the installed weight digest. The receipt records submission, not perceptual success. Present playable audio and ask/listen for identity, pronunciation, intent and pacing. Save the user's description as feedback on that take; establish stable identity with further audition before adopting it.

A cold model load can take several minutes. The client waits up to 15 minutes and makes one request without automatic retries. Existing audio, handoffs and receipts are never overwritten. For a repeat or revised line, choose a new filename. The app endpoint can be changed with `--url http://127.0.0.1:PORT` before `check` or `render`; only loopback HTTP is accepted, proxies are bypassed, and redirects are refused.

Continue using `voice.py select`, `plan`, `assemble` and `inspect` as described in [the external workflow](external-tools.md). Native adapters and manual tool handoff remain available. VoiceStudio's MCP tools can be connected separately through the host when desired; this helper needs no MCP registration. When using MCP directly, inspect that tool's actual mapping rather than assuming it accepts this HTTP payload or selects this engine.

## Preserve the work when something fails

If the app is closed or the engine is unavailable, retain the brief and start/configure that chosen route. A failed request never authorizes cloud use or model downloads. If a timeout occurs, inspect VoiceStudio history/output before another attempt: the service may have finished after the client stopped waiting. A returned file is retained even if format/import checks fail. Use the saved handoff and the existing `voice.py receipt`/`import-take` commands to recover matching audio without another synthesis call. Preserve invalid sources and prepare a separately named PCM16 working copy where needed.

This connection supports selected-reference speech with prose direction. Original voice creation/profile setup remains a separate authorized operation; transcription, microphone conversation and real-time turn-taking are not qualified by this integration. VoiceStudio app code is AGPL; its optional models have their own terms. No VoiceStudio source, model weights or personal reference audio ships in this ZIP. HTTP mapping was inspected and live local generation checked against 0.5.6; recheck future app changes when behavior differs.
