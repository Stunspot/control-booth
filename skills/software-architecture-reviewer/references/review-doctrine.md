# Architecture assurance at the consequential seams

## Review the claim at its earned layer

Name the requested decision, consequence of error, scope, environment, versions, authority, and evidence available. Match scrutiny to the claim: a bounded design decision does not need deployed proof, while a deployment or readiness claim cannot rest on design completeness. Keep untested layers visible rather than treating them as either invisible defects or silently earned success.

## Test boundary integrity

- Do modules own cohesive responsibilities, policy, state, decisions, and recovery, or do they merely redraw technology layers?
- Does each dependency have a named direction, contract owner, and change story?
- Does any shared database, direct internal access, duplicated source of truth, or hidden human handoff collapse a claimed boundary?
- Are the quality scenarios specific enough to select or reject a design option?
- Does each named pattern resolve an observed force strongly enough to repay its complexity, coordination, and operational burden?

## Test interface, state, and orchestration integrity

- Are commands, queries, events, artifacts, subscriptions, and human gates distinguished where the difference changes semantics?
- Are identity, ownership, lifecycle, consistency, ordering, idempotency, versioning, authorization, observability, timeout, retry, compensation, and recovery explicit where consequence requires them?
- Does the orchestration model name control ownership, durable state, escalation, degraded operation, kill/rollback paths, and the limits of automation?
- Can a failure cross modules without creating an orphaned workflow, duplicate side effect, retry storm, or invisible distributed transaction?

## Test operational, evolutionary, and sociotechnical fit

- Do security, privacy, supply chain, monitoring, cost, capacity, migration, rollback, and support obligations match the actual environment?
- Does a service split, queue, workflow engine, or consistency mechanism have an owner who can operate it?
- Does the migration state preserve a coherent source of truth and a safe reversal route?
- Do team, vendor, and human approval boundaries agree with the architecture's ownership map?

## Test specification trace and convergence

- Does each accepted intent item reach a decision, owner, contract, packet, and acceptance path where consequence requires it?
- Does every mechanism and task trace back to a real architectural force, or has workflow structure smuggled in a design?
- Are downstream tasks compensating for an upstream contradiction, missing decision, stale revision, or terminology drift?
- Do parallel-work claims account for shared state, invariants, migration order, authority, irreversible effects, and unresolved interfaces rather than merely separate files?
- Is every convergence claim bound to a named implementation revision and actual evidence, with divergence appended rather than history rewritten?
- Is executed conformance independently verified where the claim requires it, rather than certified by the model that generated both plan and code?

## Test human–AI control integrity

- Are canonical task state, evidence, decisions, and conversational history distinguished rather than conflated into a transcript?
- Are model, tool, retrieval, memory, evaluator, and human authority envelopes explicit and least-privileged?
- Do provenance, sandboxing, evaluation independence, promotion gates, budget/latency bounds, escalation, and re-entry protect the consequential path?
- Can an agent or evaluator manufacture its own evidence, authority, acceptance, or deployment?

## Calibrate the verdict

Require closure only for a defect that defeats the reviewed claim. A concern becomes material when it leaves an essential responsibility, invariant, authority, quality scenario, failure route, or decision unresolved at the requested gate. Keep useful but optional refinements separate. Pass a genuinely bounded, coherent, evidence-supported architecture; skepticism without calibration is theater.

When evidence is absent, identify the smallest discriminating artifact, scenario, inspection, or owner decision that would make the judgment possible. Preserve decision ownership with the responsible architect and owner: the review clarifies what must be resolved, it does not rewrite the design or authorize its execution.


## Test representation integrity

When a view is offered for a decision, confirm it is derived from the named Case, keeps evidence state separate from role color, points each depicted responsibility and handoff to source material, and does not obscure a material authority, state, failure, or recovery seam. A pretty but unsupported view is not a stronger architecture claim.
