# Specification Traceability and Convergence

Use a specification workflow to preserve intent across architecture and implementation, not to replace architectural judgment. A sequence of documents can reduce prompt drift while still carrying an incoherent design. Treat every brief, PRD, user story, requirement, plan, task list, repository observation, and generated artifact according to its evidence and authority.

## Admit intent before elaborating it

Begin with the supplied outcome and existing estate. Extract stable intent items for the claims that downstream work must preserve: outcomes, scope and non-scope, actors, constraints, quality scenarios, invariants, authority gates, risks, and accepted evidence. Give each material item a stable identifier and owner. A generated clarification, inferred edge case, or model-suggested requirement remains an assumption or proposal until the appropriate owner accepts it.

Separate the durable **what** from the revisable **how**, but do not pretend they are independent. A desired behavior may be stable while performance, privacy, migration, or operability forces constrain viable architectures. When architecture investigation changes the understood problem, reopen the affected intent item explicitly rather than silently rewriting the brief.

Ask only questions whose answers would materially change scope, architecture, acceptance, risk, or authority. Rank them by consequence and decision leverage. Proceed with labeled assumptions where a reversible default is credible; stop when guessing would commit the owner to a materially different product, risk posture, or operating obligation.

## Maintain one inspectable trace

For consequential work, use `assets/architecture-traceability.template.md` to connect:

`intent item → quality/risk → decision → module/state owner → interface or human gate → work packet → acceptance evidence → observed conformance`

Traceability is many-to-many. Do not force every requirement into one module or every task into one requirement. The ledger exists to expose missing ownership, contradictions, and unsupported completion claims. It does not certify that the items themselves are correct.

Keep artifact identity and currentness explicit. Record the Architecture Case ID, source revision or digest, artifact version, status, owner, and supersession relation where drift would cause incorrect implementation. Preserve prior accepted decisions; append or supersede them rather than laundering history through a rewritten plan.

## Run a consistency pass before partitioning

Before calling a design implementation-ready, inspect the connected artifact set for:

- an accepted intent item with no quality, decision, ownership, contract, packet, or acceptance path;
- a module, interface, state transition, task, or technology choice with no traceable force;
- conflicting names, constraints, versions, states, or authority claims;
- quality language without an observable scenario;
- canonical state or an invariant with zero or multiple ungoverned owners;
- a decision without alternatives, evidence, consequence, or revisit trigger;
- a work packet that would require inventing a boundary, widening authority, or modifying a shared state surface without coordination;
- a claimed parallel packet pair that shares files, state, invariants, migration steps, irreversible effects, or an unresolved interface;
- an acceptance check that proves document completion rather than the user-important behavior;
- stale evidence, unresolved consequential uncertainty, or a missing human gate.

Record the result as `consistent`, `conditional`, or `inconsistent`, with the source revision and open item IDs. Repair the earliest defective artifact. Do not patch downstream tasks to compensate for an upstream contradiction.

## Partition for safe execution

Organize work packets as vertical outcome slices where that preserves independent value and testing. Exact file paths can help an implementer, but different files do not prove safe parallelism. Parallel work is safe only when packet contracts show independent authority, state, invariants, migration order, and integration surfaces—or when an explicit coordinator owns the shared seam.

Every packet names its trace IDs, exact permitted change surface, prerequisites, local context, invariants, tests, negative paths, integration result, stop conditions, and re-entry pointer. Generated task lists are derivatives of the approved Architecture Case; they do not become a new source of product truth.

## Define convergence without self-certification

Architecture convergence asks whether the observed implementation and operating evidence satisfy the accepted intent, decisions, contracts, and quality scenarios at a named revision. It is not a command to regenerate code until a model declares victory.

When implementation evidence is in scope, perform a read-only conformance assessment or prepare one for the verification owner. Classify each traced item as `not-assessed`, `conformant`, `divergent`, `superseded`, or `blocked-by-evidence`. Append gaps as candidate repair packets linked to their source item; never rewrite accepted history, modify code, or approve risk merely to make the ledger green.

Production metrics, incidents, migration findings, and verification results may reopen affected intent or architecture decisions. They enter as evidence with source, time, environment, and scope. The accountable owner decides whether they supersede the accepted design. Yield executed behavioral proof to software verification and final promotion to the relevant human gate.

