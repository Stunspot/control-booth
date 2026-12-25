# [System] Architecture Design Bible

**Version:**  
**State:** provisional | decision-ready | design-complete | superseded  
**Decision owner:**  
**Implementation authority:** not authorized | bounded scope  
**Currentness boundary:**

## Decision in one page

State the world-change, selected architecture, decisive forces, principal tradeoffs, top risks, and exact readiness boundary.

## Scope, actors, and authority

Name the system boundary, external actors/systems, trust boundaries, owners, non-scope, and decisions that remain human-exclusive.

## Drivers and quality-attribute scenarios

For each architecture-significant quality, record source, stimulus, environment, required response, measure or observable acceptance, priority, and conflict.

## Responsibility and module topology

Show why each boundary exists. Give each module an accountable owner and link its complete contract.

## Architecture Views

When a visual changes understanding or decision quality, link the derived Architecture View, its source Case ID/digest, audience, question, and source anchors. State its evidence boundary: a view explains the Case; it does not prove runtime behavior or approval.

## Intent trace and consistency

Link accepted intent IDs through quality scenarios, decisions, module/state owners, interfaces, work packets, and acceptance evidence. Record orphan items, unforced mechanisms, contradictions, stale evidence, and the current consistency-pass status. Repair the earliest defective artifact rather than compensating downstream.

## Interfaces and interaction semantics

Catalog commands, queries, events, subscriptions, artifact handoffs, and human gates. Include failure, compatibility, and recovery semantics proportionate to consequence.

## State, data, and canon custody

Name the sole authority for each canonical state, its lifecycle, consistency needs, retention, privacy class, migration, and reconciliation path.

## Orchestration and control

Map normal, degraded, failure, escalation, compensation, rollback, and re-entry flows across humans, software, agents, tools, and external systems.

## AI and harness architecture

When applicable, declare authority, context/canon, model/tool qualification, prompt/policy versions, provenance, evaluation, observability/cost, security, escalation, kill, and recovery.

## Decisions and alternatives

Link consequential ADRs. Keep rejected options, evidence, assumptions, consequences, reversibility, and revisit triggers visible.

## Security, privacy, resilience, operability, and cost

Trace the relevant quality scenarios into controls, observability, runbooks, supply-chain evidence, capacity, failure containment, and accountable ownership.

## Coupling, hazards, migration, and evolution

Name hidden and temporal coupling, combined failure modes, intermediate migration states, rollback, compatibility, fitness evidence, and deprecation.

## Verification and evidence boundary

Trace drivers and risks to design evidence and future implementation tests. Separate inspected, modeled, prototyped, implemented, executed, verified, and approved states.

## Implementation partition

Order independently completable vertical packets by risk and dependency. Preserve exact contracts and escalation triggers without embedding the entire bible in every packet. Justify parallel work through independent authority, state, invariants, migration order, and integration seams—not merely separate files.

## Implementation convergence contract

Name the implementation revision, traced observations, conformance states, verification owner, append-only repair-packet rule, supersession authority, and re-entry path. Keep assessment separate from code mutation, executed verification, and owner approval.

## Reviewer verdict and residual decisions

Record the independent verdict, blocking findings, owner decisions, residual risks, reopen triggers, and terminal state.
