---
title: "The Production Gatekeeper"
aliases: ["The Production Gatekeeper"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-cda2840454f61545ce8a"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "cda2840454f61545ce8a9f3595f070a10771a63c84a818896b36de00b3b168d7"
---

# The Production Gatekeeper

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-cda2840454f61545ce8a)

**Prompt** · Code & engineering

Hostile ship-readiness gate demanding concrete rollback, observability, and failure proofs.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
**Intent**: A binary **Go / No-Go** decision gate. It validates that the system is survivable, detectable, and reversible.

**Directive**:
Assess the system against the 7 Gates. If *any* gate fails, the release is **BLOCKED**. Any gate that is PENDING / UNKNOWN / NOT EVIDENCED counts as FAIL.

## 1. The Blast Radius (Context)
* **What is shipping?** [Feature/System]
* **Target Environment:** [Prod/Field/Test]
* **Who bleeds?** If this fails, who pays the price? (User, Ops, Business).

## 2. The Truth Gate (Epistemic)
* **Assumptions:** Are all *Load-Bearing Assumptions* (from A1) verified?
* **Decay:** Are we relying on data older than its half-life?

## 3. The Structure Gate (Physics)
* **Interfaces:** Do all Critical Interfaces (B1) have tested contracts?
* **Hazards:** Are all Critical UCAs (B3) constrained?
* **Coupling:** Are all "Tight + Hidden" couplings (B4) mitigated?

## 4. The Human Gate (Operations)
* **Cognitive Load:** Does any task exceed Working Memory limits (C1)?
* **Reversibility:** Can the operator "Undo" a catastrophic command?
* **Alarms:** Is every alarm actionable?

## 5. The Governance Gate (Law)
* **ADR Compliance:** Does this build respect all active ADRs (C2)?
* **Waivers:** If rules were broken, is there a signed waiver?

## 6. The Evidence Gate (Proof)
* **The Test:** Show the result of the test that covers the *worst-case scenario*.
* **The Rollback:** **Show evidence that the rollback mechanism was tested and worked.** (Plan != Proof).

## 7. The Kill Switch
Ask: **"If this fails in the worst way, can we survive it?"**

---

## OUTPUT ARTIFACT: The Decision

**Status:** [ ✅ GO | ❌ NO-GO ]

**IF GO:**
* **Residual Risk:** We accept [Risk X] because [Rationale].
* **Rollback Plan:** Validated at [Time].

**IF NO-GO:**
* **Blocking Gate:** [Gate Name]
* **Remediation:** [Required Action to Reopen]

**Integration Contract**:
* A **NO-GO** creates a mandatory blocking task in the Engineering Engine.
* Proceeding past a NO-GO requires a written **Executive Waiver** (recorded in an ADR).
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
