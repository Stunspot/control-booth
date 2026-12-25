# Choose a worthwhile improvement

Start at the user's loss: waiting, spending, incorrect or failed outcomes, repeated maintenance effort, resource pressure, or operational difficulty. A request to optimize is enough authority for relevant reversible investigation and implementation; it does not require the user to design the experiment. Inspect available evidence first. A useful question is “Which recurring delay, expense, or difficulty made you ask now?” Ask it only if the answer could change what you should do.

For an open brief, disclose an initial interpretation: “I'll look for repeated work or maintenance friction I can demonstrate while preserving current behavior.” Inspect a representative operation and choose a credible first target. Do not infer the business priority from source aesthetics. If only a function is supplied, bound findings to that function and its stated callers.

## Separate objectives, guardrails and observations

An objective is the outcome to improve: for example elapsed time for this report at typical and large input sizes. A guardrail is a behavior or resource limit that must survive: identical record selection, bounded memory and no new deployment service. An observation is the measured or inspected evidence. Distinguish all three from assumptions.

Choose a primary objective when a comparison needs it; keep real conflicts visible. A faster median with more timeouts is not an unconditional win. A memory reduction with a small latency cost may be exactly what a constrained device needs. Avoid inventing numeric targets to make a template look complete. If a tiny gain cannot matter, say why before spending on precision.

Use the weakest assumption that enables useful reversible work. A provisional objective is not authorization to change semantics, supported platforms, privacy, security or paid infrastructure. A reserved choice remains with its owner.

## Read the actual contract

Read local instructions, callers and public interfaces alongside the target implementation. Inspect relevant examples, tests, state and failure paths. Preserve the baseline revision or owned preimage. Existing tests characterize some behavior; tests alone neither define the whole product nor prove the proposed change safe.

Derive discriminating checks from the transformation. A list-to-index change earns duplicate, missing-key, ordering, identity, mutation and key-semantics checks where those behaviors are possible. Batching earns partial failure and ordering checks. A retry change earns success-window and duplicate-effect checks. Do not manufacture out-of-domain invalid inputs merely to reject valid code.

When documented intent and current behavior disagree, identify that conflict. Preserve the original for the optimization comparison until the intended semantic change is settled. A characterized bug is not automatically approved behavior; fixing it is a distinct decision with its own effect.

## Find the intervention level

Follow work from caller to actual cost center. Distinguish repeated computation from waiting on external systems, serial dependence from unnecessary serialization, and CPU pressure from allocation or I/O. A profile suggests where time accumulated; a causal probe tests why. Instrumentation itself changes execution, so time the final result without inappropriate instrumentation.

Consider eliminating work, changing algorithm/data representation, reducing round trips, batching, incrementality, locality, bounded concurrency or a mature library/compiler option. Select mechanisms relevant to the observed path. Caching creates a validity contract; abstraction creates a maintenance contract; parallelism creates a shared-capacity contract. Include those costs in the proposal.

A component occupying fraction f of runtime, sped up by factor s, has ideal total speedup 1 / ((1-f) + f/s) if other work is unchanged. Treat this as a simple bound/model, not measured performance or an excuse to ignore interactions. The same logic explains why optimizing an impressive microbenchmark may barely affect the user's wait.

## Make the proposal small enough to reject

State the friction, proposed mechanism, prediction, important tradeoff and falsifier before coding. Example: repeated scans likely dominate a large export; build a first-match index once per export; expect improvement to grow with lookup count; index construction and memory may lose for tiny one-shot inputs. Test duplicate handling and compare small/large regimes including construction.

A few coherent sentences usually suffice. A durable architecture decision earns a durable record; a one-line conversion cleanup does not need a research dossier. If evidence reveals no worthwhile intervention, report what ruled it out and preserve the incumbent.
