# Analysis helper

Run with Python 3.10+ from this skill directory:

```console
python scripts/analyze.py compare examples/paired-samples.json
python scripts/analyze.py cost examples/cost-scenario.json
```

Both files are illustrative synthetic data. They do not record an executed experiment or actual bills. Copy an example, replace its assertions and observations with your own records, and preserve the original raw evidence separately.

The helper reads one UTF-8 JSON file (an optional UTF-8 BOM is accepted) and writes one JSON result to stdout. It does not execute programs, follow commands in data, inspect the environment, modify the input, look up prices, authenticate observations or choose a winner. Exit 0 means analysis performed. Invalid input, unreadable files and incorrect CLI usage return exit 2 and `{"error":{"type":"invalid_input","message":"..."}}` on stdout. Diagnostics are JSON too.

## Shared input rules

All objects reject unrecognized keys. Required keys must be present. `schema_version` is the integer `1`; `true` is not a version or a number. JSON duplicate keys are rejected at every depth. NaN, infinity, malformed JSON and floating literals that overflow or underflow the supported numeric range are rejected. Numeric measurements must be finite and representable as binary64; monetary amounts are nonnegative, and counts are nonnegative JSON integers. `1.0` is not an integer count. A boolean is never a numeric quantity.

Labels are required nonempty strings and baseline/candidate labels must differ. Metadata strings are trimmed, then compared case-sensitively without unit conversion or semantic inference. Missing, null or blank optional metadata means unknown; two unknowns do not match. IDs are trimmed before uniqueness checks. Empty objects can represent absent optional metadata, but other types cannot.

Arithmetic uses exact fractions of the parsed numbers' round-trip decimal representations, then emits finite JSON numbers. Floating input parsing and output retain binary64 precision limits; this is not arbitrary-precision accounting. An unrepresentable derived result is null with an explanation, never infinity or a fabricated zero. Integers retain their parsed value, subject to the finite-range validation. Error responses do not imply that any input was changed.

## `compare` input

One file represents one metric and workload cohort. Use separate files for different cohorts, metrics, units or boundaries; do not pool incomparable observations.

| Field | Type and meaning |
|---|---|
| `schema_version` | Required integer `1`. |
| `baseline`, `candidate` | Required side objects described below. |
| `direction` | Required `"lower"` or `"higher"`; which values are preferable for this metric. |
| `pairing_basis` | Optional string/null describing why paired IDs represent matched trial blocks. Missing/blank/null withholds paired ratios. |
| `data_use` | Optional `"confirmation"`, `"exploration"`, `"selection"` or `"unknown"`; default `"unknown"`. This is an assertion, not a check that samples were held out. |
| `observations` | Required array, possibly empty, of paired records described below. |

Each side accepts `label` (required nonempty string) and `conditions` (optional object/null). A conditions object accepts exactly `workload`, `environment`, `metric`, `unit` and `boundary`, each an optional string/null. For example, the boundary should state whether startup, data loading, warmup, transfers or retries are inside the measured interval. The helper checks only equality of these declarations, not their truth or adequacy.

Each observation requires exactly `id`, `baseline` and `candidate`. The ID is a nonempty string, unique across the file. Each side of an observation requires exactly `status` and `value`. Status is `"ok"`, `"error"` or `"timeout"`. An ok value is a strictly positive finite number. Error and timeout values must be null. Zero or negative successful measurements are invalid because the helper reports ratios; use another analysis method for signed or zero-valued metrics. An unobserved side cannot be fabricated as a timeout: retain that collection gap outside this paired-record schema.

```json
{"id":"block-1","baseline":{"status":"ok","value":100},"candidate":{"status":"timeout","value":null}}
```

## `compare` output

`analysis` is `"compare"`; `schema_version`, `direction` and `data_use` accompany it. `comparability` contains an overall status and per-field baseline/candidate values and statuses. A known difference makes the overall status `"mismatch"`, even when another field is unknown. Otherwise any missing field makes it `"unknown"`; only five supplied equal fields yield `"matched"`.

`pairing` contains `status` (`"asserted"` or `"unknown"`), `basis` and `verified:false`. Pair IDs alone never establish pairing. Ratios require matching conditions and a nonempty pairing basis. These gates establish eligibility for descriptive arithmetic, not experimental validity.

`baseline` and `candidate` each contain `label`, status `counts` (`ok`, `error`, `timeout`) and `successful_values`. Statistics contain `count`, `median`, `minimum`, `maximum` and `range` (maximum minus minimum). The even-count median averages the two central values. Empty sets have count zero and null statistics. `unavailable_reasons` maps each unavailable statistic name to its explanation: no eligible observations for empty sets, or an output-range limit for an unrepresentable derived result. It is empty when every statistic is available. An exact zero range remains numeric zero without an unavailable reason. Each side's successful-value summary uses all its successful records, so the two summaries can have different surviving blocks. Do not infer a gain from survivor medians while ignoring failures.

`ratios` contains the same statistics, `definition:"candidate/baseline"` and an explicit direction-dependent interpretation. Each included value is computed within a pair; the reported median is the median of those ratios, not the ratio of the two side medians. Below 1 favors the candidate on a lower-is-better metric; above 1 favors it on a higher-is-better metric. Neither is an adoption decision or a correctness check.

`observations` retains every supplied paired record in input order, including error/timeout records. Each adds `included_in_ratio`, `candidate_over_baseline` (number/null) and `exclusions` (array of reasons). Unmatched/unknown conditions, unknown pairing, either-side failure or unrepresentable ratios exclude a pair; nothing is silently dropped. IDs/metadata follow the trimming rule above; measurement values and statuses are preserved.

`limitations` always distinguishes supplied assertions from verified evidence and descriptive arithmetic from inference. It also exposes failure/timeout survivors, unknown/mismatched conditions, absent pairing and data not declared confirmation. Fewer than five eligible pairs triggers a sparse-sample note. Five is only a display heuristic: reaching it does not establish adequate power, stability or certainty. There are no p-values, confidence intervals, bootstraps, automatic outlier removal or automatic winner.

In the illustrative example, both sides have three successful values; the incumbent also has one error and the candidate one timeout. Only two pairs contribute ratios (0.8 and 0.75), with median 0.775. This does not establish a reliable gain.

## `cost` input

| Field | Type and meaning |
|---|---|
| `schema_version` | Required integer `1`. |
| `baseline`, `candidate` | Required alternative objects described below. |
| `one_time_cost` | Optional object/null with optional `currency` (string/null), `optimization` and `integration` (nonnegative numbers/null). Missing components remain unknown. Explicit zero means a known zero, not missing work. |
| `future_accepted_volume` | Optional nonnegative integer/null. A future count of accepted outcomes, not attempted calls. |

Each alternative accepts exactly the following fields:

| Field | Type and meaning |
|---|---|
| `label` | Required nonempty string. |
| `currency` | Optional string/null; identical currency designators are required for savings. No exchange-rate conversion. |
| `scope` | Optional object/null described below. |
| `quality_floor` | Optional object/null with `definition` (optional string/null) and `status` (optional `"met"`, `"not_met"` or `"unknown"`, default `"unknown"`). The definition identifies the same acceptance standard across alternatives. |
| `recurring_cost` | Required object described below. |
| `attempted` | Required nonnegative integer/null for the supplied period/cohort. |
| `accepted` | Required nonnegative integer/null; cannot exceed a known attempted count. |

`scope` accepts exactly `workload`, `accepted_unit`, `period` and `boundary`, each optional string/null. State a comparable period/cohort and recurring-cost boundary. Define what one accepted outcome means. Identical text cannot establish that workload mixes, service quality or accounting actually match.

`recurring_cost` accepts exactly these fields:

| Field | Type and meaning |
|---|---|
| `total` | Required nonnegative number/null. Total recurring cost for the whole attempted cohort, including unsuccessful work and retries, not merely the successful requests. |
| `complete` | Optional true/false/null. Only true asserts that the supplied total covers every required cost component. |
| `includes_failures_and_retries` | Optional true/false/null. Only true asserts their inclusion. |
| `unknown_components` | Optional array of nonempty strings, default empty. Any listed unknown component makes full cost unknown even if `complete` says true. |

A partial amount may remain in `total`, but it does not become a full-cost figure. Unknown total, incomplete costs, absent failure/retry inclusion or any unknown component makes full recurring cost null with reasons. Zero is valid only as an explicitly supplied complete zero cost.

## `cost` output and arithmetic

`analysis` is `"cost"`. `comparability` uses the same overall/per-field status structure as compare, across currency, the four scope fields and the quality-floor definition. Each alternative retains its label, currency, scope, quality floor, attempted/accepted counts and recurring-cost assertions (`supplied_total`, `complete`, `includes_failures_and_retries`, `unknown_components`).

`full_recurring_cost` and `cost_per_accepted` are quantity objects with `value` (number/null) and `reason` (string/null). Cost per accepted outcome is full recurring cost divided by accepted count. It additionally requires known attempted and accepted counts and accepted > 0. The attempted count is retained to expose failed-work denominators, never substituted for accepted count. A local cost-per-accepted value may be calculated for an unqualified quality floor; that status remains visible and cross-alternative savings are withheld.

`comparison_qualified` is true only when metadata matches, both alternatives assert that their same defined quality floor is met, and both cost-per-accepted quantities are available. `comparison_blockers` supplies reasons otherwise. This flag describes eligibility for the supplied-assumption comparison, not actual route eligibility or verified quality.

`recurring_saving_per_accepted` is baseline cost per accepted outcome minus candidate cost per accepted outcome. It is available only for a qualified comparison. Zero and negative savings are reported honestly. `one_time_cost` retains the supplied fields and adds `total`, the sum of optimization and integration cost, available only when both are known and all recurring/one-time currencies agree.

`net_saving_at_future_volume` is recurring saving per accepted outcome times future accepted volume, minus total one-time cost. It requires all those quantities, and may be negative. No discounting, taxes, growth, capacity limits or changing marginal costs are modeled.

`break_even_accepted_outcomes` is the smallest whole accepted-outcome count at which cumulative recurring savings cover one-time cost: the ceiling of one-time cost divided by strictly positive recurring savings. Known zero one-time cost yields zero when recurring savings are positive. Equal or worse recurring cost yields null with a no-positive-break-even reason. Unknown inputs or mismatch yield null with the relevant reason. There is no infinite or zero substitute for unknown break-even. `future_accepted_volume` is not needed to compute the threshold itself.

All three saving/break-even outputs are quantity objects (`value`, `reason`). `future_accepted_volume` is retained as supplied or null; a missing volume is explained in the net-savings reason. `limitations` states the unverified assumptions and linear-volume model. The helper does not reconcile invoices, price providers, establish quality or decide adoption. Complex route economics should use an appropriate existing capability if available; this arithmetic remains usable on its own.

The illustrative cost example yields 0.15 versus 0.10 USD per accepted outcome, 0.05 USD recurring savings, 200 USD one-time cost, break-even at 4,000 accepted outcomes and 300 USD net savings at 10,000 future accepted outcomes. The candidate has more attempts for the same accepted count; all their assumed recurring charges are included. These are supplied scenario calculations, not measured savings.