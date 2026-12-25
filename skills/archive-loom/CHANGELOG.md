# Changelog

## 0.6.3 — 2026-10-23

Require a patched optional Brotli binding and check native curl-cffi and selected Node decoders before media acquisition. The media requirements now install Brotli 1.2.1 or newer. Unsafe environments stop before a downloader command runs; supplied-file import, local playback and existing archives remain usable.

v0.6.2 same-version watching restoration — 2026-10-16: Videos is the home view again. The original player, transcript, linked insights, theater view and named themes remain together. Older records-home preferences return to Videos; rewatching preserves position and watched status. Empty archives point back to the Archive Loom conversation.

v0.6.2 same-version repair: reuses a validated cached explorer export, serves current vault data, and completes startup without repeating the full archive export.

# Archive Loom changelog

## 0.6.2 — 2026-10-15
Preserves the existing archive browsing, transcript and playback experience. Adds identity-checked native launching, graceful Exit and last-tab cleanup, current material on refresh/reload, and safe playback saves across immediate reloads. Viewing trails can be kept directly from the current selection without naming forms; existing lists remain intact. Explicit theme-opening links support Scrapbook.

## 0.6.1 — 2026-10-12

Distinct installable update of the accepted complete archive restoration and native-icon repair. Current package and plugin identity advance together; source craft, all executable code and artwork remain unchanged. Original observations retain their cutoffs; native macOS execution remains unclaimed.

Same-version presentation restoration: recognizable Archive Loom browser, Windows and macOS icon assets now propagate into new explorer exports and bind their existing file-entry surfaces. Archive/library semantics and original artwork are preserved.

## 0.6.0 — restoration, 2026-10-07

Restores no-query archive discovery through All material; full source and authored-text reading; exact return points; retained-format facets; visible archive identity, capture gaps and saved searches; complete portable text and interpretation dependencies; honest draft/answer states; metadata revision history; changed-media rejection and partial extraction receipts. Initial library loading cannot erase early edits. Complete deterministic candidate builds preserve existing output. Original source seeds, identity-bound tutorial packets, theme sources and artwork remain exact. These changes restore the accepted archive and grounded-transformation promise; no new provider or learning assessment is claimed.

## 0.6.0 — 2026-09-26

Adds complete LIGHTFIELD and MONOLITH presentations alongside THREADSPACE, with a native Theme selector. LIGHTFIELD uses suspended glass planes, optical artwork, and a separate reading leaf; MONOLITH uses joined ceramic bays, restrained chamfers, and recessed controls. Both cover navigation, search and editable fields, playlists, player and reading surfaces, transcript and source records, idea views, empty/error states, keyboard focus, and narrow layouts. Theme selection persists per archive in the browser and changes appearance without rebuilding the player or altering the vault library. All generated exports and customer packages include the complete styles, scripts, images, and preserved source theme blocks. THREADSPACE remains the default; the blue product label is unchanged. No new runtime dependencies or internet font downloads.

## 0.5.0 — 2026-09-25

2026-09-26 same-version browsing repair: defaults to channel A–Z and oldest-to-newest publication within each channel, with undated recordings last and archive-date fallback. Replaces the primary Numbered series sidebar with an expandable Channels browser, recording counts, and synchronized channel selection. Series filtering and playlist-page series playback remain available. Channel selection preserves the open recording and its captured playback queue; library schema and THREADSPACE identity are unchanged.

Introduces THREADSPACE as the complete default explorer presentation: generated luminous filament artwork, open recording rows, a slim navigation spine, editorial serif reading typography, timestamp-spine transcript navigation, and coordinated playlists, controls, and idea views. New exports include the full theme assets. Preserves the existing player, reversible Theater mode, descriptions, reading tabs, watched controls, library data format, and product label. No external fonts or new runtime dependencies. Old snapshots retain their old appearance until a new export is opened; see the update guide.

2026-09-25 same-version presentation repair: restores the concept's larger recording titles and transcript typography, roomier navigation rail, balanced player/reading width and framed reading pane. Removes duplicate teaser text above an open recording while retaining its full description and archive insights below. Responsive layouts and native video controls remain in place; reopen a newly generated snapshot to see the repair.

2026-09-25 owner-requested surface finish: lightens the filter-bar veil by five percentage points, carries the same translucent treatment through recording and idea panels, fixes the filament background to the viewport, and adds gently rounded corners with subtle bevel highlights. Text and retained video remain fully opaque.

## 0.4.0 — 2026-09-25

Adds a reversible Theater mode that gives the retained video the full viewing width, with the creator description and transcript/source reading pane below it. Switching modes keeps the current video, playhead, playing or paused state, and selected reading tab. The collapsed description now shows the first useful lines actually saved with the source, including an honest fallback for missing descriptions; the separate card teaser still filters promotional copy.

2026-09-25 same-version maintenance: replaces the per-card Mark watched button with a Watched checkbox at the top of each video card. The Videos list now starts alphabetically by channel, then title, while the other sort choices remain available.

## 0.3.0 — 2026-09-25

Rebuilds the explorer around watching: each video card opens a paused in-place player with the creator description directly below the video and a separate reading pane for searchable transcript, linked archive insights, and the inline preservation record. The description starts as a short preview and expands in place. Video descriptions reach the explorer through a bounded export field; card previews omit common promotional boilerplate and show substantive insight titles when present. Watch later and named playlists live in the sidebar, each card offers direct add actions, and detected numbered series can play from the sidebar or be saved as editable playlists. Filters leave an open video visible, while idea-only selection no longer narrows video results. Existing vault libraries remain readable.

## 0.2.0 — 2026-09-25

Adds a vault-backed local library for editable ordered playlists, fixed playback queues, saved searches, watch progress, and watched status. The video player can close, minimize, switch recordings, and advance through a queue without being reset by filters. Video topics include linked conceptual work; stale source results point to affected interpretations. The optional research basket is separated from watching, and mobile browsing places videos before secondary saved-search controls. Offline snapshots remain usable with browser storage and portable library export/import.

## 0.1.1 — 2026-09-23

Adds the primary Videos view with search, sorting, channel and topic filters, and in-page playback. The release includes the SHATTER presentation, the capture options and overlap reuse described below, and the accepted caption and recovery repairs.

2026-09-23 same-version maintenance: caption selection now checks the actual request before downloading. The guarded downloader chooses one original-language track, rejects YouTube translation URLs (including translations labeled `en`), retains safe request provenance, and isolates caption files by attempt so older same-label translations cannot be reused. Original regional aliases such as `en-US-orig` are eligible. Media without captions remains an explicit transcript gap. The corrected anonymous route preserved video/audio and one original English transcript for the previously failing video crt6OiN7Nk4 on its first post-repair attempt; this is per-source evidence, not universal provider availability.

The earlier label-only fix narrowed `en.*` to English and regional-English labels. It reduced fanout but could still admit a translated `en` URL or request duplicate original aliases; the request guard above supersedes that assumption. Existing capture plans can still be corrected with `capture --language`; completed items remain intact and human platform captions are preferred when available.

Capture failures now include structured, credential-free diagnostics with an observed HTTP status and error phase where identifiable. Explicit provider bot challenges and DNS failures pause the remaining queue, as rate limits already do. Successful retries clear stale failure reasons. Regression fixtures cover selection, saved-plan recovery, translation leftovers, sequential per-video URLs, paused queues, and diagnostic privacy.

Capture accepts a validated, per-batch `--user-agent` override for a bounded diagnostic without loading a browser profile.

Capture also accepts `--fresh-anonymous`: an invocation-scoped, cache-disabled anonymous batch with zero internal retries, unchanged pacing, the default downloader identity, and the existing stop-on-challenge behavior. It never imports account cookies, changes the network route, or claims to reset a provider's view of the client. Offline fixtures cover its command construction, CLI propagation, option conflicts, and queue pauses.

Overlapping capture plans reuse a source with the exact same URL only after mode/language matching and verification of retained caption/media hashes plus transcript availability. Reuse records the existing source revision and verified components, preserves network-attempt counts, and performs no download or reimport. Missing or mismatched evidence falls back to ordinary capture; existing queue pauses remain effective. Offline regressions cover reuse, corruption, missing files, incompatible selections, and pause/resume behavior.

Atomic capture-plan saves briefly retry Windows sharing/access errors from a concurrent reader or scanner, without repeating a provider request. Persistent denial still fails and preserves the previous plan; offline tests cover transient success and persistent failure.

These changes are released as v0.1.1, correcting their earlier inclusion in maintained v0.1.0 packages. They do not assert that provider rate limits or bot checks have been removed.

## 0.1.0

First local build: recorded media and transcript preservation; optional public-media acquisition and local ASR; complete host-authored Yammerknits and typed connections; source-bound questions, comparisons, learning paths, procedures and briefs; versioned vault custody; and six offline explorer views.

Includes portable skill and native Codex plugin packaging, customer documentation, canonical source provenance, and runnable synthetic examples. See [verification scope](docs/verification.md) for observed behavior and remaining validation boundaries.

The offline explorer now uses the owner-supplied Bloomfield SHATTER theme: dark glass surfaces, rupture-red accents, cool-steel text, motion-reduced fracture feedback, and the retained SHATTER artwork in every export.
