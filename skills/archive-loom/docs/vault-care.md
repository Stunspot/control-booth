# Use Obsidian, correct sources, and keep a recoverable vault

Your vault is the archive folder you selected. Archive Loom's installed skill is separate: keep your library outside the skill or plugin directory so a product update does not replace your material.

## Use an existing Obsidian vault

Give your AI the existing vault's full folder path:

> Use this existing Obsidian vault for Archive Loom. Initialize its managed folders, then import only these named notes and transcripts. Keep my existing notes in place.

Initialization creates `.archive-loom` for operational state and `Archive Loom` for managed content. It does not scan or import the rest of the vault. Source notes and transcripts use Markdown and Obsidian-style links; Obsidian itself is optional.

Choose the original notes you want the AI to connect. Importing a note preserves a copy with user-supplied origin. Editing the original note later does not automatically update that imported copy: ask the AI to reimport it when you want the archive to use the new contents.

## Know which files to edit

| Material | How to work with it |
|---|---|
| Your existing notes outside the managed folders | Continue editing them normally. Reimport a selected note when its new version should enter the archive. |
| Your own comment about an archived item | Ask the AI to save an annotation, preserving your wording and its target. |
| A transcript correction | Correct a separate working copy, then import it against the existing source identity. |
| Generated source notes, concepts, meshes, questions, and compositions | Ask the AI to revise them through Archive Loom so references and versions stay connected. |
| `.archive-loom` state and capture jobs | Let the engine manage them. Use supported commands for changes and recovery. |

Manual edits to generated Markdown are not automatically read back into Archive Loom's records. For a durable contribution that should survive rebuilding, use your own note or an annotation.

## Correct a source without losing its history

1. Identify the existing source by title and original URL, or ask the AI to show its source ID from the catalog.
2. Supply the corrected transcript or note as a separate file. Explain that it belongs to that source:

   > This is a corrected transcript for [source title/URL]. Import it as a new revision of that existing source, retain its earlier material, and show me the conclusions that now need review.

3. Have the AI verify that the returned record kept the same source ID and changed its revision when content or meaningful metadata changed. A metadata-only correction writes a new source note and retains the component bytes/hash; it does not automatically invalidate an interpretation of unchanged content. The engine preserves earlier retained files and marks dependent work stale.
4. Ask it to reread the corrected material, revise the relevant Yammerknits and conclusions, preserve your annotations, and refresh the explorer.

Source identity comes from a recorded URL or, for a local-only import, the original resolved file path. Renaming or moving a corrected local file can otherwise create a second source. The AI can attach the file to the existing record with `metadata.source_id`; it should use the real catalog ID. Do not rename an unrelated work merely to make it look like a revision.

A stale marker means the basis changed; it does not decide whether the old conclusion is wrong. Revision work must inspect the change and its implications. Historical evidence remains available through its retained revision when included in the explorer snapshot.

## Revise a question or conclusion

> Revise this question's requirements to include implementation cost. Keep its identity and prior version, assess the new requirement, and refresh the explorer.

Questions and compositions can retain their IDs across revisions. Your AI should use the current record and evidence, preserve the previous version, and explain a changed conclusion. An annotation is your comment on the work; it does not silently overwrite a source or promote a model interpretation into fact.

## Back up or move the archive

1. Finish or stop active archive operations before making a consistent backup.
2. Copy the **complete vault folder**, including hidden `.archive-loom` state, managed `Archive Loom` content, and any personal files you intend to retain. Turn on hidden-file copying in your backup tool if needed.
3. On the destination computer, give Archive Loom the new vault root path. The managed file references are relative to that root; the installed Augment can live elsewhere.
4. Ask the AI to read `status`, open a retained source and transcript, and regenerate the explorer. Check its local links from the restored location before relying on the backup.

You do not need to redownload sources to read the retained Markdown and media. Install optional download or media-processing tools only for work that needs them. Restoring generated notes alone will not restore capture plans, revision bindings, or the engine's complete state.

## Share a smaller result

Use the optional [Use with AI export](explorer.md#explore-ideas-or-bring-material-to-your-ai) for a scoped comparison or handoff. A playlist keeps an ordered set of source IDs; an older saved filter may change its matches. Neither an AI export nor a library backup contains retained video files. The complete-text export carries selected authored bodies, source text and version bindings, so its text can be read away from the vault. Local binary links still need the corresponding retained files. The Export backup JSON also carries watch progress, but the complete vault is required for recordings and transcript links. A complete vault carries originals, transcripts, generated work, annotations, and operational records. Choose the material appropriate to the recipient, and include needed local files when the result should work on another machine.

Metadata corrections can change the context of a conclusion even when the retained content hash stays the same. Existing dependent interpretations receive a source-context review flag. Reassess and revise through the ordinary packet commands; a changed title or date does not rewrite the original bytes or fabricate a new model review.
