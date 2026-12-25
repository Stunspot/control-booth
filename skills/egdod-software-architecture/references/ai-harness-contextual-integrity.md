# AI Harness and Contextual Integrity

AI participation changes the architecture whenever a model can select tools, retrieve context, alter state, influence a decision, or hand work to another actor. Treat the harness as a control system with explicit authority, state, interfaces, evidence, cost, and recovery—not as a prompt-shaped accessory.

## Design aim

Preserve the system's intent while work crosses people, deterministic software, models, tools, memories, and sessions. A context-safe unit supplies the smallest coherent packet that lets its owner act without inventing missing contracts or silently widening authority.

The operator designs this ecology. It does not grant a model permission, turn a transcript into canon, or call an unverified output complete.

## 1. Establish an authority plane before an execution plane

Map each consequential action to an accountable authority and its permitted action surface.

| Concern | Name explicitly | Keep distinct from |
|---|---|---|
| Desired world-change | Human product owner and stated objective | A model's interpretation of the objective |
| Architectural decision | Decider, consulted stakeholders, evidence, revisit trigger | An implementation suggestion |
| Execution authority | Allowed repository, environment, tools, data class, and reversibility | Read access, proposal authority, or approval |
| Risk acceptance | Person or role that can accept residual security, privacy, cost, or delivery risk | A passing evaluator or a generated rationale |
| Promotion | The gate that moves a proposal into a decision, implementation, or release | Mere persistence in memory or a shared document |
| Emergency stop | Who can pause, revoke, isolate, roll back, or require human takeover | A retry policy |

Make authority monotonic: a downstream actor may narrow, defer, or escalate a permission, but may not enlarge it. A design, prompt, tool result, or model output is evidence or a proposal until the named authority promotes it.

## 2. Separate context, memory, and canon

Treat every item supplied to a model as data with lineage and scope. Do not flatten requirements, retrieved text, transcripts, tool output, and verified state into one undifferentiated "context."

| State class | Function | Required custody |
|---|---|---|
| Canonical source | Authoritative record of a requirement, decision, contract, or verified fact | Owner, source identifier, validity/currentness, sensitivity, change/supersession rule |
| Evidence | Observation, retrieval, test output, log, incident record, or external claim | Origin, collection time, method, scope, integrity boundary, confidence |
| Working context packet | Bounded derivative assembled for one task | Task, authority envelope, selected sources, omissions, expiry, and retrieval pointers |
| Operational memory | Durable state needed to resume safely | Record type, scope, retention, conflict/supersession, write authority, receipt |
| Conversation history | Useful sequence evidence | Retention and replay policy; never assume it is canonical truth |
| Generated proposal | Candidate analysis, plan, code, or decision | Producer/model, inputs, evaluation, human disposition |

Use references and identifiers to load source material just in time. Do not solve context limits by copying an entire estate into every call. Conversely, do not atomize a coupled decision until each model call loses the invariant, dependency, or authority relationship it needs to preserve.

### Context-packet contract

For a consequential task, define a packet with:

- task and expected artifact;
- current authority and forbidden authority edges expressed as positive available actions;
- canonical source identifiers, evidence identifiers, and their currentness;
- relevant decisions, contracts, invariants, interfaces, and known failures;
- explicit unknowns, assumptions, and escalation triggers;
- tool surface, sandbox/environment, and data classification;
- acceptance checks, evaluator independence, and cost/latency envelope;
- output schema, provenance fields, and re-entry pointer.

The packet is a derivative, not a new source of truth. It expires when the task, authority, source revision, or operating environment changes.

## 3. Route models and tools by qualified capability

Choose the smallest route that can meet the acceptance target. Direct model calls suit bounded synthesis or transformation with a clear review path. Fixed workflows suit repeatable, inspectable steps. Parallel work earns itself only when slices are independent or multiple perspectives materially improve confidence. Tool-directed agents earn themselves when the route must adapt to new observations. A one-item-per-call rule is not an architecture principle.

For each model or tool route, record:

- capability claim and the task class it was actually exercised on;
- model/provider/version or immutable identity, configuration, and context limit;
- tool contract, input/output schema, permissions, side effects, and failure modes;
- qualification evidence, known blind spots, cost/latency range, and fallback;
- data residency, retention, privacy, and supply-chain constraints;
- human approval or sandbox requirement for external, destructive, costly, or sensitive actions.

Do not infer a route's behavior from a product name, benchmark, prior chat, or a successful happy-path demo. A tool's discoverability is not invocation; an invoked route is not healthy; a generated artifact is not accepted.

## 4. Make provenance a first-class interface

Every consequential run should produce a compact, inspectable provenance record. Link it to the artifact rather than asking future operators to reconstruct the system from chat history.

```text
run_id, task_id, started_at, ended_at
request and authority identifiers
canonical/evidence/context-packet identifiers and versions
model/provider/configuration identity
tool definitions, calls, inputs, outputs, environment, and side effects
retrieval locations and currentness observations
generated artifact digest and storage location
evaluation methods, results, evaluator identity, and human disposition
cost, latency, retries, failures, escalation, recovery, and next-state receipt
```

Preserve enough lineage to answer: what acted, under whose authority, on what evidence, with which tools and state, what changed, how it was checked, and how to undo or resume it. Provenance establishes traceability, not correctness or approval.

## 5. Build evaluation into the control loop

Define acceptance before generation. Evaluate the behavior that matters: contract preservation, authority adherence, factual/source fidelity, tool safety, state integrity, artifact completeness, and recovery under realistic failure.

- Prefer deterministic checks for schemas, paths, hashes, interface completeness, and known invariants.
- Use independent reviewers or separately bounded evaluators for consequential semantic judgments; do not let the producing model certify its own claims without an independent evidence path.
- Test negative paths: missing context, hostile retrieved text, stale canon, denied permissions, duplicate tool calls, tool timeout, partial state update, evaluator failure, and interrupted handoff.
- Record whether evidence demonstrates package integrity, a constrained behavioral episode, live host invocation, or healthy production operation. These are different claims.

An evaluator is a control, not an authority. Its verdict may block promotion, request more evidence, or expose a risk; the designated human or policy gate decides promotion where authority is required.

## 6. Instrument outcome, not merely activity

Observe the harness as a distributed system. Correlate a user request, context packet, model run, tool call, artifact, evaluation, and promotion with shared identifiers. Capture enough telemetry to diagnose quality and cost without retaining sensitive payloads by default.

Measure, at the appropriate scope:

- accepted-outcome rate, rework, evaluator disagreement, and defect escape;
- token/input volume, tool use, latency, queue time, retries, and spend per accepted outcome;
- context freshness, retrieval misses, omitted critical records, and source conflicts;
- permission denials, blocked escalation, sandbox violations, failed promotions, and rollback use;
- tool availability, error class, timeout, duplicate effect, replay/reconciliation, and recovery duration.

Set budgets and SLO-like objectives from user-important outcomes, not from the maximum throughput a model can produce. Unlimited retries, token minimization that deletes essential context, and dashboards that cannot connect a failure to its source packet are all architectural defects.

## 7. Design escalation, interruption, and recovery

Every control loop needs a safe stop and a legible restart.

Escalate when a required authority is absent, canonical sources conflict, evidence is stale or insufficient, a tool requests a new permission, a contract/invariant would change, the cost or latency envelope is exceeded, an evaluator finds a material defect, or a failure cannot be contained locally.

For each recoverable workflow, name:

1. durable checkpoint and idempotency/replay boundary;
2. incomplete or uncertain side-effect state;
3. compensation, reconciliation, rollback, or human-review path;
4. re-entry context packet and remaining authority;
5. conditions that prohibit automatic retry.

Use bounded retries with classified failures, timeouts, backoff, and an explicit retry budget. Never retry a non-idempotent external effect merely because the response was ambiguous. When state cannot be proven, preserve the uncertainty and hand it to the owner; a fabricated clean state is worse than a visible incomplete one.

## 8. Architecture review questions for AI-enabled systems

Before calling the design ready, ask:

- Does every consequential actor have a named authority envelope and escalation owner?
- Are canon, evidence, working context, memory, and transcript separated by custody and retention semantics?
- Can a later operator reconstruct a material decision or state change without relying on hidden reasoning?
- Are model/tool qualifications bounded to observed task classes and current environments?
- Do contracts state what crosses a trust boundary, not merely which API or prompt is used?
- Can an evaluator challenge the producer without inheriting its unverified assumptions?
- Are costs, latency, availability, safety, and quality observed as one outcome path?
- Can the system stop, recover, reconcile, and resume after a partial failure without duplicating or losing authority-sensitive work?

The required artifact is not a complicated agent diagram. It is a controlled, evidence-bearing architecture in which humans and AI can divide work without dissolving responsibility, intent, or recoverability.
