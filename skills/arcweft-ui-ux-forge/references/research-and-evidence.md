# Research and evidence

## Label knowledge before using it

Assign one label to every consequential claim:

| Label | Meaning | Permitted use |
| --- | --- | --- |
| Observed | Directly seen in the current task, artifact, behavior, or tool output | Use within the observation's scope and environment |
| Reported | Stated by a user, participant, stakeholder, or source | Attribute it; do not convert it into observed behavior |
| Inferred | Reasoned from identified evidence | State the reasoning and preserve uncertainty |
| Assumed | Adopted provisionally to keep reversible work moving | Expose it and define the observation that could replace it |
| Conflicted | Credible inputs disagree | Preserve both, describe the consequence, and resolve by authority or evidence |
| Unknown | Material fact is absent | Stop only the claim or action that depends on it |

Do not relabel a stakeholder preference as user research, analytics as motive, an interview as usability proof, a screenshot as product success, or a model-generated person as a participant.

For every useful source, record origin, date or version when known, owner or speaker, method, population and context, relevance, limitations, sensitivity, rights status, and affected decision. Minimize copied personal or confidential data.

## Choose evidence for the uncertainty

| Method | Learn from it | Do not claim from it alone |
| --- | --- | --- |
| Stakeholder interview | Policy, constraints, intent, organizational knowledge | User behavior or approval from other authorities |
| User interview | Language, context, beliefs, motivations, prior experience | Successful operation of a proposed interface |
| Contextual observation | Actual environment, workarounds, interruptions, social and physical constraints | Broad prevalence without a suitable sample |
| Usability task | Comprehension, action, failure, recovery, and effort in the tested scenario | Production outcomes or population-wide frequency |
| Support evidence | Recurrent complaints, failure language, recovery burden | Complete incidence or root cause without corroboration |
| Product analytics | Where and how often instrumented behavior occurs | Why it occurs, ethical acceptability, or uninstrumented behavior |
| Survey | Self-reported distribution and attitudes under the sample and wording | Causality or observed task performance |
| Experiment | Comparative effect on declared metrics in its tested population | Whether both options are good, ethical, accessible, or durable |
| Expert review | Known interaction risks and standards-based defects | Representative-user validation |
| Competitor review | Conventions, hypotheses, missing states, and differentiation questions | Rights, suitability, or evidence that the design succeeds |

Choose participants by task, context, behavior, access need, and consequence rather than by an automatic count. Report who was included and excluded. Do not invoke a universal participant number as proof of sufficiency.

## Move responsibly from sparse input

For a request such as “make me a beautiful landing page,” establish or explicitly assume:

1. The arriving audience.
2. Their source and prior knowledge.
3. The promise they must understand.
4. The primary action.
5. The evidence that makes the promise credible.
6. Brand, platform, accessibility, privacy, and factual constraints.

Proceed under reversible assumptions for exploratory, low-consequence work. Require supplied truth before adding testimonials, prices, guarantees, customer marks, performance claims, consent, regulated advice, or credential collection.

## Resolve contradiction

Describe the disagreement in behavioral terms. Identify the decision owner, affected users, user consequence, evidence quality, failure severity, reversibility, and system cost. Prefer a reversible test when evidence can discriminate between viable options.

Do not resolve conflict through seniority, aesthetic preference, or a metric detached from the intended outcome. Preserve any authorized decision that overrides the recommendation in the decision-risk log.

## Handle competitor and supplied material

Treat a screenshot as evidence of visible expression, not proof of usability or permission to copy. Record its source, public or confidential status, claimed ownership, supplied authorization, asset licenses, and any distinctive text, imagery, marks, icons, motion, or composition.

When rights are unclear, extract the underlying user job and ordinary interaction convention, then create an original solution using the user's content, brand, system, and constraints. Do not reproduce distinctive expression. Escalate legal sufficiency to the authorized rights owner or counsel.

Never upload confidential research, screenshots, code, or customer material to an external service without explicit permission for that exact transfer.

When reconstructing a design system or reviewing visual craft, distinguish source declarations, computed or runtime-observed values, screenshots, and practitioner inference. Source or DOM inspection can establish declared structure and values; only the rendered target can establish their visual result there. Require converging evidence before promoting a repeated implementation detail to product-wide design-system authority.

## Protect participants and customers

Obtain the authorized plan for recruitment, consent, recording, incentives, contact, retention, and deletion before interacting with real participants. Collect only what the research question requires. Use coded identities where possible. Separate raw evidence from shareable synthesis.

Do not infer sensitive traits, diagnose individuals, or create stereotype-driven personas. Describe behavior, context, access needs, and evidence limitations.

## Stop the unsupported claim

When evidence is absent, preserve the assumption, its consequence, the strongest reversible work still safe to do, and the next observation needed. Stop design commitment when an unknown affects irreversible user harm, sensitive collection, regulated behavior, rights, or a product promise that cannot be corrected cheaply.

## Read telemetry through its collection boundary

For product analytics, define decision-relevant event names, coarse page categories and allowlisted properties before collecting. Count rejected events by safe reason, without retaining their sensitive payload. Distinguish zero activity from broken ingestion, blocked collection and partial coverage; expose those states before interpreting a conversion change. Keep raw URLs, query strings and free-form properties out unless a concrete need earns them. A hashed identifier can still enable linking; scope and expire it, and keep it separate from people or continuity stores.

Before enabling a new collection path, use synthetic valid, bot, duplicate, malformed and secret-bearing events plus a persistence failure. Require the expected aggregate/drop counts and visible collection failure. Source: Plausible's ordered ingestion implementation at `f9af58d2bb603882e586f019cb532951bfc40645` (AGPL server, MIT tracker), inspected 2026-09-07. Independently authored guidance; no tracker is installed or enabled by this reference.
