# Improve outcomes without moving the cost out of sight

Use the unit that matters to the user. Separate useful completed work from the resources used to deliver it, and separate one-time effort from ongoing operation. An optimization may improve one axis and worsen another; surface that tradeoff rather than force a single score.

## Reliability and “works better”

Define an attempt, a valid accepted result, a completion window and relevant side effects. Retain attempted, accepted, failed, timed-out, cancelled and retried work as applicable. A faster successful subset may reflect dropped difficult cases, not a better service. Record how retries relate to logical attempts so the denominator does not change unnoticed.

Use relevant fault and recovery scenarios: dependency timeout, partial response, cancellation, duplicate delivery, bounded resource exhaustion or malformed input inside the supported interface. Observe post-state and completion, not merely a success status. A bounded exercise can demonstrate correct recovery in that scenario; do not turn it into an unsupported annual availability estimate.

Correctness repairs can be valuable under “works better.” Establish the intended behavior from authoritative domain evidence and distinguish repaired semantics from preserved semantics. Keep the performance effect separate from the reliability result.

## Cost per accepted outcome

For a comparable workload/cohort and defined quality floor, recurring cost per accepted unit is complete recurring cost divided by accepted units. Count failed work, retries, provider calls, transfer, capacity, storage and additional services where the intervention changes them. Missing components make full cost unknown; zero is an explicit assertion. A known subtotal can still help, but must not be labeled complete cost.

Hold currency, period basis, workload, accounting boundary, acceptance definition and quality floor consistent. Separate cash, marginal capacity and allocated overhead to avoid double counting sunk costs. Token reduction is not a bill reduction unless billing rules support it. Verify current prices against current official or account evidence for a real spending decision; a supplied historical scenario remains valid arithmetic with its date and assumptions.

One-time optimization expense includes investigation, inference, experiments, review, integration and migration to the extent relevant. If qualified recurring savings per accepted unit is positive, simple break-even volume is one-time incremental cost divided by that saving, rounded up to complete units. Include the forecast horizon and uncertainty in volume/rates; a calculation is not a forecast. If savings are nonpositive, there is no positive payback from recurring savings. If cost, acceptance or comparability is unknown, preserve the unknown instead of emitting zero or infinity.

The [helper](helper.md) calculates a simple supplied-input scenario. It does not check prices, reconcile invoices, qualify a model or decide operational eligibility. For complex model-route economics, use an available specialized cost capability without making its presence a requirement for ordinary software optimization.

## Memory and energy

Memory can mean peak resident usage, retained heap, allocations, device memory or a service limit. Name the observation and boundary. Sampling can miss peaks; allocator behavior and GC differ from actual resident memory. A faster index may be a loss near an out-of-memory threshold. Test realistic cardinality and lifetime rather than only the steady lookup loop.

Energy claims require energy observations in joules or another explicit energy unit, with a device/host/system boundary and sampling method. Runtime, utilization, power rating and price are proxies for different things. Faster execution may raise power enough to increase energy per accepted result. If energy instrumentation is unavailable, report actual time/resource data and leave energy effect unresolved. Production or fleet estimates require their own assumptions and evidence.

## Easier to understand, change, diagnose or operate

Identify the recurring human task. Trace a representative extension, change, diagnosis or deployment against baseline and candidate. Use temporary copies for a change exercise so the exercise does not become an unrequested feature. Observe which responsibilities must change, assumptions required, coupling, diagnostic clarity, new concepts and tests needed. Preserve behavior with appropriate checks.

Example acceptance: a new notification channel can use the documented extension boundary without changing existing channels' policies or duplicating credential handling. A successful agent-performed exercise establishes that supported path. It does not establish human onboarding speed, universal readability or developer happiness.

Line count, duplication and complexity can be clues, not outcomes. A short callback-heavy abstraction may be harder to follow than explicit code. Similar syntax can encode policies that should evolve independently. Add a shared abstraction when the shared decision is real and recurring. Conversely, allow a small runtime cost when the demonstrated maintenance/diagnostic benefit earns it within actual resource headroom.

## Decide at the real boundary

A candidate may be faster but require a native build, larger image, new service or platform restriction. Name that burden, exercise the introduced path where applicable, and compare it with the benefit. Apply the worthwhile change through the authorized working surface, including relevant docs/settings. Retain the incumbent when improvement is unconfirmed or uneconomic, with a clear reason and the smallest observation that could change the decision.
