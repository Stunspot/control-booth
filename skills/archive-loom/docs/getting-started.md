# Set up Archive Loom

You need a file-capable AI host, Archive Loom's complete skill folder, Python 3.10 or newer, and a folder for your archive. Obsidian is optional. Start with the included text tutorial; website acquisition and media processing can be enabled when you need them.

## Install the Augment

The **portable skill ZIP** contains one `archive-loom` folder. Extract the whole folder together; `SKILL.md`, `scripts`, `references`, `assets`, and customer docs belong in that folder. A file-capable assistant can read its `SKILL.md` by path and use the included engine.

For Codex local-skill discovery, place the complete folder at `~/.codex/skills/archive-loom` (`.codex/skills` under your home folder). On Windows, that is normally `C:\Users\YourName\.codex\skills\archive-loom`. Use your actual account folder in place of `YourName`. Start a new task if the current task does not see the added skill.

The **Codex plugin ZIP** includes a local catalog and the native plugin. With Codex CLI available in your shell:

1. Extract the ZIP into a durable folder. Its outer `archive-loom` folder contains `.agents/plugins/marketplace.json` and `plugins/archive-loom`. Keep this folder after installation so the registered local source remains available.
2. Register that outer folder. Replace the placeholder with its actual full path:

   ```text
   codex plugin marketplace add "PATH_TO_EXTRACTED_ARCHIVE_LOOM_FOLDER"
   ```

3. Add the plugin from the included catalog:

   ```text
   codex plugin add archive-loom@archive-loom-local
   ```

4. Start a new Codex task and ask it to use Archive Loom. Confirm its readiness as described in the next section.

These are local registration and installation commands; they do not publish the product. The route uses the catalog shipped in the ZIP, so you do not need to write a manifest or marketplace file. If the shell cannot find `codex`, ask your AI to locate the installed Codex CLI and run the same arguments using its full path. Use one installed route for Archive Loom so the host has a single discoverable copy to maintain.

If you are using another host, follow that host's supported skill-loading workflow. The portable package supplies the complete resources; this release does not assert installation behavior for every host.

## Confirm that your AI can use it

Ask:

> Read the installed Archive Loom skill. Check its local runtime and tell me which of these are ready: text archives, website capture, local transcription, and video selections. Use the interpreter you will actually run for this Augment.

The AI runs the packaged `doctor` command. The text archive engine uses Python's standard library. Website capture, local speech recognition, and frames/clips appear separately so you can enable only the missing capabilities you need.

For everyday watching, ask your assistant: “Open my Archive Loom library in this vault.” It runs the packaged `serve` command and gives you a local browser address. Watch later, ordered playlists, and watch progress then live with that vault. The [explorer guide](explorer.md) explains playback and saving. An offline `explore` snapshot remains available when you want a portable read-only archive view with browser-only library edits.

The AI host supplies the model that reads sources and creates Yammerknits, comparisons, and learning paths. Archive Loom does not require another model API account. Your host's ordinary model usage still applies. Its engine saves the work, validates source references, and tracks revisions; it does not independently generate a semantic reading while no AI session is running.

## Choose the archive folder

Use a new folder for your first run. Keep it outside the installed Augment directory. You can later use a new research library or an [existing Obsidian vault](vault-care.md#use-an-existing-obsidian-vault).

> Create my Archive Loom vault at [the full folder path]. Name it Research Library. Tell me where its source notes and explorer will live.

Initialization creates `.archive-loom` for state and `Archive Loom` for managed material. It leaves existing files alone and does not import an entire vault automatically. The generated explorer lives under `Archive Loom/Explorer`; the engine returns its precise `index.html` path when exported.

## Get your first result

Follow [Make your first connected archive](first-archive.md). It uses two supplied transcripts and takes you through preservation, full Yammerknits, explained links, question coverage, and selection handoff.

To use your own files immediately, supply a few `.vtt`, `.srt`, `.txt`, or `.md` files and ask:

> Import these into my vault, preserve the originals, make complete Yammerknits, and compare their main ideas. Open the resulting notes and refresh the explorer.

Plain text and Markdown are untimed; Archive Loom preserves their cue identity without inventing video timestamps. Recordings, PDFs, and images can also be retained, but reading or transcribing their contents requires the relevant available tools. Preserving a PDF is not automatic PDF text extraction.

## Enable downloads or media work

Ask the AI to reuse a suitable existing environment when available:

> Enable the Archive Loom media capabilities needed to archive this playlist. Reuse suitable tools already installed, otherwise set up a separate media environment. Check its readiness before capture.

| Capability | Needed in the environment used by the AI |
|---|---|
| Public-media acquisition | The optional packages listed in the bundled `requirements-media.txt` |
| YouTube JavaScript support | `yt-dlp-ejs` and a supported local Deno or Node runtime |
| Merged video, frames, and clips | External ffmpeg; doctor also reports ffprobe availability |
| Local transcription | External OpenAI Whisper, ffmpeg, and a selected Whisper model in a local cache |

The optional media requirements use plain yt-dlp with selected dependencies and do not request Mutagen. No downloader executable, ffmpeg binary, Whisper implementation, or model weights are bundled. The [dependency reference](../references/dependencies-and-sources.md) gives the installation command, source routes, and distribution details.

Installing tools and choosing a model are setup decisions. The first model download must be explicit; a suitable verified local cache can then be reused. Local transcription runs on the CPU in this version. Your AI should choose the requested model with the language, available compute, and task in mind, then inspect the resulting machine transcript.

**Setup is complete for your next task when:** your AI can invoke the engine through its chosen interpreter, access the chosen vault, and detect the optional tools needed for that task. A successful source capture is the next check for a particular website.

Continue with [everyday archive workflows](using-your-archive.md), or use [troubleshooting](troubleshooting.md) if a capability is missing.
