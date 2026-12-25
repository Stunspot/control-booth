# Check, listen and recover

## Four different questions

Mechanical checks ask whether the WAV is valid and complete as a file, whether it has signal, its duration and format, and whether stored input/output hashes still match. They do not assess speaker similarity or intelligibility. Peak/RMS here are normalized PCM measurements, not LUFS, true-peak or publisher certification.

Text-fidelity review asks whether every intended word is present in the intended order. Listening is the strongest direct check available to the creator; optional ASR helps locate possible errors but can misrecognize an otherwise correct name. No ASR package is bundled. A token-limited engine may produce a valid but truncated utterance: review endings explicitly.

Perceptual review asks whether the identity, texture, accent, rhythm, emotional action and joins serve the work. Actually hear the audio before describing these qualities. If audio access is missing, retain `listening: unobserved` and present the takes for audition. A waveform plot, metadata, or transcript does not provide that evidence.

Selection records who chose the take and for what use. The helper's selection is always `agent-provisional` with `owner_approved: false`. The user may subsequently approve a voice; record that actual decision separately rather than manufacture it.

## Repair the smallest affected part

For a packaged local adapter, change an incorrect segment's text/direction and rerun `render job.json --segment ID`. A new fingerprint yields a new take; earlier audio is retained. Plain `render job.json` reuses only current matching valid files and renders stale/missing ones. If you want a deliberate alternative with identical text, change a supported setting such as seed or use a separate audition job. Do not overwrite the previous take.

For an external local app or cloud tool, `render` is not the generation command. Revise the affected segment, export a new handoff, generate through the authorized tool, create its receipt and import the replacement take. Recheck allowance or approved spend before each call. Follow [external-tool repair](external-tools.md#continue-repair-and-assemble); earlier takes remain recoverable. Without the helpers, retain equivalent records in the tool's own workflow.

Assembly refuses a missing, corrupt or stale segment. Repair that segment; do not delete it from the plan merely to obtain a green export. Use an explicit gap and hear the joins. No crossfade is applied by default, because it can damage speech attacks. Keep a dry lossless master before requested downstream processing.

Timeout, interrupted render or missing output: inspect the local manifest and segment log, verify whether the owned process stopped, correct the cause and resume. If a crash leaves `.render.lock`, read its PID and confirm no such job is active before removing that one lock. Do not kill unrelated model or desktop processes. A changed reference hash requires renewed source review and explicit authorization basis, not blind replacement of the checksum.

If model/runtime setup fails, preserve the exact error and try one credible scoped correction. Do not cycle through arbitrary packages or silently move private speech to a cloud provider. CPU may work more slowly; that is a disclosed route choice, not an invisible fallback.

## Delivery boundary

Return the playable WAV, useful recipe/manifest and the remaining decision. Do not claim broadcast, audiobook-platform or other compliance from a generic preset. If a destination specifies RMS, LUFS, true peak or another measure, use that actual measure on the final processed file and inspect the current specification. FFmpeg loudness processing has its own mode/rate rules; named processing derivatives should retain dry masters and exact settings.
