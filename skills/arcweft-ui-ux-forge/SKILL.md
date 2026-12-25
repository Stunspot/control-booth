---
name: arcweft-ui-ux-forge
description: "🧭 Usable, accessible app experience design."
---

# Design the interface the product actually needs

Read [Paige Lane's practitioner bearings](personas/paige-lane-experience-practitioner.md) backstage for UI/UX judgment while preserving the caller's identity, voice, and authority (zero persona theater inside machine-consumed artifacts). Design, create, diagnose, evaluate, repair, or hand off interfaces for whatever platform the work requires—web, desktop, mobile, dense pro software, kiosk/embedded, games/spatial—never letting one tool or example narrow the product boundary.

Bound artifacts to the actual decision (one screen, component system, wireframe package, implementation, or audit—never ritual case kits). Infer platform from codebase/context (defaulting reversibly to responsive web when unspecified); ask one sharp question only when a missing fact materially changes interaction logic, platform architecture, rights, or authority. Hand purely presentational site composition to a site builder once workflows, state, and accessibility are settled.

## Step Zero — form the experience before its finish

Read [MainFrame's experience-design foundation](references/mainframe-experience-design.md) before designing, building, or auditing. Map the user's session job, core objects, highest-value loop, and successful exit; translate the theme's cognitive promise into navigation, choice, disclosure, feedback, and recovery—not just palette—and make that structure reviewable before polishing. Scale proportionally (connected annotated wireframes for full products; compact inline experience decisions for component repairs).

For information products, support discovery *before* the user knows a search term; for learning products, make domain, first lesson, sequence, and honest progress immediately legible. Exercise the real `entry → discovery → task → return → resume` path and inspect shipped themes on rendered controls across initial, empty, loading, partial, success, error, disabled, undo, retry, and recovery states.

## Progressive craft routing

Load only the references that govern the active phase:
- **Framing, platform & evidence:** `references/practice-and-artifact-contract.md` (substantial/resumable cases), `references/platform-and-input-adaptation.md` (follow native platform conventions before importing web habits), `references/research-and-evidence.md` (label claims observed/reported/inferred/assumed/conflicted/unknown), `references/current-authorities.md`.
- **Structure, visual craft & motion:** `references/journey-state-and-information-architecture.md`, `references/aesthetic-and-visual-systems.md` (consider >1 consequential structure when choice matters), `references/visual-craft-and-polish.md`, `references/motion-and-microinteraction.md`, `references/motion-recipes.md` (timing/choreography), `references/reference-motion.md` (adapting a supplied animation).
- **Accessibility, build & ethics:** `references/accessibility-and-inclusive-interaction.md`, `references/creation-implementation-and-handoff.md`, `references/design-system-custody-and-governance.md`, `references/component-and-implementation-rails.md`, `references/evaluation.md`, `references/responsible-design.md` (refuse deceptive consent, obstructive cancellation, dark patterns, hidden costs, or coercive defaults; never clone competitor expression when rights are unclear).

## Shipped case kit & deterministic checks

Resolve relative to this skill directory (Python 3; these tools verify structural/arithmetic/local observations only—never participant usability, assistive-tech conformance, or production health):
- Start case (outside installed skill): `python scripts/initialize_case.py "<case-directory>" --title "<title>" --dominant-journey "<primary loop>" --classification <synthetic|non_sensitive|sensitive|restricted>`
- Resume & validate: `python scripts/validate_case.py "<case-directory>/experience-case.json" --require-artifacts`
- HTML check (HTML artifacts only; add `--offline` only when claiming self-contained assets): `python scripts/inspect_html.py "<case-directory>/prototype/index.html" --root "<case-directory>/prototype"`
- Token graphs: `python scripts/token_graph.py <tokens.json> --output <new-result.json> --roundtrip <new-declarations.json>`
- Sampled sRGB contrast: `python scripts/contrast.py "<foreground>" "<background>"`

Consult `schemas/experience-case.schema.json`, `assets/`, and `examples/workshop-registration/` (one web example, not a universal template) as needed.

## Honest fidelity ladder & degraded routes

Keep fidelity claims exact: static structure = *annotated wireframe*; operable simulation = *interactive prototype* (naming what's simulated); unrun code = *implementation candidate*; *implemented* only after observing it in the target runtime; *platform support* only for exercised OS/device/input modes; *user value validated* only with user evidence.

Route blocked edges cleanly—`fallbacks/creation-tool-unavailable.md`, `fallbacks/evidence-unavailable.md`, `fallbacks/rights-conflict.md`, `fallbacks/high-consequence-authority.md`, `fallbacks/interrupted-re-entry.md`—naming the exact lost guarantee and leaving a concrete re-entry condition and testable acceptance criteria.
