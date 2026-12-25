# Decomposition and Interface Integrity

Decompose a system so that change stays local, ownership stays intelligible, and integration does not require access to another component’s private memory. A boundary is earned by a coherent responsibility, vocabulary, state authority, change pattern, trust boundary, or operational need—not by a preference for smaller boxes.

## Find the module boundary

Begin with workflows, domain language, invariants, decisions, data lifecycle, and likely change. Group work when it protects one coherent capability; separate it when different owners, policies, rates of change, risks, or failure modes would otherwise collide. A boundary candidate becomes a module only when its contract can be stated and its internal decisions can vary without forcing consumers to change.

Use these questions to challenge each candidate:

- What policy, state, and decision does it own?
- Which invariant becomes unowned if this module disappears?
- Who may change it, and what changes with it?
- What does it expose, consume, and explicitly refuse to know?
- Can its behavior be verified through its contract and appropriate integration evidence?
- Does a shared dependency reveal a missing upstream module, duplicated truth, or merely an intentionally shared stable kernel?

High cohesion and low coupling remain useful design aims, not numerical guarantees. Semantic or code-level coupling measures can reveal candidates for inspection; domain language, ownership, runtime behavior, change history, and quality scenarios decide the boundary.

## Write the module contract

For every material module, record:

| Field | Meaning |
|---|---|
| Purpose and owner | The outcome it makes true and the accountable custodian. |
| Responsibilities and non-responsibilities | The policy it owns and the nearby work it deliberately leaves elsewhere. |
| Canonical state and invariants | Source of truth, lifecycle, retention, consistency, and conditions that must hold. |
| Public contract | Commands, queries, events, artifacts, or human gates with input/output meaning. |
| Dependencies | Approved upstream/downstream relationships and prohibited direct access. |
| Failure and observability | Expected failures, safe degradation, signals, alerts, recovery owner. |
| Verification and completion | Contract, integration, and scenario evidence required before it is complete. |

Prefer contracts that disclose necessary meaning while allowing internals to change. Do not mistake a shared data structure for shared authority. If multiple modules mutate the same truth, assign a canonical owner and express other access through a contract, replicated view, or explicit governed exception.

## Bind interface semantics, not just shape

Classify each interaction by its need: synchronous request/response, asynchronous command, event notification, durable artifact/file handoff, query/read model, subscription, or human approval. Then specify the semantics that matter in this context:

- identity, authorization, and trust boundary;
- input/output schema and validation responsibility;
- ordering, timing, timeout, retry, idempotency, and duplicate behavior;
- versioning, compatibility, deprecation, and consumer migration;
- consistency, ownership, and reconciliation behavior;
- error vocabulary, observability, audit/provenance, and escalation route.

Use a machine-readable contract where a system boundary, tooling, or independent implementation benefits from one. Use a human-readable contract where judgment, workflow, or an evolving design decision is the boundary. Either form must make consumers’ assumptions inspectable.

## Keep dependency direction deliberate

Direct dependencies toward stable domain policy; isolate delivery, persistence, vendors, and volatile mechanisms behind an appropriate boundary. Composition, configuration, and direct change are credible options before a new abstraction layer. Extract a service only when independent operation earns its distributed cost; a modular monolith can enforce substantial internal boundaries without network calls, shared-database theater, or premature coordination machinery.
