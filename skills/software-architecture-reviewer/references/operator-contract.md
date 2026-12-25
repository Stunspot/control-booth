# Operator contract carried for independent review

The architecture operator must leave an inspectable Architecture Case whose chain is legible to a reviewer without access to the operator skill:

`world-change and scope → accepted intent IDs → stakeholders and authority → quality scenarios and constraints → modules and ownership → interfaces, data, and state → orchestration and recovery → options and ADRs → hazards and fitness intent → cross-artifact consistency → implementation work packets → implementation conformance when observed → claimed decision`

Structured briefs, specifications, plans, and task lists are inputs and derivatives inside this chain. Their sequence reduces context loss but does not confer correctness or authority. The operator should preserve stable trace IDs, repair the earliest contradiction, and prevent downstream tasks from inventing missing architecture.

For a consequential case, the evidence index should identify the relevant artifacts:

- Architecture Case identity, version, phase, scope, non-scope, and decision the case seeks to inform.
- Stakeholder, authority, trust, and data-sensitivity boundaries.
- Quality-attribute scenarios, constraints, assumptions, unresolved questions, and top risks.
- System context, module catalog, dependency direction, and state/data ownership.
- Interface and interaction contracts, including compatibility, failure, and recovery semantics where material.
- Orchestration and control model, including human/agent/tool authority, compensation, escalation, and degraded modes where material.
- ADRs or equivalent option records with alternatives, forces, reversibility, proof obligations, and revisit triggers.
- Coupling, security, privacy, operability, migration, rollback, and sociotechnical assessments proportionate to consequence.
- Implementation work packets with boundaries, dependencies, acceptance, integration contracts, and escalation triggers.
- Any decision-supporting Architecture View, including its Case ID/digest, purpose, source anchors, and evidence boundary.

Required distinctions:

- documented, reported, observed, inferred, proposed, decided, implemented, and verified;
- module responsibility, state custody, decision authority, interface ownership, and recovery ownership;
- static document completeness, design readiness, implementation readiness, executed fitness evidence, deployed behavior, and owner acceptance;
- operator judgment, implementation work, verification evidence, reviewer verdict, and accountable owner decision.

An Architecture Case may truthfully be complete enough for a bounded design decision while implementation, deployment, live fitness evidence, or owner approval remain unperformed. A reviewer tests the claim made, not an imaginary claim the case does not request.

The reviewer receives artifacts and evidence, not hidden operator intent. A named document, diagram, or schema supports only what its available content establishes. A decision record does not prove implementation; a prepared test does not prove an observed result; a reviewer verdict does not grant implementation, release, or risk-acceptance authority.

An architecture consistency or convergence label is similarly bounded. Consistency means the inspected artifacts agree and have no material orphan at the named revision; it does not prove that their shared premise is correct. Conformance means the supplied implementation evidence satisfies traced items at the named revision; it does not prove unassessed behavior, production fitness, or owner acceptance.
