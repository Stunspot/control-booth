# A reservation decision under uncertainty

This is a synthetic teaching case, not a deployed system or measured benchmark. Three community workshops share equipment bookings. Two maintainers can spend six hours a month operating the system. Sites need read-only schedules during short outages; the tolerated staleness and peak load are unknown. The owner asks for a bounded design; implementation is outside this example's authority.

## The decision that matters

Separate the safety invariant from a performance guess: at most one accepted reservation may overlap a resource's reserved time interval. Booking identifiers alone cannot enforce this; two different IDs can target the same interval. A per-resource serializable transaction or equivalent database-enforced interval exclusion must arbitrate competing requests. Authentication binds a request's actor and canonical content to its idempotency key. A reused key with different content is rejected rather than returning a different person's reservation.

A modular monolith with a canonical booking store is the smallest credible starting option. Sites may cache a read-only schedule with its as-of time and an unmistakable stale indicator. During disconnection they cannot confirm new bookings. If offline acceptance becomes required, reopen the guarantee: preallocated resource/time ownership or later conflict resolution changes the product promise. Adding a queue alone cannot make disconnected writers agree.

## Follow one failure across the seam

Two users submit overlapping requests. The canonical owner accepts one transaction and returns a conflict for the other. A network timeout after commit leaves the client uncertain. It queries or retries with the same authenticated idempotency key; it does not create a fresh request. A cancellation is a state transition checked against ownership and the current revision, not a delete that allows a delayed retry to resurrect the booking. Staff approval for a restricted machine gates the transition to accepted; a model may propose but cannot supply that approval.

A notification failure does not undo the booking. The transaction records a durable notification obligation alongside the booking, and a bounded worker retries it using a stable event ID. The operator can see overdue obligations. The booking state remains authoritative; the email is not evidence of acceptance. A backup restored in a drill must retain bookings, approval decisions and pending obligations at a mutually consistent recovery point. Recovery objectives remain an owner decision until the actual consequence of losing recent bookings is known.

## Compare cost without invented precision

For teaching, suppose a service split adds an estimated 4–10 maintenance hours monthly and avoids an estimated 1–3 hours of coordinated releases. Even its optimistic net is +1 hour/month, against a six-hour operating budget; the adverse net is +9. There is no demonstrated independent deployment or load force yet. Keep modules in one deployable unit and record the estimates as assumptions. A real measured incident, independent release requirement or workload test may reverse this decision. These are illustrative labor estimates, not vendor prices or an ROI forecast.

Map logical modules separately from deployable units. A module boundary alone does not promise process isolation. Record backup/restore ownership, access boundaries for personal data, retention decisions, structured conflict/timeout signals and operating responsibility before calling the bounded design complete. Avoid a universal architecture score: one broken reservation invariant defeats a hundred tidy headings.

## Smallest discriminating evidence and continuation

A design review can assess whether the contract actually expresses the invariant, timeout ambiguity, stale-read guarantee and recovery owner. It cannot certify throughput or restore behavior. The implementation packet asks for overlapping concurrent requests, authenticated key replay/conflict, cancellation versus delayed retry, outage read-only behavior and restore reconciliation at a named revision. The evidence gap is specific; it does not prevent a provisional design decision.

If design is the requested endpoint, stop with the case and open questions. If the user's existing instruction already authorizes implementation, carry these contracts into the authorized coding/verification workflow without asking for the same permission again. EGDOD retains architectural ownership; the coding and verification capabilities own their craft. A reviewer verdict does not grant additional authority.
