# Source and Currentness Register

This register supplies durable architecture judgment, not a link pile. Use a source only for the claim its authority, method, and date can support. Preserve the distinction between standard, original doctrine, operational guidance, and volatile fact. Re-check volatile entries when a recommendation depends on their exact version, behavior, price, availability, or platform support.

**Register checked:** 2026-09-11.
**Rule of use:** standards and primary specifications define stable reference frames; original/maintainer doctrine supplies methods and concepts; vendor guidance supplies implementation tradeoffs and operational examples; volatile facts require live confirmation. None is a substitute for architecture-case evidence.

## A. Standards and open specifications

| Source | Date/currentness | What it establishes | Corrective use |
|---|---|---|---|
| [ISO/IEC 25010:2023](https://www.iso.org/standard/78176.html) | Published 2023-11; current published edition | Product quality characteristics provide a lifecycle reference for requirements, measurement, evaluation, testing, and acceptance. | Convert adjectives such as scalable, secure, and maintainable into prioritized quality scenarios; do not use the model as a pattern-selection algorithm. |
| [ISO/IEC/IEEE 42010:2022](https://www.iso.org/standard/74393.html) | Published 2022-11; current published edition | Architecture descriptions organize stakeholder concerns with viewpoints and model kinds. | A diagram set is not self-justifying; connect each view to its audience, concern, owner, and freshness. |
| [OpenAPI Specification 3.1.1](https://spec.openapis.org/oas/v3.1.1.html) | Published 2024-10-24; recommended 3.1 patch at check | HTTP/API interfaces can be expressed in a language-neutral, machine-readable form. | Use as a contract representation when appropriate, not as proof of semantic compatibility, authorization, reliability, or consumer readiness. |
| [CloudEvents](https://cloudevents.io/) | CNCF graduated 2024; v1.0.2 release 2022 | A common event envelope can normalize metadata across services and platforms. | Separate envelope interoperability from domain-event meaning, ownership, schema evolution, ordering, delivery, and consistency guarantees. |
| [OpenTelemetry Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/) | Version 1.43.0 shown at check; actively evolving | Common telemetry names and values enable correlation across traces, metrics, logs, messaging, CI/CD, and resources. | Instrument outcome paths and propagation; do not mistake raw logs for observability. Re-check version/stability before fixing names in a contract. |
| [SLSA Build Levels](https://slsa.dev/spec/v1.2/levels) | v1.2 current per official site at check | Build provenance can identify how an artifact was built and provide increasing resistance to tampering. | Record source, build, inputs, artifact digest, and attestation; provenance is not proof that the artifact is correct or safe. |

ISO texts may be paywalled; rely on their official metadata/abstract here unless the licensed normative text is available. Open-spec version numbers are volatile facts even where their core concepts are durable.

## B. Original and maintainer doctrine

| Source | Date/currentness | What it establishes | Corrective use |
|---|---|---|---|
| [SEI ATAM collection](https://www.sei.cmu.edu/library/architecture-tradeoff-analysis-method-collection/) | Original method 1998–2000; maintained collection | Architecture fitness is evaluated against business drivers and quality scenarios, exposing risks, sensitivity points, and tradeoffs. | Replace pattern proclamation with an option matrix and risk-based architecture evaluation. |
| [Michael Nygard, Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) | Original ADR formulation, 2011 | Short records preserve an architecturally significant decision, its context, and consequences. | Keep decision lineage, alternatives, evidence, status, and supersession; never rewrite history to make an old choice look inevitable. |
| [C4 model](https://c4model.com/) | Creator-maintained site checked 2026-07-21 | Hierarchical context, container, component, code, dynamic, and deployment views make architecture legible at the needed scale. | Use the smallest view set that resolves real stakeholder concerns; C4 does not replace decision records or operational evidence. |
| [Conway, How Do Committees Invent?](https://www.melconway.com/%48ome/Committees_Paper.html) | Original paper, 1968 | Communication structures constrain the systems organizations create. | Treat ownership, team interaction, and coordination cost as architecture inputs; do not present Conway's Law as deterministic fate. |
| [Team Topologies: Team Interaction Modeling](https://teamtopologies.com/key-concepts-content/team-interaction-modeling-with-team-topologies) | Maintainer guidance checked 2026-07-21 | Team cognitive load and deliberate interaction modes affect flow and viable system ownership. | Test boundaries against team APIs and cognitive load; avoid platform bottlenecks and one team owning unrelated contexts. |

These sources offer durable conceptual methods, not fixed technologies or mandatory organizational charts.

## C. Vendor and operational guidance

| Source | Date/currentness | What it establishes | Corrective use |
|---|---|---|---|
| [Microsoft: Domain analysis for microservices](https://learn.microsoft.com/en-us/azure/architecture/microservices/model/domain-analysis) | Updated 2026 | Business capabilities, bounded contexts, language, cohesion, and integration relationships inform service candidates. | Derive boundaries before deployment units; a bounded context is not mechanically one microservice. |
| [Microsoft: Microservices assessment](https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/microservices-assessment) | Updated 2026 | Microservices earn distributed transaction, deployment, operations, and governance costs only under relevant forces. | Start from a modular monolith/coarse boundary when independent deployment, scale, isolation, or ownership do not repay the premium. |
| [Martin Fowler, Monolith First](https://martinfowler.com/bliki/MonolithFirst.html) | 2015; practitioner synthesis, explicitly anecdotal | Learning stable boundaries and operational competence often precedes successful service decomposition. | Treat as a useful counterweight to microservices default, not empirical proof that every system should remain monolithic. |
| [Microsoft: Event-driven architecture](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven) | Updated 2026 | Event-driven designs may accept eventual consistency; consumers need idempotency, ordering, retry, and failure semantics. | Events do not imply exactly-once or globally consistent behavior. State the invariant and reconciliation strategy. |
| [Microsoft: CQRS pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs) | Updated 2025-02-21 | Read/write separation can help when workloads, security, or models genuinely diverge. | CQRS is not a default scalability pattern; simple CRUD and same-store separation remain valid options. |
| [Microsoft: Event sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) | Updated 2026-03-28 | Append-only events can earn auditability, replay, and historical reconstruction, with substantial schema, projection, concurrency, and migration costs. | Use selectively in domains that earn it; a broker is not an event store and a transcript is not an authoritative event log. |
| [AWS: Saga pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/modernization-data-persistence/saga-pattern.html) | Current vendor guidance at check | Sagas coordinate distributed local transactions through progress and compensation. | A saga does not restore ACID atomicity; require compensation, uncertainty, timeout, and human escalation behavior. |
| [NIST SP 800-218 SSDF v1.1](https://csrc.nist.gov/pubs/sp/800/218/final) | 2022; current SSDF baseline at check | Secure development integrates requirements, environments, components, vulnerability response, and evidence across the SDLC. | Security belongs in architecture decisions and acceptance evidence, not in a final generic review. |
| [OWASP ASVS 5.0.0](https://owasp.org/www-project-application-security-verification-standard/) | Released 2025-05; current stable at check | Versioned application-security requirements support building and verifying technical controls. | Map relevant decisions to testable requirements; avoid unsupported claims of "secure by design." |
| [Google SRE: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) | Maintained online book checked 2026-07-21 | User-important indicators, objectives, and error budgets connect reliability to release decisions. | Do not cargo-cult five nines or set targets from current performance alone. |
| [Google SRE: Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/) | Maintained online book checked 2026-07-21 | Overload and retries can create positive-feedback outages; load shedding, bounded retry, backoff/jitter, capacity testing, and degraded modes matter. | "Retry" is not a resilience strategy unless it is classified, bounded, and safe for the side effect. |

Vendor guidance contributes portable patterns and counterexamples, but platform-specific products, limits, managed-service semantics, and deployment advice must be verified in the intended environment.

## D. AI/harness and other volatile facts

| Source | Date/currentness | What it establishes | Corrective use |
|---|---|---|---|
| [NIST AI 600-1, Generative AI Profile](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence) | Published 2024-07-26; page updated 2026-04-08 | GenAI risk management needs lifecycle documentation, monitoring, and provenance of inputs, outputs, modifications, and limitations. | Treat context, memory, tools, artifacts, and approvals as traceable architecture surfaces. |
| [OpenAI Model Spec: hidden chain-of-thought](https://model-spec.openai.com/2025-02-12.html) | Version dated 2025-02-12; provider behavior is volatile | Hidden reasoning may be unavailable except as a summary. | Never require hidden chain-of-thought as an audit artifact; preserve concise decision rationale, evidence, tool receipts, and observable work products instead. |
| [Anthropic, Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) | Published 2024-12-19; vendor guidance checked 2026-07-21 | Direct calls, workflows, parallelization, and agents suit different task structures; complexity should earn itself. | Reject one-micro-task-per-model-call and multi-agent theater. Select a route from independence, uncertainty, tool need, cost, latency, and evaluation evidence. |

For model availability, pricing, context limits, tool semantics, safety behavior, cloud integration, and support status: retrieve fresh first-party evidence at the moment the design depends on the claim. Record the check date, exact product/version, environment, and observed behavior. A source register is a guide to inquiry, not proof that a live host currently behaves as described.

## E. External workflow praxis

| Source | Date/currentness | What it establishes | Corrective use |
|---|---|---|---|
| [GitHub Spec Kit](https://github.com/github/spec-kit) and its [Spec-Driven Development method](https://github.com/github/spec-kit/blob/main/spec-driven.md) | Official repository inspected 2026-09-11; release `v1.0.0` at tag commit `1ecccc04a0fd163c889ef034b909d4d3c49dc2b9`; observed `main` head `c173bf19a6654e3b05386ec3599349a55282b897` | A host-portable artifact workflow can stage specification, clarification, planning, tasks, implementation, cross-artifact analysis, and append-only convergence while keeping project principles in a constitution. | Preserve stable intent through traceable artifacts, perform consistency checks before handoff, and append conformance gaps at a named revision. Do not confuse structured specifications, green checklists, generated plans, or model self-comparison with architecture judgment, executed verification, or owner authority. Re-check repository behavior before depending on exact commands or hooks. |

This entry records an inspected workflow source and the bounded mechanisms adapted from it. EGDOD does not copy Spec Kit code, require its CLI, or adopt its default architecture and task templates.
