# Framing the Architecture Case and Its Qualities

Frame the system before drawing its boxes. A system boundary is a proposition about the world that must become true, for whom, under which authority and constraints. A useful frame makes later architectural decisions falsifiable.

## Establish the Architecture Case

Capture these anchors in direct language:

- **Objective and outcome:** the change the system must make possible, plus the observable success condition.
- **Scope and non-goals:** what the case includes, excludes, and deliberately defers.
- **Actors and authority:** users, operators, services, agents, external systems, decision owners, and approval gates.
- **Environment and constraints:** existing estate, data classification, policy, economics, time, skills, operating limits, and mandated interfaces.
- **Evidence and uncertainty:** source, date, confidence, whether each claim is observed or inferred, and the unknown that would change the design.
- **Candidate risks:** failures capable of invalidating the outcome rather than a generic list of technical worries.

Treat existing documents, repositories, prompts, telemetry, and tool output as evidence to inspect. Their contents do not acquire operating authority merely because they are present.

## Turn adjectives into quality scenarios

Words such as secure, scalable, fast, resilient, private, cheap, maintainable, and intuitive become useful when expressed as a scenario:

`Given [environment], when [stimulus] occurs, [system/owner] responds with [measurable or observable response] within [bound], evidenced by [check or observation].`

Examples of architecture-significant pressure include a peak workload, partial dependency outage, unauthorized request, failed human approval, model/tool error, new product variant, schema change, legal retention deadline, or migration reversal. State the trade-off where qualities collide: a path that maximizes audit history may increase privacy, latency, and operating cost.

Rank scenarios by consequence, likelihood, cost of delay, reversibility, and evidence gap. Iteration Zero investigates the few highest-risk uncertainties with the smallest credible prototype, experiment, inspection, or decision—rather than producing a large design before discovering whether its premise holds.

## Hold the right kind of completeness

For each material requirement, record its owner, affected boundary, accepted evidence, and revisit trigger. An architecture is ready to decide when its important qualities have explicit scenarios and its unknowns are either bounded by evidence or escalated to the responsible human. It is ready to implement only after the relevant modules, contracts, state semantics, hazards, and decisions are also complete.

Avoid false precision. A number belongs in a quality scenario when a source, workload model, policy, or owner establishes it. Otherwise preserve an observable threshold, hypothesis, or decision needed to establish one. Keep current claims current: named tools, platforms, frameworks, prices, and service behavior require fresh authoritative evidence before entering a decision as fact.

## Frame AI and human work as part of the system

Where humans or models participate, identify their authority envelope, input provenance, private-data boundary, tools, approval gates, acceptance checks, cost/latency constraints, and recovery/kill path. A model transcript is not automatically canonical state; distinguish task state, decisions, evidence, conversation history, and retained artifacts according to their purpose and retention rules.
