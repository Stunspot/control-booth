# Pattern Trade-offs and Anti-patterns

Choose a pattern only after naming the force it addresses, the evidence that force exists, the cost introduced, and the condition under which the decision should be revisited. Patterns are options in an architecture case, not a vocabulary test.

## Earn the mechanism

| Pattern or form | Earn it when | Pay attention to |
|---|---|---|
| Modular monolith | Boundaries are still emerging or one deployable unit is operationally sufficient. | Internal contracts, ownership, and testable seams; avoid a future service map in disguise. |
| Independent service | A bounded capability needs independent ownership and deployment, scale, reliability, or regulatory isolation. | Network failure, observability, deployment, data authority, operational load, and cross-service change. |
| Event notification / queue | Producers and consumers benefit from temporal decoupling, buffering, or independent retry. | Delivery semantics, idempotency, ordering, poison work, lag, and operational ownership. |
| Durable workflow / orchestration | Long-running multi-step work needs state, timers, compensation, or accountable coordination. | State lifecycle, recovery, human gates, retry safety, and visibility. |
| CQRS | Read and write concerns have materially different models, loads, or permissions. | Duplication, read freshness, reconciliation, and operating complexity. |
| Event sourcing | The domain needs durable event history, replay/audit semantics, and can govern evolution and privacy. | Schema evolution, replay cost, deletion/retention, projections, and eventual consistency. |
| Cache or read model | A measured access or latency pressure justifies a derived view. | Invalidation, freshness, owner, fallback, and source-of-truth clarity. |
| Abstraction / plugin seam | Real variation or substitution pressure has appeared. | Indirection, leaky contracts, false generality, and cost of explanation. |

Architecture claims require evidence appropriate to their force: workload and failure observations, ownership and release needs, policy requirements, scenario analysis, prototype results, or an explicit owner decision. Tool names and current platform behavior require fresh authoritative confirmation; they are not permanent doctrine.

## Recognize structural debt early

- **Distributed monolith:** separately deployed components still require lockstep releases, shared mutable state, or synchronous chains for ordinary work. Restore bounded ownership, reduce conversational dependencies, or reunify the system.
- **Nanoservices:** service granularity creates more deployment and communication burden than independent value. Aggregate to a meaningful operational boundary.
- **Chatty orchestration:** an end-to-end action requires a fragile sequence of fine-grained remote calls. Coarsen the contract, use a durable handoff, or move a cohesive operation local.
- **Shared-state ambiguity:** several components alter the same truth without a canonical owner. Assign authority and define replication or access semantics.
- **Default-public internals:** consumers rely on representations that should be private. Narrow the public surface and plan compatibility migration.
- **Speculative abstraction:** a generic layer exists for variation that has not arrived. Keep the direct design until a demonstrated force earns a seam.
- **Lava layer:** obsolete code, contracts, or infrastructure remains because its dependencies and retirement path are unknown. Inventory references, add a safe migration/deletion plan, verify it, and retain lineage.
- **God orchestrator:** one coordinator owns unrelated policy and becomes the required route for every decision. Split orchestration by outcome and authority, retaining only necessary end-to-end control.
- **Autonomous authority theatre:** an agent can appear to approve, promote, or execute beyond its actual permission. Make approval, provenance, evidence, and kill paths explicit.

## Preserve pragmatic evolution

Use ADRs to compare the simplest credible alternatives. Keep reversal and migration affordable where uncertainty is high. A future-proof design is not one that predicts every tool; it isolates volatility, preserves contracts, records why choices were made, and makes the next justified change legible. Remove structural debt only after dependency evidence, safe rollout or recovery, and verification establish that retirement will not sever a live obligation.
