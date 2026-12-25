# Gridmason Build Folio

Gridmason turns an approved Build Spec into a spatial guide for the next placement step: see the whole shape, choose a layer, inspect an exact cell, and gather the planned blocks for that layer. It uses the canonical Build Spec for all placements and never reads a Minecraft world.

## Open a prepared build

A compiled Build Pack is the primary companion artifact. Open its `build-pack.html` directly for a self-contained view that works offline. The pack already contains the exact compiled placements.

The starter `Open Gridmason.html` shows a clearly marked illustrative well. Choose **Open a prepared build** to select a compiled Build Pack HTML or an approved Build Spec JSON. The HTML chooser reads the embedded data without running the selected file. A JSON import receives bounded viewer checks; use the native compiler to validate, compile, or verify a formal Build Spec. The viewer does not provide a JSON editor or create formal placements. The last prepared build selected from a page is kept as a browser-local snapshot keyed to that exact HTML entrypoint and its embedded build identity. Reopening the same starter resumes the selected build; opening a different compiled pack starts from that pack’s own embedded placements. Selecting a different file while viewing a compiled pack is saved only for that pack’s page. These snapshots never change the original HTML or JSON file.

## Follow the shape

The whole-build axonometric diagram is drawn from the selected plan's actual placements. Its orange outline marks the selected Y layer; it is a diagram, not a Minecraft render. The layer stack and exact placement grid show the next unmarked slice, local coordinates, world coordinates, block IDs, and state maps. Select a cell to pin its exact details. Turn the view or resize it without changing canonical coordinates or states. Diagonal marks show blocks on the layer below where this slice is empty; they are alignment aids, never placements or removal instructions.

The materials view gives exact palette counts for this layer and for layers you have not marked done. It does not ask for hand-entered stock, call missing stock zero, claim a shortage, or read game inventory. Use an assistant-supported, sourced inventory or budget artifact when one is available. Marking a layer done is a preparation note only, never evidence that it was placed in Minecraft.

## Resume and transfer

Gridmason stores the selected layer, selected cell, view rotation and zoom, layer-below setting, layer preparation marks, and chosen appearance in browser-local storage keyed to the exact Build Spec content. Returning to the same pack resumes that view. A newly compiled pack has its own identity; load it explicitly with **Open a prepared build**. Browser storage may be unavailable, cleared, or scoped differently by the browser. When it cannot save a selected build, Gridmason says so and asks you to reopen the pack. Use **Layer notes → Export layer preparation** to keep preparation marks or transfer them. Restore accepts a matching export for the exact source. Older preparation exports remain readable, with their extra legacy fields preserved but ignored by the current materials view.

The three appearances organize the same data: **Obsidian Array**, **Mason's Hearth**, and **Pocket Biome**. Appearance and view are local browser preferences; neither changes placement truth. The compiled folio embeds its authored atmosphere plates and runs without a network connection.

## Boundaries

Gridmason makes no Minecraft connection, world readback, native schematic output, game render, block paste, mechanics simulation, or in-world verification. The native compiler statically validates the formal Build Spec and deterministically compiles its outputs; that does not test block availability or compatibility in a game. Current game-specific claims still need current evidence or a player test.

## Optional local shortcut

From an installed skill folder, run `python -B workspace/create_entry.py --directory "<existing destination directory>" --platform windows` (or `--platform mac`). The Windows shortcut targets `workspace/Open Gridmason.html` and opens it with the current default browser. The macOS app runs `/usr/bin/open` on the same portable HTML. The helper refuses to replace an existing entry. Keep the skill folder in place; if it moves, recreate the entry. A compiled pack remains self-contained.
