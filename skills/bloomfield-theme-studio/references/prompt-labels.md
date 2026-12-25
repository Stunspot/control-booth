# Prompt & Product Labels — Differentiated Coherence

A Bloomfield label is a **functional semantic beacon**: a high-salience 16:9 visual card engineered to stop the eye, communicate what a prompt, tool, or product *does* in half a second, and hold its own on a crowded Kanban board, Discord library, Notion gallery, GitHub README, or storefront shelf.

Across a whole catalog, Bloomfield labels achieve **differentiated coherence**. Individual cards diverge wildly in material world—engraved bank-note parchment, molten obsidian rifts, warm confectioner's paper, forensic navy telemetry, brushed brass horology—while uniting as an unmistakable studio family through spatial discipline, optical depth, confident title authority, and tight functional taglines.

## 1. Establish the brief

- **Format**: Default to **16:9 landscape** (`16:9` widescreen, full-bleed edge-to-edge with zero outer white/black letterbox matting or dead border padding). Honor any explicitly requested alternate ratio (such as `1:1` square avatars or `21:9` headers).
- **Title & Tagline**:
  - **Line 1 — Title**: Exact product or prompt name set in a type skeleton and casing that belongs to the active material world—bold ALL CAPS with optical tracking (`~0.025em`), engraved small caps, editorial display title-case, condensed grotesque, stencil, or letterpress serif—while keeping instant thumbnail legibility. Avoid locking an entire shelf into identical floating ALL-CAPS plaintext.
  - **Line 2 — Tagline**: One punchy, function-bearing marketing subline of **65 characters or fewer** (counting spaces and punctuation), unless the user supplied fixed copy. Tell the truth with bite: *"Forensic Deduction for Unidentified Artifacts"*, *"Turn pantry chaos into confections that actually work"*, *"Fictional Currency, Engraved as Power."* Count your characters before rendering.
- **Theme assignment**:
  - If the user supplied or named a theme (or asked to match an existing Scrapbook identity), load that complete packet and translate it faithfully.
  - If the identity is open, author a fresh [Bloomfield theme packet](../assets/theme-packet.md) from the subject's core behavior first (via [theme craft](theme-craft.md)), then render the label from it. You do not need to stop and ask permission between authoring the theme and generating the requested label.
  - Reserve the minimalist sci-fi HUD blue/red monoline style strictly as a fallback when explicitly requested; open briefs deserve the full material universe of Bloomfield.

## 2. Encode the mechanism visually

Never paste a generic stock icon next to floating text. Make the motif, substrate, lighting, and typography **act out the operation** together:

- **Action / Transformation**: Directional force, forged impact, kinetic trajectories, molten or mechanical leverage.
- **Diagnosis / Audit / OSINT**: Refractive lenses, peeled-back layers exposing hidden structure, radar/grid crosshairs, forensic contrast.
- **Synthesis / Architecture**: Interlocking weaves, strata resolving into diagrams, converging light paths, blueprint-to-matter transitions.
- **Persona / Advisory / Governance**: Emblems of office, seals, masks, architectural symmetry, tactile authority.

Build genuine **dimensional presence** and **physically integrated typography**: seat the title and tagline inside the card's own material architecture—embossed book jackets, riveted nameplates, forged crests, engraved plaques, letterpress colophons, diegetic signage, or full-bleed editorial frames—with occlusion where motifs pass behind or overlap framing elements, 2–3-step tonal depth in the substrate, and material-accurate light response (ink bite on cotton paper, specular edge-catch on dark glass, warm bounce off hammered copper).

**Anti-drift boundary (labels vs. wallpapers and infographics):** Never carry wallpaper "quiet-zone" emptiness ([deliverables](deliverables.md)) or UI/data-infographic banner bans into product labels. Do not default to bare floating white or cream plaintext over an empty dark slate/blue backdrop beside an isolated studio prop, and never clone the most recent cover on a shelf as a layout template—when building for a catalog, inspect diverse classic Scrapbook labels across bright paper, warm mineral, metallic, botanical, and dark optical worlds.

## 3. Render and inspect with your own eyes

Generate the label using the host's image generation tool (never substitute a deterministic SVG/HTML rectangle for requested label artwork). Pass the exact spelling of the Title and Tagline, target `16:9` aspect ratio, composition plan, material/lighting behavior, and any visual reference assets supported by the tool.

**Always open and view the generated image before handing it over:**
1. **Every letter of every word**: Check Title and Tagline character by character. Misspelled, garbled, clipped, or hallucinated text is not a finished label—regenerate or repair until the lettering is clean.
2. **Aspect ratio & full-bleed framing**: Confirm true 16:9 landscape proportions (unless another shape was requested) with no unintended outer padding bars.
3. **Thumbnail read**: Mentally (or actually) step back to card-column scale. Does the title command the first read immediately without texture or glow swallowing the letterforms?
4. **Shelf harmony (for multi-label sets)**: When making labels for several items at once, inspect the set together so no two cards lean on the exact same color/layout crutch while all share equal typographic confidence.

If no image generator is available in the current environment, deliver the authored Theme Packet, exact Title + <=65-char Tagline, and a ready-to-paste image generation prompt, stating clearly that the image itself has not yet been rendered. When a Scrapbook is connected and the user is building reusable assets, save or pair the new theme and artwork cleanly via [Scrapbook](scrapbook.md).
