# Runtime operations

Run commands from this skill's root or use the absolute path to its packaged `scripts/loom.py`. Select the Python interpreter available to the actual host (`python`, `python3` or an explicit interpreter path). Keep the vault path separate from the installation. `VAULT_PATH`, `SOURCE_ID` and `PACKET_PATH` below stand for values obtained from the user and command output; examples are not literal customer paths.

All commands follow:

```text
python scripts/loom.py --vault "VAULT_PATH" COMMAND
```

Command results use JSON. Inspect the result and exit status; `serve` remains running until stopped. Keep source content and JSON out of dynamically assembled shell code; pass literal paths and use structured serializers to prepare packets.

## Initialize, import and inspect

```text
python scripts/loom.py --vault "VAULT_PATH" init
python scripts/loom.py --vault "VAULT_PATH" import "SOURCE_FILE" --title "Source title" --url "SOURCE_URL" --topic "Useful topic" --origin user_supplied
python scripts/loom.py --vault "VAULT_PATH" catalog
python scripts/loom.py --vault "VAULT_PATH" search "search words"
python scripts/loom.py --vault "VAULT_PATH" status
python scripts/loom.py --vault "VAULT_PATH" task --source SOURCE_ID
```

`import` accepts a local path. Optional fields include repeated `--topic`, `--published-at DATE` and `--metadata JSON_FILE`; omit unknown metadata rather than inventing it. `--url` records provenance and does not download a file. Remote acquisition uses `plan`/`capture` from [acquisition.md](acquisition.md). Import sources with a stable true locator; changing a locator can create a different identity. Companion acquisition media/caption files share the returned source ID through recorded metadata.

A `task` without `--source` selects pending work. Read the response before writing a semantic packet: the current source ID, digest, cues, metadata and previous state are the binding evidence. Media-only sources need captions, local ASR or actually inspected visuals before spoken-content claims are possible.

## Persist model work

```text
python scripts/loom.py --vault "VAULT_PATH" knit --source SOURCE_ID --input "PACKET_PATH"
python scripts/loom.py --vault "VAULT_PATH" weave --input "PACKET_PATH"
python scripts/loom.py --vault "VAULT_PATH" question --input "PACKET_PATH"
python scripts/loom.py --vault "VAULT_PATH" compose --input "PACKET_PATH"
python scripts/loom.py --vault "VAULT_PATH" annotate --target TARGET_ID --text "Owner's exact annotation"
```

For longer annotation text, use `annotate --target TARGET_ID --input TEXT_FILE` instead. Read [packets.md](packets.md) for shapes and [semantic-work.md](semantic-work.md) for full knitting. The model authors these packets; commands validate and save them. A failed source hash requires re-reading the source and adapting the interpretation before preparing a newly bound packet.

Use the engine's returned record and artifact paths. Preserve its versioned writes; do not edit `.archive-loom` JSON manually to fake a missing command. When a question needs revision, supply a supported identity only if the actual command contract accepts it; otherwise save a named revision with an explicit relation in the body and preserve the earlier record.

## Open the local library or export a snapshot

For watching, playlists, saved views, and progress saved with the vault:

```text
python scripts/loom.py --vault "VAULT_PATH" serve --port 8791
```

For installed Windows use, run scripts/loom_entry.py setup --vault VAULT_PATH --destination NEW_LAUNCH_FOLDER once, then open the resulting Archive Loom shortcut. It opens only after readiness and checks archive/build identity before reusing a service. The Exit Archive Loom button saves playback and closes this library. With all tabs gone, its service closes after a 90-second grace; a briefly disconnected tab may take up to 180 seconds to expire. Chat-side acquisition processes have their own custody and are not stopped by closing the viewer. Direct serve also returns the actual loopback URL. If launching it as a background Windows process, keep its window hidden and retain enough process/output information to reopen or stop it. The service binds to the local computer; it is not remote hosting. Check the returned address rather than assuming another process on that port serves this vault. If the requested port is occupied, the service selects a free loopback port and reports it. Stop the process with Ctrl+C when it runs in a terminal.

The library saves its mutable state in the vault, separate from generated snapshots. Browser requests to save library data are checked by the local service. Use the supported interface rather than writing its JSON behind an active server. The browser does not call an AI or initiate capture, transcription, or semantic interpretation.

For an offline HTML snapshot:

```text
python scripts/loom.py --vault "VAULT_PATH" explore
```

The command returns the generated `index.html` path. Keep its scripts, styles, and surrounding vault together. This page reads the supplied snapshot; playlist, view, and progress changes use browser storage when available, with explicit library export/import for transfer. It cannot write those changes back to the vault by opening the HTML file alone. Local browser policies can restrict file/media access.

Read [exploration.md](exploration.md) for playback, playlists, idea views, and research-basket handoff. After new source/mesh/composition work, the live library offers Refresh archive. Refresh retains active playback and its time; it can be deferred while watching. Re-export an offline snapshot when its underlying work changes.

The media operations are `doctor`, `plan`, `capture`, `recover-plan`, `transcribe`, `frames` and `clip`; detailed scopes and options are in [acquisition.md](acquisition.md). A missing optional tool does not disable ordinary text imports, semantic packet work or the local library. Inspect `--help` when the running package reports an argument mismatch; use the installed engine's actual contract rather than inventing a flag.
