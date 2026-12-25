# Browse, read, watch, and return to your archive

The 0.6.3 explorer offers THREADSPACE, LIGHTFIELD, and MONOLITH through **Theme** in the header. Each changes the entire interface without interrupting the player. The controls below keep their existing behavior. Follow [theme selection and updating](themes.md) for browser preference storage, update steps, and recovery.

Ask your assistant to open the local library in your chosen vault:

> Open my Archive Loom library so I can watch my saved videos.

**Videos** is the starting page for watching. Search and filter recordings by title, channel, description, topic, transcript, or viewing state. Open a card to place its paused player beside the transcript and linked archive insights; the creator description and preservation record remain in the same reading experience. Choose **Explore ideas → All material** to browse kinds, topics, source formats, transcripts, documents, interpretations, and authored work without a known query. Full retained text and complete authored bodies are readable there; an audio source has a local player when its file is available, and a PDF or image has its preserved-file link and an explicit text-extraction gap when no text was imported.

**Back to previous item** retraces an evidence visit. **Return to results** keeps the filtered list. The wordmark returns to Videos; reload restores this browser’s per-archive view and selected item. Older saved All material starting positions now open Videos, while deliberate idea-view positions remain restorable. **Library data → Saved searches** can retain named filters even on a first visit. These browser positions are separate from vault-backed playlists and do not establish learning. Capture progress, when present, describes saved acquisition plans and their gaps, not completed interpretation.

Choose **Videos** for watching. Each recording is a card: click its main area to open the player inside that card. The recording stays paused until you press Play. The open recording moves above the sorted results so its player and reading pane have a clear workspace; the remaining cards retain the selected sort. Choose **Close** to put the player away. **Minimize** keeps a playing video available in a smaller panel; **Expand** restores it. Opening another card switches to that recording and leaves it paused.

Search by title, channel, description, topic, or transcript words. Videos start sorted alphabetically by channel, then oldest-to-newest publication within each channel. Undated videos follow dated ones, using archive date as a fallback; use **Sort by** for other orders. Expand **Channels** in the sidebar to browse channel names and recording counts, then choose one to filter the list. **Every channel** restores the full channel scope. The sidebar and Channel dropdown beside search stay synchronized; Watching is beside them and less common video filters sit under **More filters**. Filters change the list, not a queue that is already playing. If the open video falls outside the results, it stays visible above them with **Show this video** to return to it. Moving into **Explore ideas** clears watching filters so an invisible research choice cannot silently narrow your videos.

## Recognize and open an exported explorer

The explorer carries the Archive Loom film-reel icon. New exports include the Windows ICO, macOS ICNS and browser icon. On Windows, **Open Archive Loom.lnk** opens that export with its product icon. On macOS, **Open Archive Loom.command** applies the product icon to the command and **Archive Loom.webloc**, then opens the same export. Native icon application uses built-in platform facilities. If a native facility is unavailable, the export remains usable and the command result reports that icon limit; index.html still opens directly.

These entries open the offline snapshot, just like index.html; they do not start a library server or change how lists are saved. Native location shortcuts refer to the export location. After moving a copy, open index.html directly or refresh the explorer to make current entries. The macOS command resolves its adjacent files when launched. Existing snapshots remain unchanged; refresh through explore or serve to get the new icon.

## Read alongside the recording

The creator's saved **Description** sits directly below the video. It starts with the first line or two saved from the creator, even when those lines are promotional; choose **Show more** to read the complete description and use **Show less** to fold it away again. If no description was saved, the preview says so. Its original-page link stays with that description. The separate video-card teaser may skip promotional text so the card can highlight the subject.

The reading pane beside the video starts on **Transcript** and also contains **Archive insights** when there are linked interpretations and **Source record**. These views stay inside the open card. Choose **Theater mode** in the control strip below the panes to widen the video across the viewing area; the description and reading pane move below it. Choose **Exit theater mode** to return to the card without resetting the recording or selected reading tab. On a narrow screen, the video, description, and reading pane stack in that order in either mode. **Transcript** offers in-video search and timestamp buttons. A timestamp moves the playhead without starting playback. If no transcript was retained, the pane says so.

The card uses a short descriptive preview when one is available; promotional boilerplate is kept out of that preview. **Archive insights** contains the archive's source-linked interpretations, with a count and sample titles on the card. These are separate from the creator's description and from the raw preservation note. **Source record** gives preservation details and can reveal the full retained source note in the same pane. A source note may consist mainly of metadata and transcript cues, so the card does not advertise it as a substantive analysis. A recording with no playable local file can still have a description, transcript, insights, and original-page link. A retained file can also use a codec this browser cannot play.

## Keep videos to watch

Use **+ Watch later** on a card to add that video to the permanent Watch later list in the sidebar. Press it again to remove the video. For an ordered collection, open **Add to playlist** on a card and choose the current playlist, another named playlist, or **Keep as a new viewing trail**. **Keep viewing order** beside Playlists saves the current recording queue; its title comes from the material. Your playlists and Watch later appear in the sidebar with their video counts.

Open a playlist from the sidebar to see its ordered entries. Click an entry to open it paused, or choose **Play from start** to begin the whole list. Reorder entries with the labelled up/down controls, remove an entry, or delete the list. Existing names stay intact; ask your assistant in chat if you want a different name. Removing an entry or playlist does not delete the underlying recording; an immediate **Undo** is offered for removal and deletion. A missing source remains named in its list so you can repair or remove it deliberately. A video can belong to multiple playlists.

Detected **Numbered series** remain available under **More filters** and on playlist pages, where **Play** starts a course and **Save as playlist** makes an editable copy. Archive Loom orders those chapters by the number in their titles, even if their dates or topics differ. Check title-derived groupings before relying on them as a syllabus. Opening a video from the Videos results captures the displayed order as its temporary queue; **Previous** and **Next** move through it, and a finished recording advances. The queue stays fixed when filters change. Opening a playlist entry uses that playlist's saved order.

Playback progress appears on cards. A closed card has its **Watched** checkbox at the top; an open recording groups **Watched**, **Watch later**, and **Add to playlist** with the player controls below the panes. These controls let you correct watched status and keep a recording without changing its content. Resuming a partly watched video seeks to its saved position but remains paused until you press Play. An explicit **Play from start** or **Play series** action starts playback; browser autoplay rules may still require you to press Play.

## Where the lists are saved

With the normal local library running, playlists, Watch later, queue, and progress are saved with your vault. **Library data** in the sidebar shows the save status and has **Export backup** and **Import backup**. Export a JSON backup before moving to another computer or replacing a library. The JSON contains lists and progress, not retained videos, transcripts, or notes; move the complete vault for those files. Ordinary overlapping saves retry against the latest archive. If saving still fails, keep the current tab open, check the local service, and use Export backup before closing. See [backup and move guidance](vault-care.md#back-up-or-move-the-archive) and [save recovery](troubleshooting.md#a-playlist-or-progress-will-not-save).

The separate `explore` command makes an offline `index.html` snapshot. Browser storage may remember its list edits, but those edits do not write back to the vault. Export a backup to carry them elsewhere. Browser file policies can restrict offline local media. The local `serve` workflow is the verified route for vault-backed lists and progress.

Saved searches are available under **Library data** for both new and existing archives. A saved filter can change its matches as the archive changes; it is not a playlist.

## Explore ideas or bring material to your AI

**Explore ideas** contains Connections, Landscape, Timeline, Source lineage, Questions, and Learning paths. These complement the All material and Videos routes. A learning path is an authored route through ideas and practice, rather than a video playlist. Relationships and source anchors explain why items connect; a graph's shape is not evidence by itself. **Needs revisiting** points to interpretations whose basis changed, not a broken recording.

The optional **Use with AI** section is below these idea views. Choose evidence there only when you want your assistant to compare sources, prepare a learning path, or do another named task. Chosen items do not control playback or playlists. Exporting an AI task or source notes creates a file for an explicit handoff; it does not perform the analysis. Read the exported evidence and its source links before sharing it. **Export complete text** carries the complete chosen authored bodies, source text, interpretation dependencies, owner annotations and exact source bindings into Markdown. **Export task for AI** carries structured records, including referenced concept revisions. Both label missing historical context. Binary media files are not included, and local file paths work only with the original vault. Historical citations identify the retained revision they use; missing older evidence is not silently replaced with current text.

Use Tab and Enter or Space for cards and controls. The player's native controls supply keyboard playback. When chat brings in new material, a notice offers Refresh archive. You can keep watching before accepting it. Refresh preserves the active recording's time and play/pause state; reloading the live page also reads current material. Explicit offline exports remain snapshots.


## Open and close the local companion
Use the installed Archive Loom shortcut. It checks the archive and app identity, opens a ready loopback service, and reuses only the matching build. If an older build is active, finish watching and use Exit Archive Loom before reopening. The app never closes another archive's process.

Exit Archive Loom saves the current position and closes this archive's local viewer for its tabs. Closing the final tab leaves a 90-second grace period for reloads and brief disconnects. Your archive, saved lists and progress remain in the selected vault. Chat-side capture runs separately and is not stopped by closing the viewer.

A theme-opening link can include ?theme=threadspace, ?theme=lightfield or ?theme=monolith. It selects an existing appearance and remembers it in that browser; it does not change source material.
