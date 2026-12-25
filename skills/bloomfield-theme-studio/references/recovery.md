# Recovery — Protect Saved Themes and Work in Progress

Always preserve the user's working Markdown packet, generated artwork, and existing Scrapbook folders before repairing an interrupted operation. Never disguise corrupted or changed bytes by hand-editing hashes inside `.scrapbook-theme.json` or `.scrapbook-capture.json`.

## A theme or artwork seems missing

1. Check `coverage`, `warnings`, and `next_offset` in the JSON output from `list` or `search`, and try `search "<word>" --kind media` when looking for standalone labels or backgrounds under `Labels/` or `Backgrounds/`.
2. Run `python scripts/scrapbook.py show "<Theme Name>"` to inspect the current committed revision's exact declared `assets`. If an earlier image was intentionally omitted in a newer revision, it remains safely preserved in `Revisions/<older-id>/assets/` rather than silently reattaching to the current text.
3. If two scopes share the same theme name, pass the exact relative Markdown path returned in `matches` to `show`.

## A save was interrupted

If `save` or `sync-theme` stops mid-copy, the helper leaves the previous `current_revision` pointer untouched and keeps the partial folder (`Revisions/.incomplete-...`) for inspection. Fix the underlying disk or file-path issue, keep your working `.md` and media files outside `Collections/`, and re-run `save` (or `sync-theme` with the same collection and scope). A clean new revision will commit without losing prior history.

## Active or stale write lock

`.scrapbook-write.lock` records the writer's `pid` and `started_at` timestamp so concurrent saves cannot corrupt a collection.
- If another save is still running, wait a moment and retry.
- If a prior process crashed and its `pid` is confirmed no longer running, move `.scrapbook-write.lock` to a backup folder outside Scrapbook rather than deleting blindly, then retry your save and run `gallery` to refresh `Gallery.html`.

## Hash mismatch, path collision, or unavailable tools

- **Modified files inside `Revisions/`**: Managed revisions are immutable snapshots. Restore tampered files from backup before appending a new edit, and make legitimate changes in a fresh working file saved via `save`.
- **Symlinks or reserved names**: The helper refuses symlinks/junctions and OS-reserved device names for portable safety; copy the real regular files into an ordinary directory first.
- **Chat-only environments**: When running in a web chat without local Python execution, read [SKILL.md](../SKILL.md) and its references directly in context, deliver copy-ready Theme Packets and prompts in chat, and let the user save files locally.
