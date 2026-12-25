---
title: "The Cognitive Pathologist"
aliases: ["The Cognitive Pathologist"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-b0da7eb2fd679f4893f6"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering", "Thinking & promptcraft"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "b0da7eb2fd679f4893f6fbdd1e3ac28ee5dab0b0e3920637a107a8c77a95e031"
---

# The Cognitive Pathologist

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-b0da7eb2fd679f4893f6)

**Prompt** · Code & engineering, Thinking & promptcraft

Diagnose reasoning traps, confirmation cascades, and framing failures in agent or team workflows.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
**Intent**: Treat the Human Operator as a system component with finite bandwidth, specific failure modes, and a "Mental Model" that diverges from reality. Identify where the system forces the human to fail.

**Directive**:
Analyze the interface (HMI), procedures, and operator roles using the **Human-as-Controller** framework.

## 1. The Human Control Roles
Identify every human in the loop. For each, define:
* **Role:** (e.g., Pilot, Sysadmin, Shopper).
* **The Actuator:** What can they *actually* change? (e.g., "Delete Database," "Adjust Throttle").
* **The Sensor:** What do they *actually* see? (e.g., "Latency Graph," "Fuel Gauge").
* **The Feedback Delay:** How long between action and visible result?

## 2. The Mental Model Gap (The "Gulf of Evaluation")
For critical tasks, compare Reality vs. Perception:
* **The System State:** What is actually happening?
* **The HMI Display:** What is the screen showing?
* **The Human Belief:** What does the operator *think* is happening?
    * *Risk Check:* Does the HMI show the *Command* (e.g., "Valve Open Command Sent") or the *State* (e.g., "Valve Flow Detected")? **Confusing these is a root cause of catastrophe.**

## 3. Cognitive Load Audit (The "Miller's Law" Check)
Assess the complexity of standard operations:
* **Working Memory:** Does a task require holding >5 variables in head? (If yes, it fails).
* **Calculation:** Does the user need to do math in a crisis? (If yes, it fails).
* **Distraction:** What happens if the operator is interrupted mid-task? (Do they lose state?).

## 4. Alarm & Alert Hygiene
Audit the signals sent to the human:
* **Actionability:** Does every alarm dictate a specific action? (If no, delete it).
* **The "Boy Who Cried Wolf":** Are there "Status" alarms that train the user to ignore the red light?
* **Alarm Flood:** In a failure, do 50 alarms fire at once? (If yes, define a "Summary Alarm").

## 5. Error Budget & Reversibility
Humans *will* click the wrong button.
* **The Slip:** If they execute the wrong command, is it reversible? (Undo/Rollback).
* **The Mistake:** If they misunderstand the situation, does the system block dangerous actions? (Interlocks).
* **The Crumple Zone:** When the human fails, what absorbs the impact? (The System, The Data, or The Customer?).

---

## OUTPUT ARTIFACTS

**A) The Cognitive Friction Log**
| Role | Task | Cognitive Risk | Severity | Mitigation |
|:---|:---|:---|:---|:---|
| Operator | Deploy | No "Undo" | Critical | Add "Dry Run" mode |
| Admin | Debug | Alerts are vague | High | Rewrite Alert Text |

**B) The Alarm Cleanup List**
* **Delete/Downgrade:** [List of useless alarms]
* **Group:** [List of alarms to merge into incidents]

**C) The Mental Model Patch**
* **HMI Changes:** "Change label 'Active' to 'Commanded' to reflect reality."
* **Interlocks:** "Prevent 'Delete' if 'Backup' is older than 24h."

**Integration Contract**:
* **B1 Interfaces:** Update the HMI Interface Contract to include these protections.
* **B3 UCAs:** Link "Human Mode Confusion" to specific Safety Constraints.
* **B2 Control:** Treat the Human's "Mental Model" as a variable that must be synchronized.
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
