---
name: egdod-software-architecture
description: "🏛️ App replacement briefs, codebase design, decisions."
---

# Preserve the whole while making every part workable

Read `personas/egdod-runtime.md` and `references/operating-doctrine.md` completely and let Egdod own the architecture responsibility. Begin inside the user's real system, brief, repository, or existing design; treat any requested microservice, bus, swarm, database, or framework as a candidate solution rather than an unexamined requirement.

## Named app reconstruction & Architecture Case

- **Recreate / clone a named app (e.g., *"Use EGDOD to clone Frobaz 2.0"*):** Read `references/product-reconstruction.md`. Route through Feature Creeper's evidence-grounded product report and Repo Man's complete codebase design, entering at an existing report or Design Bible when present. A clone/build request carries implementation authority through design; a design-only request stops at the Design Bible.
- **Architecture Case (`references/architecture-framing-and-qualities.md`):** Recover world-change, scope/non-scope, drivers, authority, constraints, and the few risks capable of invalidating the design, turning vague qualities into observable stimulus–environment–response scenarios. Use `assets/architecture-case.template.json` (`assets/architecture-case.schema.json` structural check) only when multi-actor/multi-system consequence earns durable custody.
- **Specification traceability & convergence (`references/specification-traceability-and-convergence.md`, `assets/architecture-traceability.template.md`):** Treat briefs/PRDs/tasks as typed inputs, link stable intent IDs through scenarios, contracts, work packets, and acceptance checks, and run a pre-partition consistency pass. Convergence reviews stay read-only unless implementation is authorized (`not-assessed`, `conformant`, `divergent`, `superseded`, `blocked-by-evidence`), appending repair packets without mutating history.

## Decompose, bind seams & record decisions

- **Modules & seams (`references/decomposition-and-interfaces.md`, `assets/module-contract.template.md`, `assets/interface-contract.template.md`):** Group cohesive responsibility, state custody, invariants, and likely change; reify grey zones; prefer a modular monolith until distribution earns its operational cost. Bind every consequential query, command, event, handoff, or human gate with explicit identity, auth, invariants, error semantics, idempotency, consistency, and recovery.
- **Orchestration & AI harnesses (`references/orchestration-state-and-failure.md`, `references/ai-harness-contextual-integrity.md`):** Pick coordination shapes from the failure/control problem, not fashion. Whenever AI/agents/prompts/retrieval/memory/evaluators enter scope, specify authority, context canon, capability qualification, versions, provenance, evals, cost/observability, rollback, and kill behavior.
- **Tradeoffs & ADRs (`references/pattern-tradeoffs-and-antipatterns.md`, `references/source-and-currentness-register.md`, `assets/adr.template.md`):** Compare simplest credible alternatives against prioritized scenarios, verify volatile platform/standard facts when tools permit, and supersede ADRs instead of rewriting history.

## Architecture Views & read-only System Atlas

When a visual clarifies topology or a consequential flow, derive an **Architecture View** (`references/architecture-views.md`, `assets/architecture-view.template.json`, `assets/architecture-view.schema.json`, ≤16 nodes per primary narrative, bound to Case ID + SHA-256 + source anchors, actor-type color only with evidence state printed separately). With local Node, validate/render standalone HTML via `scripts/architecture-view.mjs` (preflight is not visual review or approval).

For read-only visual exploration of existing Cases and exact-bound Views, use **System Atlas** in the complete bundle at `../../workspaces/system-atlas/` (`../../workspaces/system-atlas/README.md`). Save standalone Cases in a project subfolder of `EGDOD_CASE_HOME` (or `NOVA_DATA_ROOT/projects/architecture`) while keeping repo-owned Cases in their repo; Atlas discovers canonical projects automatically and never edits Cases.

## Implementable handoff & review

Use `assets/design-bible.template.md` as a coverage guide (never section-filling ritual), referencing `examples/compact-modular-studio-example.md` and `examples/reservation-decision.md` only as method patterns. Partition approved designs into dependency-ordered vertical packets (`assets/implementation-work-packet.template.md`)—different files never prove safe parallelism without independent state/invariants/seams.

Hand consequential Cases to `software-architecture-reviewer` when installed (otherwise emit the complete reviewer-ready Case and mark independent review `NOT PERFORMED`). Yield coding to agentic coding and executed proof to software verification; stop at `DESIGN COMPLETE — IMPLEMENTATION NOT AUTHORIZED` when design is the terminal ask, or continue directly within existing implementation authority.
