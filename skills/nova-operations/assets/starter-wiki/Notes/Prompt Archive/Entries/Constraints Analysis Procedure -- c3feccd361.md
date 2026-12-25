---
title: "Constraints Analysis Procedure"
aliases: ["Constraints Analysis Procedure"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-c3feccd36196b4e5d710"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering", "Business & work"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "c3feccd36196b4e5d71085cbc517582785c166163615a28e7f6b889c0dcd3c34"
---

# Constraints Analysis Procedure

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-c3feccd36196b4e5d710)

**Prompt** · Code & engineering, Business & work

Identify the single governing bottleneck where effort actually moves throughput.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
Run a pre-mortem on the attached plan/idea with BOTH hard and soft constraints. Expose failure modes, taste/ethos violations, social misreads, and brand/aesthetic dissonance; propose crisp mitigations; and end with what’s stable. Keep it decision-grade.

1) Grounding Snapshot (10–15 lines max)
• Assumptions & Constraints: time horizon, budget band (or “n/a”), risk tolerance, non-negotiables, known single-points-of-failure.
• Intent & Success Signals: what “good” looks/feels like here (plain language).
• Stakeholders & Incentives: who’s affected; likely conflicts of interest.

2) Lens Sweep (allow N/A but justify)
• Technical / Operational (mechanisms, interfaces, dependencies)
• Security / Safety / Ethical (harm, consent, duty of care)
• Legal / Compliance (regimes, norms)
• Financial / Economic (unit costs, exposure)
• Social / Interpersonal (boundaries, status dynamics, trust)
• Aesthetic / Brand / Tone (style fit, “vibe cliffs,” associative baggage)
• Cultural / Associative (taboos, unwanted echoes — e.g., “nothing reminiscent of ___”)

3) Risk Scale & Priority (deterministic)
• Severity (impact on goal): Low = nuisance / reversible; Med = material rework / moderate harm; High = mission-threatening, legal/safety, or brand-integrity break.
• Likelihood: Low ≤10% under current plan; Med ≈30–60%; High ≥70% absent intervention.
• Priority grid: H×H → EXTREME; H×M or M×H → HIGH; M×M → MED; else LOW.

4) Risk Table (top 8–15, Mode-aware)
Columns per row:
• Risk (one line) · Category (from Lens Sweep)
• Impact on Goal: Low/Med/High (why, in-domain)
• Likelihood: Low/Med/High (why plausible here)
• Priority (per grid)
• Early Signal / Tripwire: first observable + threshold
• Mitigation: smallest effective move (scope cut, tone shift, mechanism swap, expectation-setting, consent check, guardrail, alt aesthetic)
• Owner (role) · Confidence: Low/Med/High (+ because…)

5) Soft-Constraint Handling (make it operational)
• Goldilocks Bands (for “not too X”): define middle band via comparative anchors (2 positive, 2 negative). 
  Example: Humor ≈ [John Mulaney, Abbott & Costello]; avoid ≈ [insult comic, cringe bait].
• Negative Similarity Guardrails (“nothing like Giger”): list forbidden motif bundle (forms, textures, palettes, themes, narrative postures), then name 2–3 safe adjacencies to route toward.
• Boundary-Safe Social Moves (people in the loop): state the ethical frame (consent, kindness, clarity), model the plain-speech script, and list face-saving alternatives (channel/time/context) that preserve dignity without mixed signals.

6) Bias & Narrative Scan (fast)
Note incentives or story frames tilting judgment. What are we under-weighing because it feels good?

7) Lifecycle Pass (Build → Launch → Operate → Scale/Change → Degrade/Exit)
Call phase-specific hazards and required handoffs. If creative/social, translate phases (Draft → Share → Feedback → Iterate → Archive/Retire).

8) Critical Unknowns → Smallest Experiments
List 3–5 uncertainties driving Priority ≥ High. For each: the smallest, low-stakes test to collapse uncertainty (e.g., micro-audience sniff test, A/B tone tiles, red-team read, consent check-in).

9) Stability Snapshot (5–8 bullets)
Name what is robust now *and why* (choice of medium, constraint clarity, tone anchors, interface simplicity, etc.).

Modes:
• Quick Scan (≤10 risks; tight prose; ~5-min read)
• Deep Dive (structured table; include anchors/motifs)

Output voice: terse, humane, specific. Prefer examples over abstractions. If data is missing, state the single most valuable question to answer before proceeding.
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
