# Update Archive Loom 0.6.3 safely

This maintenance repair makes the optional media setup reproducible and checks the selected Deno runtime against yt-dlp's supported minimum. It preserves the existing archive, player, playlists and notes.

Update the existing complete skill or plugin route from this package and retain a recoverable prior copy. Keep the same external vault. Replacing plugin files does not update a separately installed media environment.

Before the next remote capture, use the Python environment that runs Archive Loom. From its installed skill folder, run:

```text
python -m pip install --require-hashes --only-binary=:all: -r requirements-media.txt
python scripts/loom.py --vault "PATH_TO_EXISTING_VAULT" doctor
```

The dependency file pins the complete selected Python closure and verifies downloaded artifacts. A missing compatible wheel stops setup. The doctor's `runtime_safety.safe` must be true before remote capture. It checks the decoder and selected JavaScript runtime; it does not certify every installed package or guarantee that a particular site's extractor works.

Deno must identify itself as version 2.3.0 or newer. The existing Node decoder check still applies when Node is selected. If a check fails, follow references/dependencies-and-sources.md to repair that environment. Keep using saved media, supplied-file imports and notes while remote capture is unavailable. No vault reset or new archive is needed.
