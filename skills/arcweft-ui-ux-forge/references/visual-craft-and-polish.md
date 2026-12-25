# Visual craft and polish

## Let the product own the visual world

Use this layer after product intent, platform, state, and visual direction are sufficiently settled. The product's supplied brand, established implementation, tokens, components, density, and content outrank generic taste. A craft pass may repair drift, clarify a weak relationship, or complete an unfinished surface; it may not smuggle in a redesign.

First classify the defect:

| Defect | Repair level |
| --- | --- |
| Missing reusable relation | Add or correct the narrowest token or system rule |
| Repeated one-off implementation | Move to the existing shared component or pattern |
| Conceptual mismatch | Revisit hierarchy, state, flow, or information architecture |
| Local inconsistency | Repair the affected implementation only |

Inspect representative neighboring surfaces before choosing a repair. Preserve coherent local identity even when no written design-system document exists. When the existing system creates task harm, accessibility failure, or material inefficiency, record the exception and its owner rather than silently forking it.

## Establish a craft floor on the built result

Judge rendered or platform-observed behavior when available, not intent alone. Inspect the complete bounded path together so that one polished corner cannot disguise a broken state elsewhere.

- **Hierarchy and rhythm:** primary task and current state read immediately; related content is grouped more tightly than unrelated content; spacing, alignment, density, and disclosure follow a legible rhythm.
- **Typography and content:** same-role type is consistent; measure, wrapping, localization expansion, numerals, zoom, text scaling, and font loading survive real content extremes.
- **Surfaces and depth:** borders communicate structure or state; elevation is coherent and does not double-declare itself through gratuitous borders, shadows, glow, or blur.
- **Shape and icons:** nested radii, icon family, stroke weight, optical alignment, imagery treatment, and affordance remain coherent with the local system.
- **States:** default, hover where applicable, focus, active, selected, disabled, loading, empty, error, success, permission, interruption, and recovery are visually distinguishable without relying on color or motion alone.
- **Platform-owned surfaces:** selection, caret, scroll behavior, system chrome, safe areas, virtual keyboard, pointer, controller, and focus treatment belong to the experience when the platform exposes them.
- **Copy:** controls name their action; status names the current condition; errors name both the problem and a recovery.

Treat fashionable motifs as proposals, not defaults. Cards, pills, gradients, glass, giant type, monochrome minimalism, bento grids, decorative data displays, or any other recognizable recipe must earn their place through the chosen direction and user consequence. Removing generic AI-shaped decoration is useful only when it strengthens the product's own character.

## Polish by consequence

Repair in this order:

1. blocked tasks, misleading state, data loss, exclusion, and inaccessible paths;
2. missing or incoherent states and recovery;
3. hierarchy, responsive or adaptive composition, and design-system drift;
4. visual and motion inconsistencies;
5. implementation and asset cleanup caused or exposed by the pass.

Do not use prettiness to flatten expert density, weaken scannability, hide provenance, or make routine work slower. Optical correction is legitimate when geometric alignment looks wrong, but preserve the reason and test it at the actual size and platform.

## Verify and report

Inspect representative sizes, themes, input modes, content extremes, and every relevant state. When motion exists, also use [motion and microinteraction judgment](motion-and-microinteraction.md). When the work changes shared relations, use [design-system custody and governance](design-system-custody-and-governance.md).

Report each defect with its location or surface, evidence, user consequence, repair level, disposition, and unverified boundary. A code inspection can establish declared values and states; only a render or target-runtime observation can establish appearance and behavior there. A clean automated scan cannot certify visual quality.
