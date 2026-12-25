# Orchestration, State, and Failure Integrity

Orchestration coordinates work that crosses a boundary. Make the control owner, durable state, authority, completion rule, and recovery route explicit before selecting a queue, workflow engine, agent loop, event stream, or central service. A sequence diagram without those facts is decorative.

## Choose the lightest coordination form

Use a direct call for bounded, synchronous work with a clear availability relationship. Use an event when a fact should inform independent consumers without making the producer wait. Use a queue for buffered, independently retried work. Use a durable workflow or orchestrator when a long-running process needs visible state, timers, compensation, escalation, or a single accountable coordinator. Use an artifact handoff when a human or AI worker must inspect and own a bounded piece of work. Use choreography only when distributed participants can advance safely from well-defined events; keep an orchestration owner where end-to-end outcome, compensation, or authority must be coordinated.

Select the mechanism from latency, consistency, throughput, failure isolation, observability, recovery, ownership, and operating burden. Infrastructure is not evidence of maturity by itself.

## Model state as owned transitions

For each consequential workflow, identify:

- the canonical state owner and durable record;
- legal states, transition trigger, transition authority, and invariant;
- idempotency key or duplicate policy where side effects can repeat;
- timeout, retry budget, backoff, cancellation, and expiry;
- compensation, reconciliation, rollback, or manual recovery path;
- audit/provenance signal, privacy/retention rule, and observability signal;
- terminal condition, residual work owner, and escalation gate.

A useful lifecycle reads like a controlled system, for example:

`proposed → approved → dispatched → in-progress → evidence-submitted → accepted | rejected | blocked | cancelled → compensated | recovered`

Only include states that alter authority, visible outcome, recovery, or durable obligations. Do not turn a simple local operation into a distributed state machine merely to look thorough.

## Design failure deliberately

Assume calls can time out, messages can duplicate or arrive late, dependencies can partially fail, humans can be unavailable, tools can reject an action, and models can produce irrelevant or unsafe output. For each material failure, name the detection signal, containment boundary, retry or halt rule, idempotency/compensation behavior, user/operator communication, recovery owner, and evidence required to close the incident.

Avoid blind retries and hidden fallbacks. A retry must be safe for the side effect, bounded by a budget, and visible to the owner. A fallback must name the degraded guarantee: for example, delayed processing, read-only operation, manual review, or deferred decision.

## Orchestrate human and AI work with authority intact

Treat humans, models, tools, evaluators, memory, and external systems as participants with different authority. Define what each may read, propose, transform, execute, approve, and retain. Keep untrusted content distinct from operating instructions; preserve source and artifact provenance. Require observable outputs and concise decision rationale, not hidden model reasoning. Route consequential actions through an accountable human gate, and give every automated path a kill, pause, or re-entry mechanism.

An implementation work packet is often the safest AI orchestration primitive: it supplies a coherent local objective, allowed inputs, contract, constraints, evidence target, and explicit handoff. It preserves the system’s whole through named artifacts rather than by overloading a single prompt with every fact.
