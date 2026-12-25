# Choose the explorer's appearance

Archive Loom 0.6.3 includes three complete themes. Use **Theme** in the header:
**THREADSPACE** gives you open framing, fine threads and editorial reading type;
**LIGHTFIELD** uses floating smoked glass, optical rims and a raised reading pane;
**MONOLITH** uses joined black ceramic bays, recessed reading and asymmetric cuts.
Cards, text fields, controls, reading tabs, playlists, Channels and idea views
change together—not just wallpaper. The blue product label stays unchanged.

When a recording is open, it sits above the sorted catalogue with its full
player and reading pane. Its Watch later, Add to playlist and Watched controls
join Previous, Next and Theater mode beneath the panes. Other recordings retain
the selected order; pinning the open workspace does not reorder its playback queue.

Changing Theme keeps the recording, playhead, playback state, reading tab,
filters and queue. The selection is remembered in this browser for this archive.
It is separate from playlists/progress; Export backup does not transfer it. If
browser storage is blocked, a theme still works for the current visit. Another
browser starts with THREADSPACE until you choose.

An assistant should use the same Theme control to apply a requested appearance.
Do not substitute a background or edit library JSON to set a theme.

## Update an existing installation

Finish or pause playback. Keep your vault separate, retain a recoverable copy of
the old package, and export a library backup if wanted. Ask your assistant to
update the existing Archive Loom route to 0.6.3 while preserving recordings,
notes, playlists, watched status and progress. Restart only that library's local
server, then open its root local address. Restarting creates a new snapshot with
all theme assets. Older bookmarked `export-…/index.html` files remain older
snapshots even after a reload.

For offline use, generate a new snapshot with the updated `explore` command.
Keep its HTML, sibling scripts/styles/images and surrounding vault together.
Missing assets call for reinstalling the complete package and creating a fresh
snapshot, not deleting the vault or reimporting recordings.

All themes have stationary artwork, opaque reading text, distinct focus and
selection, and narrow layouts that stack the player and reading pane. System
fonts may differ across computers. No external font download or account is needed.

Rollback: stop only this library's server and relaunch the preserved older
installation against the same vault. Do not overwrite current library data merely
to change appearance. See [save recovery](troubleshooting.md#a-playlist-or-progress-will-not-save)
for library errors and [watching](explorer.md) for player controls.
