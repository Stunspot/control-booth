# Worked decisions

These are illustrative engineering scenarios, not measured product results. Follow the cue and reasoning; do not reuse their example numbers as evidence about a real program.

## The tempting dictionary

A report repeatedly scans customers and returns the first matching record. Unique-key tests pass after replacing the scan with a dictionary comprehension; lookups become cheap. The transformation also makes the last duplicate win. Returning copied rows may further change object identity, and building the index outside the call can make later edits stale.

Read the contract and callers. Add valid duplicate/reversed-order, missing/empty, identity and mutation cases before accepting the transformation. A per-call first-match index can preserve the contract while removing repeated scans, if supported keys are hashable and their equality semantics match. Include construction and realistic peak memory. Confirm small one-shot and large repeated-lookup regimes. Adopt only the justified scope; do not generalize the large-case win to every input.

## Fifteen attempts buy two percent

A tiny speed gain appears only on the cases used to select among fifteen candidates. Keep it exploratory. Rerun baseline and finalist with balanced order and fresh relevant cases, retaining raw variation. If the gain disappears or is immaterial, retain the incumbent. If it survives and matters at the actual invocation volume, adopt with the measured scope. No candidate is owed a victory, and more attempts are not a remedy for a poor measurement boundary.

## Parallel fan-out wins alone, loses together

A dashboard performs eight calls. Unrestricted parallelism lowers isolated latency but saturates connections under load and provokes retries. Test bounded concurrency at representative arrival rates and observe successful throughput, latency distribution and failure counts. Preserve cancellation and partial-failure behavior. Prefer the system-level result even if its isolated benchmark is less flattering.

## A shorter timeout gets a cheaper bill

Baseline completes98 of100 logical jobs using retries; candidate completes80 and reports lower duration and provider spend. Comparing successful durations hides abandoned work. Keep all100 attempts and the required acceptance window. Compare cost per accepted outcome only after the reliability/quality floor is evaluated. If98 completions are required, the candidate loses even if each accepted job is cheaper. A changed reliability target requires an actual owner decision.

## Easier means a change someone needs

Three notification adapters duplicate credential handling but intentionally differ in retry policy. A cleanup merges everything into a callback framework and lowers duplication. Instead, exercise adding a plausible channel with different retry behavior in disposable baseline/candidate copies. Preserve separate policy ownership while extracting only truly shared credential handling. Demonstrate the extension path and relevant tests. The exercise supports reduced coupling for that task; it is not a human productivity study.

## The kernel outruns its safeguards

A native numerical candidate passes sampled outputs after relaxed precision and hardening flags. It may also time GPU submission instead of completion. Compare the effective numeric/security contract, deployed compiler settings, meaningful shapes and completed work. If required protections were weakened, reject the win. If a deliberate accuracy tradeoff is authorized, describe the changed promise and evaluate it as such. Faster timing alone establishes neither lower energy nor end-to-end application benefit.

## No execution is a boundary, not an invitation to guess

A user supplies source but the runtime is unavailable. Identify a repeated scan and propose a first-match index with contract-derived checks. If editing is requested, provide the bounded patch within available authority. State that runtime/memory effects are unmeasured and give the smallest relevant commands or input needed to test them. Do not claim an observed gain or build an elaborate substitute environment by default.

## A useful ordinary win

A batch tool parses the same immutable settings inside each loop iteration. Hoisting parsing to the start of that batch preserves the documented lifetime and error behavior, with a small relevant regression check and measured repeated-work reduction. This can be a complete improvement. A mandatory independent committee, universal benchmark harness or statistical significance campaign would add cost without changing this decision.
