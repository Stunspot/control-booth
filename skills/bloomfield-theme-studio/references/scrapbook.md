# Scrapbook — Visual Exploration, One-Step Saves & Portable Custody

Scrapbook is the user's personal visual identity library, stored in an ordinary folder **outside** the installed skill directory so updating Bloomfield never overwrites their collection. Every installation includes a curated starter vault (181 themes, paired backgrounds, showcase labels, and an offline `Gallery.html` browser) that can seed a new Scrapbook in one command.

## 1. Visual-first browsing and inspiration

Whenever the user asks to browse their themes, look for inspiration, or compare saved styles, **look at the actual artwork first**:

- Point the user to **`Gallery.html`** inside their Scrapbook folder for instant visual browsing in any browser (searchable across themes, labels, and backgrounds with color swatches and one-click packet copy), and inspect relevant `.webp`/`.png` images directly with your image-viewing tool before relying on text descriptions.
- Let composition, material, lighting, typography, and texture establish what a theme actually looks and feels like; read the full Markdown theme block afterward for exact hex codes, font voices, and consistent prompting metadata.
- Keep visible observations distinct from written intentions. If a saved theme has no image (`no_image_supplied`), state plainly that it is text-only rather than guessing how it looks.

## 2. Automatic library connection & setup (`init`)

`scripts/scrapbook.py` uses Python 3.10+ (standard library only) and resolves the active Scrapbook automatically in this order:
1. Explicit `--library "<path>"` flag
2. `BLOOMFIELD_SCRAPBOOK_HOME` (or `NOVA_SCRAPBOOK_HOME`) environment variable
3. `.scrapbook-path` inside the installed skill folder (written automatically when `init` runs)

To set up a user's Scrapbook during onboarding—copying the bundled starter vault non-destructively, generating `Gallery.html`, and remembering the folder path for future sessions—run from the installed `skills/bloomfield-theme-studio` directory:

```text
python scripts/scrapbook.py init "<USER_SCRAPBOOK_FOLDER>" --seed "<EXTRACTED_PACKAGE>/Scrapbook"
```

Add `--empty` if the user specifically prefers starting with a blank Scrapbook instead of the starter vault. Re-running `init` on an existing Scrapbook is safe: it never overwrites existing collections or user edits, and refreshes `Gallery.html`.

## 3. Finding and opening themes (`list`, `search`, `show`)

Once initialized, `--library` is optional because `.scrapbook-path` remembers the connected folder:

```text
python scripts/scrapbook.py list --limit 24
python scripts/scrapbook.py search "volcanic stone"
python scripts/scrapbook.py search "copperplate" --kind media
python scripts/scrapbook.py show "Basalt Circuit"
```

- `list` paginates standalone theme packets (`next_offset` continues; `null` marks the end). Filter with `--scope` or `--state`.
- `search` ranks lexical matches across theme packets, notes, captures, and media filenames (`--kind theme|note|media|capture`). If a narrow query misses, broaden the terms or scan `list`.
- `show` verifies SHA-256 integrity on managed revisions and returns the complete Markdown packet alongside exact declared asset paths (`assets/background.webp`, `assets/label.webp`, etc.). Open those returned image paths with your file/image viewer to inspect the actual visuals.

## 4. Saving and updating themes (`save` & `sync-theme`)

Whenever you create or revise a reusable theme on a host with a connected Scrapbook, save the Markdown packet and its generated images (kept in a working folder outside `Collections/` first):

```text
python scripts/scrapbook.py save --source "<WORKING_THEME.md>" --asset "<BACKGROUND.webp>" --asset "<LABEL.webp>" --note "Initial studio identity"
```

- **`save`** automatically reads the `# THEME - [NAME]` header from your Markdown file, reuses the theme's existing collection and scope when updating an established identity (or places new themes cleanly under `Studio`), appends an immutable verified revision without erasing history, and refreshes `Gallery.html` automatically.
- For explicit low-level control over collection folder name, scope, and disposition (`working`, `retained`, `owner-approved`, `implemented`, `rejected`), `sync-theme` remains available:

```text
python scripts/scrapbook.py sync-theme --source "<WORKING_THEME.md>" --collection "Brand - Copper Horizon" --theme "Copper Horizon" --scope "Brand" --asset "<BACKGROUND.webp>" --state working --note "Refined highlight contrast"
```

Note: `owner-approved`, `implemented`, and `rejected` require a real `--evidence` reference string; never infer owner approval merely because an image rendered cleanly.

## 5. Refreshing the gallery, capturing one-offs & exporting

- **Rebuild the offline visual browser anytime**:
  ```text
  python scripts/scrapbook.py gallery
  ```
- **Capture a one-off reference or application snapshot** without creating a managed theme identity:
  ```text
  python scripts/scrapbook.py capture --source "<SOURCE_FILE_OR_DIR>" --collection "App skin study 01" --kind application --theme "Basalt Circuit" --note "Desktop dashboard adaptation"
  ```
- **Export a portable theme bundle**: Run `show "<Theme Name>"`, copy the directory at `packet.revision_root` (`source/` + `assets/`) into a clean export folder alongside the `show` JSON output, and verify every copied file matches `packet.files`. If a save or read ever reports an interrupted lock or hash mismatch, follow [recovery](recovery.md).
