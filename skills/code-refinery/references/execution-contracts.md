# Protect the effective execution contract

Load only the sections implicated by the proposed transformation. The purpose is to preserve what users depend on, not to apply every check to every cleanup. Tests demonstrate exercised behaviors; targeted inspection can reveal obligations that ordinary output tests never observe.

## Data representation, indexing and caches

Check supported key types, equality/hash behavior, duplicate policy, ordering, missing values, object identity, aliasing and mutation. A dictionary comprehension commonly retains the last duplicate while a linear search returns the first. A set removes multiplicity and may alter order. A precomputed index can become stale after mutation and can consume more memory than the original scan. Include construction and lifecycle in the experiment.

A legitimate cache has an owner, key, lifetime, invalidation rule, capacity bound and isolation boundary. Include tenant/auth/context dimensions where required; caching private responses across users is a defect. Measure cold and warm regimes matching use. A persistent state hack that only helps repeated benchmark inputs is not evidence of the requested improvement. Account for consistency and failure behavior when adding batching or prefetch.

## Services and concurrency

Inspect shared capacity, connection/thread pools, external rate limits, ordering, cancellation, backpressure, partial failures, retries, idempotency and resource cleanup. Faster isolated fan-out can worsen queueing, tail latency, retries and error rate under load. Match an arrival/concurrency model to actual use; a closed-loop load test can hide waiting imposed by overload. Report the load model rather than implying universal throughput.

Preserve success windows and effects. A short timeout can make successful requests look fast while dropping the difficult ones. A retry reduction can lower bills by abandoning work. Bounded failure tests may support one recovery claim, not a production availability percentage. Use counters and state observations alongside durations.

## Numerical and GPU work

Take accuracy/tolerance, dtype, shape, layout, device, reproducibility and exceptional-value behavior from the real application. Test relevant NaN/infinity, overflow/underflow, cancellation and accumulation effects. Reordered reduction, lower precision and fast-math may change the contract. A tolerance adjusted after seeing the candidate is not independent evidence.

Check output shape and cardinality explicitly; broadcasting can turn a wrong computation into a flattering metric. For differentiable software, include gradients when they are part of the interface. Compare with the actual deployed baseline, including compiled/fused library modes when used, rather than an artificially weak baseline.

Time completed GPU work and disclose synchronization, transfers, compilation, initialization and warmup. Test representative shapes/dtypes and supported devices where the claim requires them. A kernel win is not an end-to-end training win. Unsupported devices remain unsupported; portability is an evidence claim, not a property of source text alone.

## Native code, compiler and security protections

Preserve supported ABI, platforms, toolchain assumptions, defined language behavior and required hardening. Inspect build-setting changes. A benchmark can pass after canaries, bounds checks or validation were removed; that does not preserve the effective contract. When relevant, examine the effective build or binary with an appropriate available tool. Preserve the promised protection, not an arbitrary count of protection instructions that legitimate restructuring may change.

Target aliasing, bounds, lifetimes, integer overflow and races with existing diagnostic builds or appropriate analysis when the change risks them. Sanitizers and static analyzers expose particular defects; they are not universal proofs. Undefined behavior is not an optimization technique. Keep diagnostic and deployed timing configurations distinct and compare like with like.

Preserve authorization, privacy, input validation, cryptographic behavior and observability obligations. If the owner explicitly wants a tradeoff that changes a promise, state it as a contract change and assess its implications. A local optimization request alone does not authorize weakening protections or changing supported inputs.

## Dependency and architecture changes

Price native builds, image size, startup, additional services, licensing/compatibility, operational duties and rollback. Exercise a newly introduced build or configuration path in a supported environment before calling it usable. Prefer a bounded change when a large migration buys little at the user's boundary. Keep architectural cleanup grounded in a real recurring change or failure, not symmetry.
