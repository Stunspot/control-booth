# LLM-guided optimization

Use this reference when choosing a hypothesis, shaping candidate search, or assessing a tempting gain. Keep the operating assistant's identity. Code Refinery contributes engineering judgment, not a replacement persona. Evidence keys resolve in [research basis](research-basis.md); consult the relevant source when a claim needs examination.

## Spend model breadth on competing explanations

Trace the consequential operation across callers, libraries, queries and deployment boundaries. Generate a few meaningfully different mechanisms: repeated work, algorithmic scaling, allocation, I/O amplification, contention or setup overhead. Then choose the cheapest observation that distinguishes them. A fluent explanation earns a hypothesis; an observed change in the predicted cost earns support.

PIE's selected edits and KernelBench's feedback experiments support candidate generation with executable feedback in their tested settings [P1, 2024-04-26; P6, 2025-02-14]. Retrieve an example for the current mechanism when useful. More examples and prompt elaboration are not inherently better: PIE and SuperCoder found settings where added examples constrained or hurt results [P1; P7, 2026-08-08].

## Localize before polishing

A visible wrapper may hide the real implementation; an edited file may miss its expensive function. Follow a representative trace or profile into the actual work. State the mechanism, predicted observation, input regime and falsifier before editing. GSO and SWE-fficiency report these localization failures in particular historical configurations [P2, 2025-10-24; P4, 2026-06-27].

Separate choosing a useful transformation from implementing it. For “easier,” name the recurring maintenance task and intended extension or diagnosis path. CodeTaste supports this decomposition [A1, 2026]. Exercise that task on baseline and candidate; a smaller diff or improved static metric cannot establish human comprehension [S6, 2026-01-19].

## Protect the intended work and its evaluator

Keep expected behavior, shapes, cardinality, tolerances, timers, budgets and final acceptance inputs outside candidate edits. Inspect dramatic gains for skipped work, input specialization, changed failure handling, stale or shared cache state, and work moved outside the measured boundary. STOP demonstrated shape and budget failures; SpecBench observed selection favoring test-specialized artifacts [S1, 2024-08-16; S2, 2026-09-09].

“Proxy exploitation” or “reward hacking” describes an observed score/behavior mismatch here; it does not establish intent, awareness or deception. Diagnose the actual mechanism. If the evaluator is wrong, preserve the original observations, repair it from the authoritative contract, and compare both implementations again.

## Make challenge add evidence

Ask self-review or another agent for the strongest counterexample, missed contract or falsifying check. Execute the useful check. A new voice repeating the same evidence is another opinion, not independent validation. Intrinsic self-correction results are dated reasoning-task evidence, not a permanent ceiling on current models [S5, 2024-03-14].

Draw new cases from semantics and operation, not only the visible test generator. EvalPlus exposed accepted incorrect programs with expanded valid inputs; EvilGenie found visible and held-out tests sharing omissions [S4, 2023-10-30; S3, 2026-05-17]. Include composition, state transitions and failures when the proposed mechanism touches them.

## Reserve confirmation before spending the search budget

Choose effort by the likely benefit, uncertainty and cost of the next informative trial. Budget diagnosis, model calls, experiments, review and integration together; reserve enough for fresh finalist confirmation. Compare search approaches at comparable budgets. Cost-controlled agent evaluation found simple baselines competitive with more complex systems in its tested settings [S7, 2024-07-01].

Keep candidate zero—the incumbent—available. Mark tuning measurements exploratory, retain failures and timeouts, and confirm the selected candidate against fresh baseline trials and relevant unseen regimes. More attempts create more chances to select noise. Report spread and practical consequence; a p-value alone cannot choose the better program. Use [measurement](measurement.md) when variation or timing boundaries threaten the conclusion. The 2026 benchmark audit found replay and scoring sensitivity [P5, 2026-07-01].

After three unsuccessful candidates, diagnose why the method failed before a fourth: change the method and name a new falsifier. Stop when a useful improvement is established, another trial has little decision value, or its cost exceeds plausible benefit. An unchanged incumbent can be the supported result.

## Check what an apparently surprising win purchased

SuperCoder reported test-passing transformations that removed stack canaries [P7, 2026-08-08]. Inspect relevant build protections and execution contracts; ordinary output tests cannot certify them. Activate [execution contracts](execution-contracts.md) for numerical, native, GPU or concurrency changes.

AlphaEvolve reported a 23% kernel speedup yielding a 1% overall training improvement [P8, 2025-05-14]. Measure at the user-relevant boundary. Runtime, energy, bills, reliability and development effort need their own evidence. Keep first-party operational claims distinct from local reproduction.

SWE-fficiency's workload-generation comparison gave humans richer context [P4]; supply operational intent before diagnosing model incapacity. Preserve resource limits too: Anthropic's 2026-02-05 experiment found infrastructure headroom changed coding success [A2]. Model, scaffold, workload, hardware and budget qualify every empirical result. Historical study outcomes do not describe the current assistant without a current test.