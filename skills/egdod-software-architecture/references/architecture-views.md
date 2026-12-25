# Architecture Views: derived, legible decision surfaces

An Architecture View is a compact visual explanation derived from an Architecture Case. It supports a named reader and decision; it is not the Case, runtime topology, deployment evidence, or an approval mechanism. The Case remains canonical.

Render one when a reader needs to orient, compare a consequential flow, review an authority or state boundary, or see a proposed topology without reading the whole Case first. Do not render one merely because boxes are available. If the architecture is too incomplete to name responsibilities, contracts, ownership, and evidence state, return to the Case.

Start from the Case artifact and compute its SHA-256. Each view has a stable ID, title, audience, decision, concerns, Case ID/digest/artifact, scoped nodes, semantic edges, and optional authority/trust/ownership/state boundaries. Every node and edge needs source anchors. Produce either a topology view for responsibility and ownership, or an interaction view for one consequential handoff. Keep one primary narrative to sixteen nodes or fewer.

Use the architecture-view template and schema as the authoring contract. The template is intentionally invalid until its placeholder source identity is replaced.

The contained renderer is zero-dependency and produces one standalone local HTML file. It uses deterministic rank/lane placement, orthogonal routes, role-color semantics, printed evidence state, a theme toggle, and an Architecture Passport. It makes no network call and emits structured diagnostics rather than guessing a repair.

    node scripts/architecture-view.mjs validate path/to/view.json
    node scripts/architecture-view.mjs render path/to/view.json path/to/view.html
    node scripts/architecture-view.mjs visual-check path/to/view.json

Validate checks v1 shape, declared source identity, anchor syntax and safe layout inputs. Shape-only validation reports `not-checked-shape-only`; it has not read the Case. Add `--case path/to/case.json` to validate, render or visual-check to verify exact SHA-256 bytes, Case identity and anchor resolution. This binds artifacts, not semantic truth. Missing interface kinds appear as `unspecified` with inferred evidence; subscription is supported. A responsibility-owner association alone is not proof of approval authority. Input and output paths must be distinct regular paths; the renderer refuses linked paths and aliases and writes the HTML atomically. Visual-check is a geometry preflight only; it does not claim that a person inspected the rendering. A renderer pass is not semantic completeness, implementation, runtime behavior, owner acceptance, or release evidence.

Role color answers what kind of actor this is: human, software module, agent, tool, canonical state, or external system. The printed evidence state answers what is actually supported: documented, observed, inferred, proposed, decided, implemented, or verified. Never use a prosperous palette to imply stronger evidence. Boundaries represent authority, trust, ownership, or state, not decorative groups.
