# Design-system custody and governance

## Discover the system before extending it

A design system may exist in written guidance, tokens, components, assets, stories, tests, repeated implementation, or platform conventions. Inspect these sources in authority order:

1. explicit product, brand, platform, and accessibility decisions;
2. maintained design-system documentation and token definitions;
3. shared components, primitives, fixtures, stories, and tests;
4. representative shipped surfaces and computed or runtime-observed values;
5. repeated local implementation where no higher authority resolves the pattern.

Absence of a design-system file is not absence of a system. Conversely, repeated code is not automatically an approved rule. Label each reconstructed relation as declared, observed, inferred, or assumed, and scope it to the surfaces actually inspected.

## Keep a readable design companion

When agent-driven implementation needs a compact statement of settled visual intent, use [the independently authored DESIGN.md starter](../assets/DESIGN.md.template). Read [the source quarry](ui-source-quarry.md) for external examples and rights. Link canonical tokens, component code and decision status; explicitly load the companion in the current tool. Keep source fidelity and implementation readiness distinct.

## Preserve semantic relations

Create or revise a token only when it names a reusable decision. Prefer semantic roles tied to content, action, status, surface, elevation, space, type, shape, or motion over raw implementation aliases. Keep primitive values, semantic roles, component decisions, and instance exceptions distinct.

Define component anatomy, semantics, variants, states, content limits, input behavior, platform adaptation, and ownership together. A component is not standardized merely because it has the same border radius. Do not introduce a second token vocabulary, near-duplicate component, or mixed primitive system to make one screen convenient.

When reconstructing a system from an implementation, require converging evidence before promoting a product-wide rule. A useful minimum is a declared source plus observed use, or the same semantic treatment across multiple representative surfaces. Otherwise record a local observation or draft candidate, not canonical truth.

## Govern change at the narrowest correct level

Classify a proposed change:

| Change | Required handling |
| --- | --- |
| Instance repair | Fix locally and preserve the shared contract |
| Component repair | Update component, affected states, tests, examples, and consumers |
| Token or semantic-role change | Assess cross-surface impact, themes, contrast, migration, and ownership |
| New reusable pattern | Establish repeated need, semantics, variants, states, platform behavior, and adoption path |
| Exception | Record rationale, scope, owner, expiry or re-entry condition, and why the system cannot serve the task |

Compare the previous and proposed system when updating an established product. Preserve accepted decisions unless user authority or stronger current evidence replaces them. Do not normalize intentional character away merely because another library uses different defaults.

## Keep design and implementation joined

Link system decisions to the actual implementation surface: token path, component source, supported versions, stories or fixtures, tests, and consuming views. Validate the representation the target stack uses; a token document that cannot export or compile in the declared toolchain is not implementation-ready.

For vendor or registry components, use [component and implementation rails](component-and-implementation-rails.md). Treat a vendor's catalog as a supply of implementation candidates, never as product authority.

## Verify coherence and drift

Sample representative components, themes, states, densities, platforms, and content extremes. Check that semantics, visual relationships, accessibility behavior, motion, API usage, and implementation values agree with the declared system. Record both unintended drift and intentional exceptions.

Handoff must name the governing sources, exact changed relations, affected consumers, migration or rollback, tests, unresolved conflicts, owner, and evidence depth. Distinguish a documented draft, source-valid system change, package build, installed behavior, and production adoption.

## Preserve imports; resolve readiness separately

Import the declared token graph faithfully, including missing aliases. Keep token identities, source revision, expressions, set order, and theme membership intact. Derive resolved values separately; a successful import earns custody, while the target compiler and observed interface earn implementation readiness. Preview affected aliases and consumers before renaming a token.

Use `python scripts/token_graph.py <tokens.json> --output <new-result.json> --roundtrip <new-declarations.json>` from this skill root. It accepts nested `$value` declarations or the explicit envelope shown in `assets/token-handoff.example.json`; use `--theme dark` or repeated `--set` arguments for that envelope. Later selected sets override earlier declarations. The preserved document retains every theme/set, including inactive ones; the resolution report covers only the selected composition. Vendor-specific exports need an explicit mapping into this envelope, preserving the original file.

Missing references, cycles and embedded expressions survive in the original document and return `graph_status: not_ready` with exit 2. The tool never evaluates expressions, overwrites input or silently substitutes a fallback. `resolved` covers alias resolution only: validate target types and compile/render separately. The optional round-trip output preserves JSON values and ordering, not byte formatting. Check a primitive/semantic alias chain, two themes, a missing alias, a rename, and matching compiled CSS before handing off implementation-ready tokens.

When a design API has broad documentation, obtain an object/type overview, then the exact member needed. Keep intermediate object handles in the tool session and request a bounded result. A code-execution interface can mutate the design; its presence establishes no sandbox or read-only guarantee.

Provenance: independent design inspired by Penpot token import tests and progressive API documentation at `c52778d6f61327edfd3d9bbaa139b1e934ccb415` (MPL-2.0), inspected 2026-09-07. No Penpot implementation is bundled. https://github.com/penpot/penpot/tree/c52778d6f61327edfd3d9bbaa139b1e934ccb415/mcp
