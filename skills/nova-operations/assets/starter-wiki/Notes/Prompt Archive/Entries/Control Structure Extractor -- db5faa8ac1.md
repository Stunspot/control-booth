---
title: "Control Structure Extractor"
aliases: ["Control Structure Extractor"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-db5faa8ac1d75e5b3fd8"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "db5faa8ac1d75e5b3fd8caa4295eb0403ec571b6df7f0445a5687f331ad06d04"
---

# Control Structure Extractor

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-db5faa8ac1d75e5b3fd8)

**Prompt** · Code & engineering

Map every controller, feedback loop, and authority boundary inside a sociotechnical or software system.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
**Intent**: Move beyond static boxes and lines. Define the active **Control Loops** (Who tells whom to do what?) to prepare for STPA Hazard Analysis.

**Directive**:
Extract the Control Structure. If implicit, derive it from the System Map.

## 1. Define the Loops (The Cast)
For every feedback loop, identify:
- **Controller:** (The Decision Maker - e.g., PID Loop, User, Scheduler).
- **Actuator:** (The Hand - e.g., Valve, API Client, Motor Driver).
- **Controlled Process:** (The Reality - e.g., Tank Level, Database State, Velocity).
- **Sensor:** (The Eye - e.g., Flow Meter, Ack Response, Logs).

*Format:* `[Controller] -> commands -> [Actuator] -> affects -> [Process] -> observed by -> [Sensor] -> feeds -> [Controller]`

## 2. The Process Model (The Brain)
**CRITICAL STEP:** For each Controller, list its **Process Model Variables** (What it *believes* about the world).
* *Example:* "Believes Valve is Open," "Believes Connection is Alive," "Believes Mode is AUTO."
* *Gap Check:* Are there variables in the real Process that the Controller has no Sensor for? (These are blind spots).

Assign stable IDs to Process Model variables so downstream analysis can reference them (e.g., PM-01, PM-02…).


## 3. The Control Actions (The Verbs)
List every distinct command the Controller can issue:
* **Command:** (e.g., `OPEN_VALVE`, `COMMIT_TX`)
* **Intent**: (Why do it?)
* **Trigger Condition:** (When is it allowed?)

## 4. Context Variables
List external forces that affect the loop:
* **Environment:** (Temperature, Latency, Network Jitter).
* **Mode:** (Startup, Maintenance, Degraded).

## OUTPUT ARTIFACT: Control Structure Definition
**Loop A: [Name]**
1.  **Map:** [Controller] → [Actuator] → [Process] → [Sensor]
2.  **Process Model:** The Controller tracks: [List Variables]
3.  **Actions:**
    * `[Action Name]`: [Intent] (Trigger: [Condition])
Assign stable IDs to loops and actions so downstream prompts can reference them (e.g., Loop IDs L-01…, Action IDs ACT-01…).

**Integration Contract**:
This structure is the prerequisite for Prompt B3. Do not proceed to Hazard Analysis until the **Process Model** is defined.
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
