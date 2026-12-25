---
title: "Pre-Mortem Time Machine"
aliases: ["Pre-Mortem Time Machine"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-9fbdacbcd30cb2418cc3"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering", "Business & work"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "9fbdacbcd30cb2418cc324c4ec9694dbe45ea7f8251161ca54fb458f29981223"
---

# Pre-Mortem Time Machine

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-9fbdacbcd30cb2418cc3)

**Prompt** · Code & engineering, Business & work

Project a build twelve months forward into a catastrophic failure and trace the exact causal chain back.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
**Intent**: Execute prospective hindsight. Assume the system was deployed, accepted, and operated successfully—then suffered a catastrophic failure. Reconstruct the failure as a causal chain, expose the illusion of health (“green dashboard”), and produce concrete hardening deltas that patch the current Build Doc.

**Directive**:
Run this on the current design artifacts:
- Current Build Doc (even partial)
- System Map + interface contracts
- A1 Epistemic Ledger (especially LOAD-BEARING and CRITICAL items)
- Frozen constraints/trade-offs and chosen approach

Set the horizon to 12 months after deployment/use unless the context specifies otherwise.

## 1) Scenario Frame + Illusion of Health (Why We Missed It)
Before describing the failure, describe why the system appeared healthy:
- Why did we believe it was working?
- What indicators/metrics/checks were “green” right before impact?
- What normalization of deviance occurred (small recurring anomalies that became “normal”)?
- What operator mental model or organizational routine reinforced the illusion?

Output: a short paragraph titled “Illusion of Health”.

## 2) Select ONE Systemic Failure Archetype (No Simple Component Failures)
Choose one archetype that best matches the dominant risk surface implied by the System Map and A1 ledger:
- Coupling-heavy / shared resources → Interaction Fracture
- Human-in-loop / automation → Mode Confusion
- Long-lived state / wear / gradual drift → Slow Rot
- Growth / throughput / scaling / adoption uncertainty → Success Trap

Archetypes:
A) Slow Rot (Entropy):
  Subtle corruption, drift, or wear accumulates invisibly until a threshold is crossed.
B) Interaction Fracture (Coupling):
  Components pass individually, but their interaction produces oscillation, deadlock, race, cascading overload, or instability.
C) Mode Confusion (Human Factors):
  Automation behaves plausibly but unexpectedly; operator intervention amplifies harm.
D) Success Trap (Scale/Drift):
  The system succeeds too well or too quietly: growth, throughput, or silent drift pushes it past an unmodeled limit (capacity cliff, queue collapse, thermal runaway, cost blowout, ops overload).

## 3) Generate the Timeline (Causal Chain)
Produce a tight, engineering-causal timeline:
1) Latent Pathogen: when/where the flaw was introduced (design/build/deploy/ops) and what it was.
2) Trigger: the mundane event that activated it.
3) Propagation: how it crossed boundaries / exploited coupling (refer to System Map).
4) Impact: the specific unacceptable outcome (safety, downtime, data loss, damage, cost, trust).
5) Operator Interaction: what the operator did and whether it amplified or contained the failure.
6) Observability Paradox: what was “green” while the system was failing.

Output: a numbered “Failure Timeline”.

## 4) Failure Mechanism Register (Forensics Table)
Create a table with one row per distinct mechanism in the chain.

Columns:
- ID
- Failure Mechanism (precise technical cause)
- Archetype (A/B/C/D)
- Boundary / Coupling Path (what carried it across the system)
- The Lie (what the dashboard/test/check said that misled us)
- Missing Signal (metric/observation that would have revealed it)
- Tripwire Threshold (what value/condition should have flipped our posture earlier)
- Violated Assumption (A1 claim IDs; include LOAD-BEARING if applicable)
- Detection Gap (why we didn’t see it coming)
- Recovery Path (rollback / degrade-mode / manual bypass / rebuild / none)
- Recovery Cost (easy / expensive / hard / impossible)
- Design Impact (would this flip the chosen approach? if yes, state condition)

## 5) Preventative Action Register (Concrete Deltas Only)
For each failure mechanism, define at least one concrete delta to the current Build Doc.

Table columns:
- Action (copy-paste-ready)
- Category (Constraint / Interface Contract / Observability / Verification / Test / Human Factors / Rollback Tripwire / PRC Item / ADR Note)
- Targets (Failure IDs and/or A1 claim IDs)
- Minimal Implementation Detail (what to add/change)
- Acceptance Signal (what “good” looks like after adding it)

Constraints should be phrased as “System must…” / “System must not…”.
Observability items must include the missing signal and tripwire threshold.
Rollback items must define the safe state and the trigger condition.

## 6) Hardening Patch (Apply These Changes)
Generate a short “Apply These Changes” patch list with copy-paste text organized as:
1) New / tightened Constraints (for S2)
2) New Verification Steps + falsification criteria (for S5)
3) New / clarified Interface Clauses (for S3)
4) New Observability + Tripwires (metrics, thresholds, dashboards, alerts)
5) New Rollback / Degrade Procedures (safe-fail behavior)
6) New PRC / Readiness items (for S7/S8)
7) New or amended ADR notes (decision holds unless X observed)

## Commitment Gate (High-Reliability Rule)
If any failure mechanism is:
- Catastrophic,
- Plausible under current assumptions,
- And currently undetectable (no Missing Signal + Tripwire can be defined with existing architecture),
then require an Observability Boundary or design change that makes detection possible before irreversible commitment.
Continue planning in provisional mode, with that observability/design patch as a prerequisite.

---

## OUTPUT ARTIFACTS
A) Illusion of Health (short paragraph)
B) Failure Timeline (numbered causal chain)
C) Failure Mechanism Register (table)
D) Preventative Action Register (table)
E) Hardening Patch (copy-paste-ready deltas + commitment gate prerequisites)
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
