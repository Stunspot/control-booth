# Run the complete synthetic example

This operator workflow implements the customer tutorial [Make your first connected archive](../docs/first-archive.md). It imports two timed fixtures, commits supplied complete Yammerknits, connects their concepts, and adds a question, comparison, and learning path.

## Before running commands

Use Python 3.10 or newer. Set the working directory to the **skill root**, the folder containing `SKILL.md` and `scripts`. For a portable package this is the extracted `archive-loom` folder; inside the native plugin it is `plugins/archive-loom/skills/archive-loom` relative to the extracted outer package.

Choose a new, disposable example vault outside the installed skill. Replace every `EXAMPLE_VAULT_PATH` in the commands with that same full path. If the chosen folder already contains a prior run, choose a new folder so the expected counts are meaningful. Do not use a customer research vault for this synthetic tutorial.

Import unchanged fixture bytes with the exact URLs shown. The `example.org` URLs are stable identifiers for invented local material; `import --url` records provenance and makes no network request. All files and interpretation packets are included in the package.

## 1. Create the vault and import the sources

```text
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" init
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" import assets/packets/work-in-progress.vtt --title "Finishing Work in a Small Editing Trial" --url "https://example.org/archive-loom/work-in-progress" --topic "work design" --origin user_supplied
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" import assets/packets/urgent-work.vtt --title "An Explicit Urgent Slot" --url "https://example.org/archive-loom/urgent-work" --topic "work design" --origin user_supplied
```

Each command returns JSON. Stop on a nonzero exit status and resolve its error before continuing. The source IDs should be `s-9fae05b0cd7ba047f81c6718` and `s-cb9fdccffd854cc1dc5c3783`. Their `sha256` fields should match [fixture-identities.json](../assets/packets/fixture-identities.json). Both sources are now transcribed and preserved, but have not yet been knitted.

If fixture bytes were changed by an editor or line-ending conversion, use the [fixture recovery procedure](../docs/troubleshooting.md#the-included-example-rejects-a-source-digest). Do not force an old packet onto changed evidence.

## 2. Inspect the task material and commit complete meshes

```text
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" task --source s-9fae05b0cd7ba047f81c6718
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" knit --source s-9fae05b0cd7ba047f81c6718 --input assets/packets/work-in-progress-knit.json
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" task --source s-cb9fdccffd854cc1dc5c3783
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" knit --source s-cb9fdccffd854cc1dc5c3783 --input assets/packets/urgent-work-knit.json
```

The `task` results expose the exact source, digest, and cues a model must use. Here the complete model-authored packets are already provided. Each successful `knit` saves a full mesh, three concepts, and three internal relationships. The source is now marked `knitted`.

The complete codefenced meshes are also supplied as readable `*-mesh.md` files beside the packets. The command validates and saves them; it does not reproduce their semantic interpretation algorithmically.

## 3. Connect sources and create useful work

```text
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" weave --input assets/packets/cross-source-weave.json
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" question --input assets/packets/living-question.json
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" compose --input assets/packets/comparison.json
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" compose --input assets/packets/worked-learning-path.json
```

The weave adds three cross-source bridges. The question marks the optimal-number requirement missing because neither fictional source contains empirical trial data. The original `learning-path.json` is retained unchanged as a historical draft example. The current `worked-learning-path.json` supplies explicit practice and mechanism-specific feedback. The comparison and current learning path preserve the distinction between an editing exception and an urgent incident, instead of treating the two rules as interchangeable.

## 4. Verify completion and export the explorer

```text
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" status
python scripts/loom.py --vault "EXAMPLE_VAULT_PATH" explore
```

In this new example vault, `status` should report:

| Field | Expected result |
|---|---|
| `counts.sources` | `2` |
| `counts.concepts` | `6` |
| `counts.relations` | `9` |
| `counts.questions` | `1` |
| `counts.artifacts` | `5` |
| `counts.annotations` | `0` |
| `stages.knitted` | `2` |
| `pending_source_ids` and `stale` | Empty arrays |

The five artifacts are two meshes, a cross-source weave, a comparison, and a learning path. These runtime counts do not include the explorer's additional displayed dependency links.

Open the `index.html` path returned by `explore`, keeping it with the surrounding vault. Follow the [customer tutorial](../docs/first-archive.md#2-read-what-was-preserved) to inspect a relationship, a coverage gap, and a learning path. If the host refuses the local page, use the returned Markdown artifacts and record the browser limitation instead of treating it as a failed import.

## Move from example mechanics to real work

For real inputs, obtain fresh `task` material, read the actual source, and author a new complete packet under the canonical method. The example IDs and synthetic statements are teaching material. Use the true locator of a different source; reusing an exact source or concept ID means retaining that same identity.

Runtime acceptance confirms structural completeness and reference binding. Semantic quality still depends on reading the source, explaining the relationship, and respecting what the material can establish.
