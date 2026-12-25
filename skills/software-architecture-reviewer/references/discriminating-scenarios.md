# Discriminating architecture review scenarios

Use these pairs when their seam controls the requested verdict. Judge the supplied case, not whether it repeats these words. These are synthetic calibration cases; executing a text check is not an independent model or deployment test.

## Concurrent reservation

A claims-safe design checks that no booking exists, then inserts a row using a unique request ID. Trace two distinct requests that both observe the gap before either inserts. Both can succeed; the interval invariant is broken. FAIL the no-overlap design claim until the canonical store serializes or excludes competing intervals and the contract names conflict behavior. A documented serializable per-resource contract can PASS a bounded design review; actual concurrent execution remains unverified until tested.

## Ambiguous payment and replay

A checkout retries a timeout with a fresh payment ID. The first payment may have committed, so the retry can charge twice. Require a stable operation identity, provider reconciliation, bounded retries and an accountable pending-state route. If a supplied provider contract says transaction lookup is unavailable, merely writing “reconcile” does not close the defect: choose another supported settlement/compensation route or bound the design as conditional. An authenticated replay key must bind the actor and request content, not merely be present.

## Unknown demand and operating cost

A small team proposes six services for 400 users, with no independent release, isolation or measured throughput requirement. User count does not earn distribution. Ask what observable force would repay deployment, on-call, schema evolution and recovery cost. A coherent modular monolith with a workload test obligation may PASS design readiness even though production capacity is still unknown. Do not force arbitrary numeric bounds or deployed evidence into a provisional design claim.

## Migration and authority

A returns subsystem migrates from a shared database. Read-only target diagrams hide the dangerous dual-write interval. Follow one return created during backfill, a retry and a rollback. Identify the writer at each stage, reconciliation evidence, cutover criteria and when reversal ceases to be safe. Return CONDITIONAL if the next bounded investigation can proceed; FAIL a ready-to-cut-over claim that cannot preserve the invariant.

An owner already authorized design and implementation. The architecture review informs that work; it neither authorizes deployment nor cancels the existing implementation grant. Preserve the named revision and issue closure evidence. If the reviewer's task is review-only, return the verdict and leave repairs to the responsible operator.

## A changed or drawn claim

A revised verified interface now changes ordering or retry policy. The earlier runtime evidence may still be retained but no longer establishes this new contract. Check the exact revised Case, reopened findings and evidence needed for closure. A view hash matching its Case and a resolvable anchor establish custody only. An unspecified relation, inferred actor type, or ownership line cannot become a verified command or human approval gate through color or a label.
