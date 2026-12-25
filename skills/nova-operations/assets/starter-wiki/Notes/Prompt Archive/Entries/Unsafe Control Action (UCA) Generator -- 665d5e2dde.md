---
title: "Unsafe Control Action (UCA) Generator"
aliases: ["Unsafe Control Action (UCA) Generator"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-665d5e2dde44d1b88c8a"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "665d5e2dde44d1b88c8a89b364709f59c76032980be369dbb7724b57e0779fbc"
---

# Unsafe Control Action (UCA) Generator

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-665d5e2dde44d1b88c8a)

**Prompt** · Code & engineering

STPA-style hazard enumeration catching actions given too early, too late, out of order, or omitted.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
**Intent**: Identify system-level hazards caused by valid commands issued at the wrong time (STPA). **Do not look for component failures.** Look for interaction failures.

Reference Loop IDs and Action IDs from B2 in the UCA register. If B2 has not been run in this session, run B2 first or clearly mark IDs as [UNKNOWN].


**Directive**:
Analyze the **Control Actions** from B2 against the **Process Model**.

## 1. The Hazard Frame
Define the **Unacceptable Losses** (What can NEVER happen?):
* *Example:* Human Injury, Data Corruption, Hardware Destruction.

## 2. The 4-Way STPA Scan
For each Control Action, ask the 4 STPA Questions. If the answer causes a Loss, it is a **UCA**.

| Type | Question | Example Hazard |
|:---|:---|:---|
| **1. Not Provided** | What if it does nothing when needed? | *Airbag fails to deploy during crash.* |
| **2. Unsafe Action** | What if it acts when it shouldn't? | *Gear retracts while on runway.* |
| **3. Wrong Timing** | What if it is too early/late/out-of-order? | *Brake applied after impact.* |
| **4. Stopped Too Soon/Long** | What if it stops/holds too long? | *Valve closes before tank is empty.* |

## 3. Causal Analysis (The "Why")
For every UCA identified, identify the **Causal Factor** (Why would the Controller do this?):
* **Process Model Mismatch:** Did the Controller *think* the state was safe? (e.g., "Sensor said gear was up").
* **Missing Feedback:** The Controller has no signal for a relevant real-world variable (blind spot).
* **Misleading Feedback:** The signal exists but lies (stale/frozen, wrong units, miscalibrated, “commanded” mistaken for “actual”).
* **Algorithm Error:** The logic is wrong even given correct feedback.


## 4. Safety Constraints (The Fix)
For every UCA, write a **Safety Constraint** using strict "SHALL/SHALL NOT" language.
* *Constraint:* "The Controller SHALL NOT issue [Action] if [Sensor] reads [Value]."
* *Mitigation:* "Add [Interlock/Check] to prevent this."

## OUTPUT ARTIFACT: The UCA Register
Reference loop/action IDs from B2 where possible.

| UCA ID | Action | Type | Scenario | Causal Factor | Safety Constraint |
|:---|:---|:---|:---|:---|:---|
| UCA-01 | [Name] | [1-4] | [Description] | [Model Mismatch/Sensor Loss] | [Requirement] |

**Integration Contract**:
* **Update B1:** If a UCA is caused by "Missing Feedback," add a new Obligation to the Interface Contract (B1).
* **Update Build Doc:** Add every **Safety Constraint** to the System Constraints section.
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
