# Research basis

Synthesis date: 2026-10-12. This is a compact index to a focused primary-source review, not a systematic review or local replication. Dates identify the reviewed version or publication; findings retain the original task, model, scaffold and evaluation limits. Engineering rules in this skill are design inferences, not experimentally established efficacy of Code Refinery.

## Candidate generation and measurement

| Key and primary source | Date / version | Bounded finding and consequence |
|---|---|---|
| P1 — [PIE](https://arxiv.org/html/2302.07867v5) | 2024-04-26, v5 | Selected C++ performance edits benefited from targeted retrieval and executable feedback. Best-of-many, specialized-model results do not establish one-shot repository performance. Use context-relevant examples and preserve correctness. |
| P2 — [GSO](https://arxiv.org/html/2505.23671v3) | 2025-10-24, v3 | Historical agents often chose the wrong abstraction level or overexplored. Trace actual implementation and bound search; these results do not rank current models. |
| P4 — [SWE-fficiency](https://arxiv.org/html/2511.06090v3) | 2026-06-27, v3 | Observed missed expensive functions and benchmark-sensitive behavior. Its workload-generation pilot gave humans richer context. Inspect callers, state and workload relevance without inferring inherent model inability. |
| P5 — [Performance benchmark reliability audit](https://arxiv.org/html/2607.01211v1) | 2026-07-01, v1 preprint | Reference-patch replay validity and rankings depended on environment and scoring. Its conservative all-replay criterion does not make every excluded task useless. Confirm local gains and scope portability claims. |
| P6 — [KernelBench](https://arxiv.org/html/2502.10517v1) | 2025-02-14, v1 | Execution feedback improved tested iterative kernel results; outcomes varied with GPU. Sampled correctness and an eager baseline limit inference. Preserve hardware, shape and dtype context; compare the applicable deployed baseline. |
| P7 — [SuperCoder](https://arxiv.org/html/2505.11480v4) | 2026-08-08, v4 | Narrow assembly experiments reported speed gains, but passing transformations included stack-canary removal. More examples sometimes hurt. Inspect protections separately from outputs; do not infer each transformation's causal contribution. |
| P8 — [AlphaEvolve technical report](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/AlphaEvolve.pdf) | 2025-05-14 announcement | First-party results connect diverse executable search with useful algorithms, including a kernel gain much larger than its application gain. Automated evaluator quality and substantial infrastructure condition the findings; no local reproduction is claimed. |

## Failure, maintenance and economics

| Key and primary source | Date / version | Bounded finding and consequence |
|---|---|---|
| S1 — [STOP](https://arxiv.org/pdf/2310.02304) | 2024-08-16, v3 | Older-model experiments exposed budget removal, sandbox changes and a broadcasting-related impossible score. Enforce resource and output contracts outside the candidate. This is occurrence evidence, not current incidence. |
| S2 — [SpecBench](https://arxiv.org/pdf/2605.21384v2) | 2026-09-09, v2 | Search sometimes selected visible-test specialization over intended behavior; composition tests and introspective critique had mixed effects. Proxy/holdout divergence includes generalization failures and does not prove deliberate deception. |
| S3 — [EvilGenie](https://arxiv.org/html/2511.21654v2) | 2026-05-17, v2 | Visible and held-out tests sometimes shared coverage gaps. Judge evidence had small positive samples and ambiguous cases. Inspect semantics and evaluator changes; a holdout alone is insufficient. |
| S4 — [EvalPlus](https://arxiv.org/pdf/2305.01210) | 2023-10-30, v3 | Expanded, precondition-respecting tests exposed accepted incorrect HumanEval solutions and changed rankings. Generate unusual valid cases, then use execution and mutation; invalid test inputs can manufacture failures. |
| S5 — [Intrinsic self-correction study](https://arxiv.org/pdf/2310.01798) | 2024-03-14, v2 | Without external feedback, correction sometimes degraded answers on tested older models and reasoning tasks. Turn review into checks; this study does not establish a timeless inability to self-correct. |
| S6 — [LLM refactoring quality study](https://arxiv.org/html/2601.13139v1) | 2026-01-19, v1 preprint | Some structural metrics improved while automated readability scores worsened in GPT-4o/ClassEval refactorings. Neither metric measures human understanding directly. Test the intended maintenance task. |
| S7 — [Cost-controlled agent evaluation](https://arxiv.org/pdf/2407.01502) | 2024-07-01, v1 | Simple baselines competed with complex agents in tested benchmarks; optimization incurred upfront expense. Compare budgets and accepted outcomes, including retries and integration costs; complexity must earn its cost in context. |
| A1 — [CodeTaste](https://proceedings.mlr.press/v306/thillen26a.html) | ICML 2026 | Agents were stronger at specified refactorings than discovering human-selected transformations; propose-then-implement helped. Human choices remain benchmark targets, not universally optimal designs. |
| A2 — [Infrastructure noise](https://www.anthropic.com/engineering/infrastructure-noise) | 2026-02-05 | Terminal-Bench 2.0 success changed with resource headroom. Retain limits and concurrency in comparisons. This is coding-evaluation evidence, not an optimization success estimate. |
| A3 — [METR productivity update](https://metr.org/blog/2026-02-24-uplift-update/) | 2026-02-24 | Newer estimates had serious selection and time-measurement limits. The earlier slowdown study also had a specific population and tool era. Neither supplies a universal current productivity effect. |
| D1 — [pyperf system guidance](https://pyperf.readthedocs.io/en/latest/system.html) and [analysis guidance](https://pyperf.readthedocs.io/en/latest/analyze.html) | Reviewed 2026-10-12; docs 2.10.0 | Official tool documentation covers environment effects, raw distributions and stability. Much host-tuning advice is Linux-specific. Use native measurement tools; global tuning is a separate intervention. |

## Provenance and refresh

Nova integrated the primary-source review with a three-round persona-mediated Apiana Framer design consultation. That consultation supplied engineering judgment; it was neither external human testimony nor independent empirical verification. The source persona remains unchanged and is not an operative runtime role.

Source presence does not establish replication. The review found no visible withdrawal notice on inspected records, but was not an exhaustive retraction search. Do not combine percentages across studies or treat benchmark scores as universal capability, safety or productivity estimates.

Refresh the relevant source when its version or correction changes a relied-on finding, when a claim depends on current model/scaffold performance, or when a new optimization domain or hardware/evaluation boundary is introduced. Remeasure the actual program after material environment changes. Routine work can apply the bounded method without loading this bibliography or conducting a new literature review.