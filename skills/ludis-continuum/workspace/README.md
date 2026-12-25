# Ludis campaign companion 1.6.0

Keep a scene, its source, and the next meaningful choice within reach. Ludis's companion lets you move between prepared scene aids and the material behind them, follow another scene, and return to where you were reading. Use Ludis in your AI conversation for source understanding, creative work and campaign changes.

## Open the companion

You need Python 3.10 or later. Keep the complete Ludis folder in a stable location.

On Windows, open **Install Ludis.cmd** in this workspace folder to create the **Ludis Campaign Table** desktop shortcut. The shortcut uses the files in this installation, so keep this folder after setup. You can also open **Open Ludis.cmd** directly. On macOS, run **Open Ludis.command** with Python 3 available as `python3`.

Ludis opens in your browser and resumes a known campaign. If its folder is unavailable, the companion keeps that selection visible and offers recovery. When no campaign is known, a clearly labelled fictional rescue at a flooding tollhouse gives you something to try. Expand a question under **When the table turns**, open its source, follow either scene branch, then return. Nothing advances the flood or records an outcome automatically. Your own campaign material is not included in that example.

Choose **Choose campaign** to connect an existing native v2 campaign on Windows. If you have ordinary notes or books rather than a prepared campaign, start in the Ludis conversation: ask it to read the relevant material, prepare scenes and source-bound aids, and connect the resulting campaign. The companion does not turn a folder of books into scenes on its own. On macOS, ask the host to configure the existing campaign path using the command in Host configuration and existing tools; native folder selection is Windows-only.

## Read, follow a branch, and return

Choose a scene from the sidebar. Read its situation and **Source and draft status** before treating a proposal as established campaign fact. Prepared aids under **When the table turns** connect a question or possible turn to the passages used to prepare it. Open those passages to inspect the wording yourself.

Follow a connected scene when play takes that turn. Use **Return to** to get back to the earlier scene, or **Return to scene** after reading supporting context. **People, rules and handouts** keeps other campaign entries accessible. Search finds matching words in campaign sources; it does not perform a new interpretation.

When source material or prepared aids change, **Read updated material** brings the new version into view. An aid whose source no longer matches is withheld with a recovery message. Open the source and ask Ludis in the conversation for a fresh reading; changing the text does not make the earlier interpretation current automatically.

## Keep books, maps and sound close

Open **Books, maps & sound** to browse the campaign folder and connected material folders. On Windows, **Choose another folder** connects an existing folder. Files stay in their original location. Browse into a subfolder, use **Parent folder** to return, or search filenames in the current folder.

PDFs, raster images, audio, video, Word DOCX, Markdown and plain text have in-app readers. Image zoom and media controls support use at the table. Word previews show text; use **Open original** for layout and illustrations in your usual application. **Save a copy of the original** retains the original file bytes. Close the reader to return to the scene.

A folder listing stops after 5,000 entries or three seconds and tells you when it is incomplete. Open a smaller subfolder if needed. Browser file access is limited to 500 MB per file, and text previews to 12 MB with a 250,000-character display limit. Use **Open original** when a file is too large or its layout matters. A missing file does not remove the campaign or replace its sources.

## Earlier notes and player material

**Saved session** shows earlier preparation, character resources, encounter state and session notes from the existing table state. This view is read-only. Ask Ludis in the conversation to prepare an update when needed; opening the saved session does not record new play.

**Player window** opens only the selected player package whose exact bytes have a finalized local approval. The host must prepare and connect that package using the existing export and approval workflow. A changed or unapproved package needs a fresh approval. The player window uses a separate local browser origin and exposes the approved package, not the GM companion's controls. It is a view on this computer, not a remote multiplayer service.

## Return, appearance, and recovery

**Night Routes** and **Patchwork World** offer the same reading and navigation functions. Ludis remembers your appearance and reading position for the campaign. Use **Exit Ludis** when finished; reopening resumes the saved view. Closing the browser alone can leave the local service running briefly.

If an earlier running version is detected, finish that session with **Exit Ludis**, then reopen the current launcher. If startup fails, check Python 3.10 or later and reopen **Open Ludis.cmd** to read its error message. If you moved the installation, rerun **Install Ludis.cmd** from its new location. Preserve your campaign and connected source folders during recovery.

Application settings live outside the installation at `%LOCALAPPDATA%/Collaborative Dynamics/Ludis` on Windows, or `~/.local/share/Collaborative Dynamics/Ludis` elsewhere. `LUDIS_COMPANION_HOME` or `launch --home PATH` selects a different application-data folder. Choose a separate folder outside the program files and keep the same home when configuring and launching. Campaign files, linked books and other sources remain at their own paths; include them in your normal backups.

## Host configuration and existing tools

From the skill root, a host can connect a prepared campaign without a native folder dialog:

```text
python workspace/companion_entry.py configure --home "/absolute/path/to/ludis-home" --campaign "/absolute/path/to/campaign" --material-root "/absolute/path/to/books"
python workspace/companion_entry.py launch --home "/absolute/path/to/ludis-home"
```

Replace the example paths with existing locations; the home is the companion's settings folder. Repeat `--material-root` for additional folders. Optional `--guide`, `--player-pack` and `--art-root` connect prepared scene aids, the player package and an art folder. Switching campaigns clears the prior campaign's guide, player package and material connections, so configure the ones intended for the new campaign together.

The companion reads the existing native v2 campaign format. Older campaign formats still use the documented migration tools. The [creative and campaign documentation](../DOCUMENTATION.md) and [support guide](../SUPPORT.md) retain the native CLI and export workflows, including their separate validation and approval steps. Opening the companion does not approve an export or publish material.
