# Collect recordings and recover their evidence

Read the source request as a desired collection and transformation. Identify the locator, destination, media choice and requested depth from the conversation. Preserve the distinction between a channel queue, successful files, available captions, ASR, visually inspected moments and model-authored understanding.

## Pace every remote acquisition

Treat remote acquisition as one serial workflow, whatever the provider, file type, or tool. Enumeration, metadata screening, captions, media, and supporting documents use the same baseline: one operation at a time across this host's processes and vaults, with at least 15 seconds after it finishes before another begins. This caps quick operations below four per minute; a source may require several operations and HTTP requests. Local import, verified source reuse, ASR, and frame extraction consume no remote slot.

The packaged `plan` and `capture` paths enter `scripts/loom_acquisition.py`'s shared lane automatically. Its OS lock spans the complete remote operation and releases if the process ends; its disposable pacing record lives under the host temporary directory. Downloader defaults also leave three seconds between extractor requests, five before subtitle downloads, and 20-30 before media downloads. These delays reduce bursts; they do not promise access or a safe provider quota.

Put custom remote helpers and alternate download tools through that same `acquisition_lane()` context, enclosing the complete fetch and body read. Use the normal downloader defaults for metadata screening too. Start with flat channel/playlist enumeration, select candidates locally, and fetch full metadata only for useful candidates; reuse retained metadata rather than looking up the same video again. Keep remote work serial even when local interpretation runs in parallel. A batch size or a new process never exempts a fetch from pacing. Do not nest the lane around an engine command that already enters it.

```python
from loom_acquisition import acquisition_lane

with acquisition_lane():
    with urllib.request.urlopen(request, timeout=30) as response:
        data = response.read()
```

For metadata through yt-dlp, use `loom_media.yt_command()` with `--skip-download --no-write-subs --no-write-auto-subs --no-playlist --dump-single-json` and call it through `loom_media.run_acquisition()`. A raw `YoutubeDL` loop with a short sleep discards both the shared lane and normal extractor spacing. Download fragments and redirects belong to their enclosing operation; use the tool's internal retry/request delays rather than launching concurrent transfers.

Pause requests to a provider on its first explicit bot check or rate-limit response. Carry the pause across metadata probes, caption-only fallbacks, new queues, and alternate tools. Leave at least two hours without requests to that provider before one bounded diagnostic, with internal retries disabled. Another refusal extends the quiet interval to four hours, then eight; stop the recovery branch if a useful next test needs an external change. These are conservative local retry intervals, not published provider reset times. A changed user agent does not cancel the pause. Apply stricter provider limits on top of the baseline; never use a provider-specific rule to weaken it.

Record operation start/finish times and the configured delays when auditing cadence. Count source lookups and observed HTTP requests separately; file completion timestamps can estimate operation cadence but cannot establish the request count or the cause of a provider block.

## Plan the collection

Run `doctor` to inspect the active Python environment and available optional tools. Plan the exact URL through the engine, selecting `captions`, `video` or `audio` from the user's intent. A bounded exploratory request can use `--limit 25` or the requested count. An explicit whole-channel/feed/playlist request uses `--all`, creates a resumable complete queue, and then runs bounded capture batches. A default 25-item plan is partial enumeration; never describe it as the whole channel.

```text
python scripts/loom.py --vault "VAULT_PATH" doctor
python scripts/loom.py --vault "VAULT_PATH" plan "SOURCE_URL" --limit 25 --mode captions
python scripts/loom.py --vault "VAULT_PATH" plan "SOURCE_URL" --all --mode video
python scripts/loom.py --vault "VAULT_PATH" capture --plan PLAN_ID --batch 5
```

The two plan examples are alternatives, not a sequence to execute blindly. The default caption selection is `en,en-orig,(?-i:en-[A-Z]{2})`: eligible English and regional-English labels, including their original aliases. Capture chooses one original-language transcript, preferring a human caption and otherwise an original automatic track. These expressions define eligible languages, not a request to fetch every match. Choose another explicit `--language` selection when needed. Use the returned plan ID. Continue capture batches until the authorized queue has no pending items, the user stops, or a specific limit prevents further progress. Preserve failures and partial items in the queue. After a concrete corrective action, use `--retry-failed` for a bounded retry; a persistent authentication, extractor or network failure merits a precise gap rather than indefinite repeated attempts.

Trace a failed acquisition backward from the request boundary: the actual caption URL and source language, the selected extractor track, then the saved language intent. A label such as `en` alone does not establish an original English caption. The packaged capture guard checks YouTube's original timed-text endpoint and `lang`, rejects URLs containing a translation target (`tlang`), and selects one track before caption I/O. It preserves the provider's URL intact; stripping a translation parameter from a signed URL is not a repair. Each attempt retains a redacted `caption-request-N.json` recording the selected label, origin, source language, format, URL hash, and rejection counts, never the signed URL or headers. Read that receipt alongside the item diagnostic. If no eligible original track exists, preserve available media and report `missing_captions`; use the local-ASR path when available. A successful media download is not a completed transcript acquisition.

Capture checks for an already retained source with the exact same video URL before downloading an eligible item. Reuse requires the same capture mode, a retained caption language admitted by the current selection, available transcript/cues, and SHA-256 verification of the retained caption and any required media file. A verified match completes the queue item with the existing source ID and explicit reuse provenance, without a network attempt or another copy; its attempt count is unchanged. A missing, corrupt, incompatible, or differently addressed source follows normal acquisition. This conservative check does not merge URL aliases or titles, and a paused queue still requires an explicit resume.

For a saved plan with an overbroad language selection, update and resume that same queue after inspecting the failure:

```text
python scripts/loom.py --vault "VAULT_PATH" capture --plan PLAN_ID --batch 1 --language "en,en-orig,(?-i:en-[A-Z]{2})" --retry-failed
```

The selection is saved for later batches. Completed items and existing files are preserved. Each attempt uses a separate caption directory, so an older translation with the same language label cannot become the new original transcript; partial media can still resume. Omitting `--retry-failed` updates the selection but leaves a paused queue paused. A language correction does not remove a provider bot check or authentication requirement.

For a one-batch diagnostic, `capture --user-agent "BROWSER_USER_AGENT"` sends that printable header value to yt-dlp. The override is not saved with the plan and does not read browser cookies or import a browser profile. It is not a substitute for a provider access decision.

For a fresh anonymous batch, use `capture --plan PLAN_ID --batch 1 --fresh-anonymous`. This ignores the shared downloader disk cache, explicitly disables cookie files and browser-cookie import, and disables internal HTTP, fragment, and extractor retries. Each item still runs in a new process with the normal downloader identity and shared acquisition pacing. It does not change the network route or IP, impersonate an account, clear global caches, or guarantee the provider sees a new client. It cannot be combined with `--user-agent`, is not saved in the plan, and leaves bot-check/rate-limit pauses intact. Add `--retry-failed` only for an explicitly justified retry after the access condition changes. A successful cache-disabled attempt alone does not establish that caching caused an earlier failure; elapsed time may also explain recovery.

Capture returns an allowlisted diagnostic with a reason, observed HTTP status codes, an error phase and failing caption label when identifiable, and a hash of stderr. It does not retain raw errors, signed stream URLs, cookies, or headers. An unknown phase remains unknown. HTTP 429 establishes the response, not its root cause: distinguish a translated-caption endpoint failure from an original-caption failure or an explicit bot check using the request receipt. `rate_limited`, an explicit `bot_challenge`, or a DNS `network_unavailable` result pauses the queue before the next item; pending items stay pending. A private or removed individual video remains an item gap. Resume a paused queue explicitly after a concrete correction or access-condition change, rather than repeatedly requesting the remaining videos.

Select public non-DRM sources and locally supplied files within the user's authority. This workflow does not extract cookies, log into accounts, circumvent access restrictions, modify a channel or upload media. Do not add those actions as a clever fallback. If a sensitive-access source is requested, describe the unresolved boundary and accept an authorized local file. A supplied usage note travels with the record; do not invent a legal questionnaire for ordinary authorized work.

If a capture was interrupted and its plan remains locked, use the supported recovery operation:

```text
python scripts/loom.py --vault "VAULT_PATH" recover-plan --plan PLAN_ID
```

Recovery checks that the recorded process has stopped before releasing the lock, changes interrupted running items to a resumable state, and preserves partial artifacts. Uncertain process status remains busy. Inspect the result, then resume `capture`; never delete a lock to override a process that may still be writing.

## Retain the media, not just its words

For `video`, preserve captured audiovisual media alongside captions and metadata. For `audio`, preserve the requested listening source; caption-only mode intentionally retains captions/metadata. In every path, register only completed files through the engine, with a stable source identity tying related media and transcript together. Inspect the returned source record rather than assuming a filename proves complete capture.

Capture source coverage as observed. Existing human captions and machine captions may differ; record the actual origin. Absence of captions is a recoverable condition when audio and local ASR are available. Source families and optional tool choices are documented in [dependencies-and-sources.md](dependencies-and-sources.md); an upstream extractor listing is not a successful acquisition receipt.

## Transcribe locally when needed

When the user requested transcripts and suitable audio/video is already present, use local Whisper through the engine. Name the model and cache directory consciously; compute time, language accuracy and download size differ. Reuse an existing local model. Add `--download-model` only when downloading that model is within the user's requested setup/transcription scope; the flag makes the transfer explicit. No cloud transcription service is silently substituted.

```text
python scripts/loom.py --vault "VAULT_PATH" transcribe --source SOURCE_ID --model base --model-dir "MODEL_DIRECTORY"
```

Read the resulting transcript and origin. ASR can mishear names, symbols, negation and numbers; inspect suspect passages before deriving a consequential claim. Mark absent diarization plainly. A transcript becoming available does not mean the source has been knitted or verified.

## Recover visual evidence and useful media selections

Choose moments from the user's question, actual cue references or a demonstrated sequence. Extract a small representative set of frames, inspect the returned images using the host's visual tool, then take additional frames when a meaningful transition remains unresolved. A still frame proves neither motion nor a complete procedure. Use a clip when temporal context is necessary.

```text
python scripts/loom.py --vault "VAULT_PATH" frames --source SOURCE_ID --times 10,25
python scripts/loom.py --vault "VAULT_PATH" clip --source SOURCE_ID --start 10 --end 25
```

Keep derivatives tied to source and time. Describe observed details with the original moment attached. If the host cannot inspect images, deliver extracted frames as uninspected selections and continue with spoken/textual evidence; do not substitute a visual description guessed from the transcript. Supplied PDFs can be preserved as supporting files and linked evidence; use the host's available document reader for actual contents, retaining page locators. PDF presence is not automatic text extraction or OCR.

## Continue into the requested knowledge work

For “collect and knit this channel,” acquisition is followed by pending `task` records, full host-model Yammerknits, useful cross-source bridges and any requested explorer/knowledge artifacts. Follow [semantic-work.md](semantic-work.md). Work in bounded source batches and keep the authorized foreground pursuit alive. For a download-only request, finish with the usable collection and exact missing items.
