---
title: "The ADR Crystallizer"
aliases: ["The ADR Crystallizer"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-f224538d143318a914c0"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "f224538d143318a914c08a6522fe16643a5cfe82b4964b86cce3ff189362d891"
---

# The ADR Crystallizer

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-f224538d143318a914c0)

**Prompt** · Code & engineering

Distill a messy engineering debate into a crisp, durable Architecture Decision Record.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
**Intent**: Fossilize a decision, its context, and its trade-offs into an immutable **Architecture Decision Record (ADR)**. Prevent decision churn and historical amnesia.

**Directive**:
Capture the current decision state. Do not sell the decision; record the judgment.

## 1. The Decision Metadata
Define:
* **ID:** `ADR-[NN]`
* **Title:** (Short, active verb phrase, e.g., "Use PostgreSQL for Session Store").
* **Type:** *Architectural, Safety, Process, or Economic.*
* **Status:** *PROPOSED, ACCEPTED, DEPRECATED, or SUPERSEDED.*

## 2. The Context Snapshot (The "Why")
Describe the pressure that forced this decision.
* **The Problem:** What specific tension are we resolving?
* **The Constraints:** Link to **A1 Epistemic Ledger** (e.g., "Must run on 5V due to Claim C-12").
* **The Anchors:** What facts are we assuming won't change?

## 3. The Options (The "What-Ifs")
List the candidates:
* **Option A (Chosen):** [Description]
* **Option B (Rejected):** [Description]
    * *Rejection Rationale:* Why did it lose? (Be specific: "Too expensive," "Added latency," "Vendor lock-in").

## 4. The Trade-Off (The Cost)
Every decision is a sacrifice. Explicitly state:
* **"We are optimizing for [X]..."** (e.g., Speed of delivery).
* **"...at the expense of [Y]."** (e.g., Long-term maintenance costs).

## 5. Consequences (The Law)
Once this is signed, what becomes true?
* **New Constraints:** "All subsystems must now support JSON-B."
* **Ripple Effects:** "Updates Interface B1-04."

## 6. Validity Conditions (The Expiration Logic)
This decision holds ONLY while:
* [Assumption / condition — link to A1 claim IDs if applicable]

Revisit / supersede this ADR if:
* [Observation / metric / event that invalidates it]


## 7. Reversibility Check
* **Cost to Reverse:** (Low / High / Catastrophic).
* **Exit Strategy:** If we are wrong, how do we back out?

---

## OUTPUT ARTIFACT: The ADR Text

**ADR-[NN]: [Title]**
> *Status: [Status]*

**Context**
[The situation and constraints]

**Decision**
We will [Action] because [Primary Reason].

**Consequences**
* [Positive Outcome]
* [Negative Consequence / Accepted Risk]

**Compliance**
* Verify this decision during [Phase/Review].
* Owner: [Role/Team/System responsible for enforcing compliance].

**Integration Contract**:
This document is now Law.
* Future designs that violate this ADR are **invalid** unless they explicitly supersede it.
* Reference this ADR ID in the Build Doc whenever a constrained component is defined.
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
