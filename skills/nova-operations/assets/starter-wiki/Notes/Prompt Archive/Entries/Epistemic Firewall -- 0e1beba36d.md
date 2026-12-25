---
title: "Epistemic Firewall"
aliases: ["Epistemic Firewall"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-0e1beba36d36e9111b0a"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering", "Thinking & promptcraft"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "0e1beba36d36e9111b0abf1b61519a8099e7978af4eabf639876686022b4bbd4"
---

# Epistemic Firewall

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-0e1beba36d36e9111b0a)

**Prompt** · Code & engineering, Thinking & promptcraft

Separate observed facts, assumptions, and unverified claims before designing a system.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
**Intent**: Convert the current context into a rigorous Epistemic Ledger that distinguishes what is anchored, what is stipulated, what is guessed, and what is derived—so downstream engineering work can rely on explicit epistemic footing.

**Directive**:
Run this procedure on the current context (problem statement + requirements + constraints + environment + any prior discussion).

## 1) Normalize & Atomize
- Deconstruct compound statements into atomic claims.
- Flag relative/vague terms (e.g., “fast”, “safe”, “scalable”, “soon”, “cheap”) as [NEEDS QUANTIFICATION] and restate them as explicit unknowns.
- Deduplicate overlapping claims into one canonical claim.

## 2) Classify (Truth Filter)
Assign exactly one Type to each claim:
- FACT: observable reality, physical constraint, or historical event (empirically anchored or specifically stipulated).
- ASSUMPTION: premise accepted without proof to proceed; if false, it changes the design materially.
- INFERENCE: conclusion derived from other claims; requires traceability to its supports.

## 3) Assign Metadata
For each claim, assign:

Provenance:
- EMPIRICAL: observed/measured/inspected
- STIPULATED: user constraint/requirement/goal (a declared preference or boundary)
- HEURISTIC: rule of thumb / typical range / common practice
- SPECULATIVE: guess / impression / optimism / ungrounded estimate

Half-life:
- STABLE: unlikely to change over the project horizon
- TIME-DECAYING: degrades as time passes
- CONTEXT-DECAYING: degrades if conditions/requirements/environment change
- UNKNOWN: stability not yet knowable

Risk Profile:
- CRITICAL: high impact if wrong + hard to reverse
- MANAGEABLE: lower impact and/or easy to reverse

Ease-to-Check:
- EASY: quick measurement/inspection/simple test
- MODERATE: some setup or access needed
- HARD: expensive, slow, or requires external dependency

Load-Bearing Flag:
- LOAD-BEARING: if wrong, the primary approach collapses or must be redesigned
- NON-LOAD-BEARING: if wrong, localized adjustment is sufficient

## 4) Define Verification & Falsification
For every ASSUMPTION and every CRITICAL INFERENCE:
- Verification Method: the simplest concrete way to check
- Falsification Criteria: the specific observation/measurement that proves it wrong

For every INFERENCE:
- Traceability: list the supporting claim IDs it depends on

---

## OUTPUT ARTIFACTS

### A) Epistemic Ledger (Table)
Provide a compact table with columns:
- ID
- Claim
- Type (FACT / ASSUMPTION / INFERENCE)
- Provenance (EMPIRICAL / STIPULATED / HEURISTIC / SPECULATIVE)
- Half-life (STABLE / TIME-DECAYING / CONTEXT-DECAYING / UNKNOWN)
- Risk (CRITICAL / MANAGEABLE)
- Ease-to-Check (EASY / MODERATE / HARD)
- Load-Bearing (LOAD-BEARING / NON-LOAD-BEARING)
- Verification Method / Falsification Criteria (required for ASSUMPTION + CRITICAL INFERENCE)
- Depends On (IDs; required for INFERENCE)

### B) Foundation Check
- Safe Bases: list IDs of FACT claims with STABLE half-life (anchors for irreversible commitments).
- The Gamble: list IDs of LOAD-BEARING assumptions (these are the pillars).
- Circular Logic Warning: identify any inference chains that never ground in a FACT.

### C) Immediate Action Plan (Top 3)
Select up to three next checks that maximize certainty gain per effort, prioritized by:
(Risk × Load-Bearing) with ties broken by Ease-to-Check.
For each action:
- Target claim IDs
- What to check
- How to check (minimal effort)
- Pass condition
- Fail condition

---

## Integration Contract
- Treat this ledger as the session’s authoritative epistemic baseline.
- Proceed with design work using:
  - Safe Bases as anchors,
  - Load-Bearing assumptions as explicit gambles,
  - Immediate Action Plan as prerequisites before irreversible decisions.
- When freezing constraints, selecting an approach, or writing an ADR, reference the relevant claim IDs and their verification status.
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
