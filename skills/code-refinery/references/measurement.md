# Compare the work that actually ran

Use this reference for quantitative improvement claims. Start with the boundary and workload, then choose the tool. Inspect the project's existing benchmark protocol before adding one. A function call, command startup, API request, completed GPU operation and full user journey measure different things.

## Define comparable observations

Retain baseline/candidate identity, source state, exact command, workload/data provenance, input size/distribution, result acceptance rule, units, timed boundary and environment. Relevant environment includes hardware, OS/runtime/compiler/library versions, resource limits, concurrency, warm/cold state and configuration. Avoid collecting irrelevant machine trivia. Unknown conditions stay unknown.

Include setup, parsing, index construction, compilation, transfer, teardown or validation when they belong to the real operation; exclude them only with a reason tied to use. Measure startup and steady state separately when both matter. Consume results so dead-code elimination, laziness or asynchronous submission cannot masquerade as completed work.

Paired trials mean the same workload/condition block run for both implementations, preferably with balanced or randomized order. Pair IDs are a record of experimental design, not an excuse to zip unrelated arrays together. Do not run two contenders simultaneously on shared resources unless competition is the intended experiment. Keep independent workload cohorts separate; aggregation requires an explicit weighting model and can hide regressions.

## Scale precision to the decision

Rerun the baseline in the current environment. Check whether repeated observations support the size of the proposed gain. Inspect spread, outliers and order/drift; do not delete inconvenient runs unless an external cause justifies exclusion under the same rule for both sides. Preserve excluded observations and reasons. One very fast sample is not representative application latency. A stable large mechanism/scaling improvement need not wait for a ceremonial p-value; a tiny selected gain needs more skepticism.

Repeated calls inside one process are not necessarily independent samples. Cache state, JIT warmup, GC, CPU frequency, thermal state and background load can correlate observations. Avoid claiming a confidence interval or significance merely because a library produces one. Use native statistical methods only with their assumptions and practical relevance understood. The bundled analyzer reports descriptive statistics, not inference or a pass/fail decision.

Protect failed, cancelled and timed-out observations. Report denominators and completion criteria. A comparison of only successful durations is conditional on success; it cannot establish faster service if the candidate drops more difficult work. Don't impute a timeout as its threshold and call it completed latency. Keep censored outcomes distinct.

## Separate exploration from confirmation

Use development workloads to learn. Retain the best validated incumbent and the reasons candidates lose. After choosing a finalist, compare it with a fresh baseline run on meaningful confirmation workloads/cases and fresh execution. This reduces winner's-curse and test-adaptation risk; it does not prove generalization. Random holdouts from the same weak generator can retain the same omissions.

Change data shape, scale, skew, state and interaction only where representative or contract-derived. Protect confirmation results from retroactive tuning. If an important new failure appears, repair the candidate and establish a new confirmation cutoff. If the evaluator was defective, preserve old results, correct the evaluator transparently and re-evaluate both candidates; do not force production code to satisfy an incorrect oracle.

## Fit the tool

Use the maintained profiler/benchmark for the language and runtime. Python timeit is for small snippets and normally suppresses GC; its best-repeat interpretation is not a service percentile. pyperf supports process-level repetitions and metadata but cannot make every JIT stabilize. C/C++ benchmarking must prevent unintended compiler removal while preserving deployed optimization flags. GPU timing must await completed device work at the appropriate synchronization boundary. Database measurements must account for plan, data cardinality, cache and network effects. See [execution contracts](execution-contracts.md).

Profile for diagnosis and benchmark for the final comparison; intrusive instrumentation can distort time. Do not alter global host settings, suppress security, install large toolchains or spend on remote infrastructure simply to beautify local results. Use a credible bounded fallback and state the exact lost guarantee if an unavailable tool prevents a required observation.

## Report the supported claim

Show before/after with units and conditions, not just a speedup ratio. State ratio direction: candidate/baseline below1 favors a lower-is-better metric; above1 favors a higher-is-better metric. Include sample counts, failures and relevant spread. Separate a hot-function result from application impact. Memory peak, energy, cost and reliability do not inherit a timing claim. A local result remains local until other environments or actual deployment are measured.

See [helper](helper.md) for supplied-data analysis and [research basis](research-basis.md) for dated sources. You can finish a useful local improvement with an honest scope limit; you cannot upgrade missing evidence with confident prose.
