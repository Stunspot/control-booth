# Recover from a problem

Tell your AI what you expected, the vault path, and the exact error or last result. Keep the existing vault and capture plan; a fresh start can discard the information needed to resume.

The command examples on this page are for an assistant or operator running from the installed skill folder. Replace `VAULT_PATH`, `PLAN_ID`, and `SOURCE_ID` with the actual values. If that folder is not the current directory, use the full path to `scripts/loom.py`. Use the same Python interpreter as the operation you are repairing.

## The assistant cannot find Archive Loom

Confirm that the extracted `archive-loom` skill folder contains `SKILL.md`, `scripts`, `references`, and `assets`. A native plugin contains that skill under `skills/archive-loom` as well as its `.codex-plugin` folder. Give the AI the real `SKILL.md` path and ask it to read the file.

For permanent discovery, follow [the installation guide](getting-started.md#install-the-augment). Start a new task after installing a plugin if the current task still has the old capability list. A copied ZIP or a visible folder alone does not show that the host loaded its skill.

**You are ready to continue when:** the AI can read Archive Loom's entry point and run `doctor` through its chosen interpreter.

## Website capture is unavailable

Ask the AI to check the environment actually running capture:

```text
python scripts/loom.py --vault "VAULT_PATH" doctor
```

`missing_yt_dlp` or `MISSING_YT_DLP` means the optional downloader is absent from that interpreter. If another environment already contains it, use that interpreter consistently. Otherwise enable [the optional media tools](getting-started.md#enable-downloads-or-media-work). Incomplete YouTube JavaScript support means the local JavaScript runtime or `yt-dlp-ejs` needs attention even when the downloader itself is present.

`MISSING_FFMPEG` during video capture means the requested video route may need audio/video merging. Enable ffmpeg or choose a captions/audio plan if that result meets your task. Changing the requested media mode needs a corresponding plan; do not assume the existing plan changed.

`unsupported_source` is a result for that URL. Try its direct video or actual playlist/tab locator when available. Removed, private, login-required, or DRM-restricted items can remain gaps. An authorized local file can still be imported; this acquisition route does not log in or extract browser cookies.

After a tool or source problem is corrected, retry the existing plan as described in the next section. Tool detection establishes availability; the capture result establishes whether this URL worked.

## A collection stopped partway through

Ask the AI for the saved plan ID and its completed, pending, and failed item counts. Continue the same queue:

```text
python scripts/loom.py --vault "VAULT_PATH" capture --plan PLAN_ID --batch 5
```

This processes up to five eligible items. Repeat through the authorized scope; completed entries are preserved. For failed, missing-caption, or rate-limited entries, use `--retry-failed` after a meaningful correction or later retry opportunity. It makes those outcomes eligible again; it does not repair their cause.

If a process crashed and you receive `JOB_BUSY`, use:

```text
python scripts/loom.py --vault "VAULT_PATH" recover-plan --plan PLAN_ID
```

Recovery checks that the recorded process has stopped before releasing its capture lock and marks interrupted entries for continuation. If the process is alive or its status cannot be ruled out, the lock remains in place. Let the running operation finish or resolve its actual process state; do not delete its lock.

A rate-limit, explicit bot-check, or DNS failure pauses the queue before the next item. Inspect the returned diagnostic: `reason`, `http_statuses`, `phase`, and `caption_tag` distinguish a caption HTTP error from a media error when the downloader identifies that stage. Read the referenced `caption-request-N.json` to see what original track was selected and which translated formats were rejected before downloading. An unknown phase is reported honestly. Raw downloader output and signed URLs are not saved because they may contain credentials. HTTP 429 identifies a response, not a proven cause such as excessive traffic.

For a plan created with the old `en.*` caption selection, narrow it without recreating the queue:

```text
python scripts/loom.py --vault "VAULT_PATH" capture --plan PLAN_ID --batch 1 --language "en,en-orig,(?-i:en-[A-Z]{2})" --retry-failed
```

This defines eligible English/original/regional-English labels. The current capture guard then chooses one actual original-language URL; a language label alone is not proof, because even `en` can refer to a translation. The change persists for later batches, preserves completed items and files, and isolates captions between attempts. Use the retry only after examining the diagnostic and making a concrete correction. A provider message asking to confirm that the client is not a bot is an access condition, not evidence that a different playlist URL or more retries will work. Resolve that condition or supply an authorized local file. For a DNS failure, restore name resolution before resuming. If the site still refuses an item, keep its documented gap and finish the usable collection.

**You have recovered when:** the same plan has no pending items within the requested scope, successful files are registered, and remaining failures are named. Capture completion is separate from transcription and knitting; ask the AI to continue those requested stages too.

## There is a recording but no transcript

Inspect the source record to confirm that local audio or video is retained. `NO_MEDIA` means there is no retained recording for this source; a captions-only capture cannot supply speech that the site did not provide. Ask for audio/video acquisition or supply a local recording first.

When media exists, request local transcription. `MISSING_WHISPER` or `MISSING_FFMPEG` identifies an absent optional tool. `MODEL_NOT_CACHED` means the selected model has not been downloaded to the chosen cache: reuse an existing suitable model, or explicitly include its first download in setup. `MODEL_DIGEST_MISMATCH` means the cached checkpoint failed its identity check; the AI should inspect and replace that invalid cache deliberately rather than bypass the check.

**You have recovered when:** the source has timed transcript cues with local machine-transcription origin. Ask the AI to review suspect names, numbers, or phrases before knitting them. Titles and descriptions remain metadata and do not fill missing speech.

## The included example rejects a source digest

The tutorial packets are bound to the exact included fixture bytes and source URLs. Confirm that you used a new tutorial vault, the unchanged files under `assets/packets`, and the exact import locators from [the example commands](../references/example-workflow.md). Editors or line-ending conversion can change the bytes.

Use a fresh extraction of the package when an example file was accidentally changed, then rerun from a new tutorial vault. Keep any previous result you want to inspect. Do not replace an old packet's fingerprint to force acceptance. If the content was intentionally changed, ask the AI to reread it and author a newly grounded interpretation as real work.

## A semantic packet is rejected

The AI, rather than the customer, prepares semantic packets. Give it the rejection and ask it to repair the actual evidence or artifact.

A **source digest mismatch** means the proposed work was prepared against different content. The AI must read the current `task --source SOURCE_ID` result, revise its interpretation, and submit a newly bound packet. An **invalid anchor** means a reference does not fit the retained source or its timing; it needs a real passage, cue, or inspected media moment. Untimed text must not acquire invented seconds.

A **missing mesh section** means the supplied Yammerknit is incomplete. Ask the AI to finish the full artifact using the bundled method. Successful structural validation proves that the required form and references were accepted; it does not decide whether the interpretation is sound.

## An item needs revisiting

A source or dependent concept changed after that interpretation was saved. Ask:

> Inspect the changed source and show which conclusions need revision. Refresh the ones relevant to my question, preserve my annotations, and rebuild the explorer.

The previous version remains history. The marker should clear for refreshed work once it is saved against current evidence; unrelated stale work can remain visible. [Correction and revision guidance](vault-care.md#correct-a-source-without-losing-its-history) explains identity and retained copies.

## The explorer shows old work or nothing matches

For recent archive changes, ask the AI to regenerate the snapshot:

```text
python scripts/loom.py --vault "VAULT_PATH" explore
```

Open the newly returned path and check its snapshot date. If the archive exists but the visible results are empty, choose **All material**, then **Clear filters**. Videos intentionally lists only video-origin records; audio, text and documents also appear in All material. In **Use with AI**, turn off **Show chosen items only** if you were looking at a subset. Basket contents remain until you clear them.

If a question or learning path is absent, ask the AI whether one has actually been created for the scope. The views display saved work; importing sources alone does not invent the question or sequence.

## The explorer will not open or a local link fails

Check that the returned `index.html`, `explorer.js`, `explorer.css`, `threadspace.css`, and packaged image assets still sit together in the returned snapshot directory under `Archive Loom/Explorer`, with the surrounding vault in place. Ask the AI to export again if package assets or generated files are missing. For an old-looking but otherwise working page, follow [the THREADSPACE update recovery](themes.md#update-an-existing-installation); an old snapshot does not become a new export merely by refreshing it.

A browser or host may restrict local pages or refuse a media format. Open retained Markdown and transcripts directly through the host's file reader or Obsidian while that browser route is unresolved. If a local media file opens elsewhere but not in the browser, use a compatible installed media player; a transcript-only source has no local video link to recover.

Keep a copy of the exact rejected path or browser message for diagnosis. The release's browser verification limit is recorded in [verification](verification.md).

## A playlist or progress will not save

Read the save status in the left rail. **Playlists and progress saved with this archive** means the local `serve` process accepted the last change. **Saved in this browser** or **Browser-only copy** means edits are staying in this browser; choose **Export backup** for a portable copy. If a save fails or another tab changed the library, export a backup of your current library before reloading. Reopen the local library through your assistant, then import that copy if needed. Import replaces the current playlists, views, progress, and queue after a confirmation, so export the current library first when it contains work you need.

If the local address will not open, check that the assistant's `serve` process remains running and that its reported port is the one in your browser. Another process may already occupy the default port; use `--port` with an available local port. If a video shows **Recording unavailable**, its retained file may be missing or unsupported by that browser. The playlist keeps its place and **Next** can skip it while you restore the file or use its source links.

## An older saved filter disappears or will not import

Saved searches belong to the vault when the local library is running and appear under **Library data → Saved searches**, including the controls for a first saved search. Offline snapshots use browser storage, which may be unavailable or cleared. **Export filter** saves one filter JSON; **Import filter** restores it against the current snapshot. A filter retains only item IDs present in that archive, so it cannot reproduce missing material in another collection. For a fixed watch list, use a playlist.

The view importer expects Archive Loom's view JSON under 1 MB. A host-task packet is a different export and belongs with your AI, not the view importer.

## A restored vault has missing files

Restore the complete backup, including hidden `.archive-loom` and retained `Archive Loom` files. Give the engine the new vault root and regenerate the explorer. If a record exists but its media file does not, use the retained transcript while restoring the original file from a complete backup. See [backup and move instructions](vault-care.md#back-up-or-move-the-archive).

## A retained media file fails its digest check

The file no longer matches the media component recorded at import. Keep the current bytes for investigation. Restore the known original from a complete backup, or import the deliberately changed recording as a new source revision and revisit dependent work. Do not change the stored hash to make extraction pass.

## Frame or clip extraction stopped

`SELECTION_INCOMPLETE` names a retained `selection.json`. Read its status, completed output paths, time ranges and hashes. Partial output is available for inspection, but the operation has not completed and no visual interpretation is implied. Correct the concrete processing failure before creating a new selection; keep the earlier receipt and files. Invalid intervals are rejected before an output directory is created.

## A question or learning route is only a draft

Legacy records remain readable. An answer without closure evidence is labeled accordingly; a learning route without separately recorded practice and feedback stays a draft or legacy route. Ask the assistant to read the actual evidence and revise the result through the normal question or compose command. A bounded answer can honestly conclude that the evidence cannot decide the question. Do not relabel an old result by copying fields from the example.
