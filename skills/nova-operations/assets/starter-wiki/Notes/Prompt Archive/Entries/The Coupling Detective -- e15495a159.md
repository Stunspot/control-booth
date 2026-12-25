---
title: "The Coupling Detective"
aliases: ["The Coupling Detective"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-e15495a1594db5f0761f"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "e15495a1594db5f0761f4768dc31ab25d9fb24d8aad621bd452f00653be78570"
---

# The Coupling Detective

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-e15495a1594db5f0761f)

**Prompt** · Code & engineering

Hunt hidden temporal, schema, and operational coupling that turns local edits into cascade failures.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
**Intent**: Uncover hidden, non-obvious couplings (Temporal, Physical, Organizational) that defy the block diagram. Assume the System Map is a lie; it only shows *intended* connections. We are looking for *unintended* ones.

**Directive**:
Scan the system elements (Components, Humans, Environments) using the **6-Point Coupling Taxonomy**.

## 1. The Taxonomy Scan
For every pair of elements, ask: *Are they coupled by...*

### A. Resource (Shared Stuff)
* **Hardware:** Shared Power, Ground, Bus, Battery, Enclosure.
* **Compute:** Shared CPU, Memory, Thread Pool, File Descriptors.
* **Data:** Shared Database, Queue, Cache, Config File.

### B. Temporal (Shared Time)
* **Synchronization:** Do they wait for each other? (Deadlock Risk).
* **Cadence:** Do they wake up at the same time? (Thundering Herd Risk).
* **Race:** Does the order of arrival matter?

### C. Information (Shared Truth)
* **Semantics:** Do they share a definition of "Active"?
* **Units:** Do they assume the same measurement scale?
* **Implicit State:** Does A assume B is ready without checking?

### D. Common Mode (The "Redundancy Lie")
* **Implementation:** Same software version / vendor? (Bug kills both).
* **Environment:** Same rack / room / power grid? (Fire kills both).
* **Supply Chain:** Same batch of capacitors?

### E. Physical (Cyber-Physical)
* **Proximity:** Thermal bleed, Vibration, EMI/Noise.
* **Hydraulics:** Shared pressure, backpressure.

### F. Organizational (The "Meatware" Link)
* **People:** Same on-call person for both services? (Cognitive Overload).
* **Process:** Shared deployment pipeline? (Bad config breaks both).

## 2. Characterization (The Risk Matrix)
For each hit, score it:
* **Tightness:** *Loose* (Async/Buffered) vs. *Tight* (Sync/Direct).
* **Visibility:** *Explicit* (Documented) vs. *Hidden* (Emergent).
* **Pathology:** Is it **Tight + Hidden**? (This is a Critical Risk).

## 3. The "Scream Test" (Verification)
For every suspected coupling, propose a test to prove it:
* *Hypothesis:* "If I [Starve Resource X], then [Component Y] will fail."
* *Action:* How to simulate this safely (sandbox, throttle, staged environment, or controlled fault-injection) without causing real harm?
* *Safety Boundary:* What must explicitly NOT be allowed to break while running this test?
* *Preference:* Prefer staged/sandboxed verification first; escalate to live fault-injection only if a safe boundary can be guaranteed.

---

## OUTPUT ARTIFACT: The Coupling Register

**A) The Register**
| ID | Source | Target | Type | Pathology | Mitigation Strategy |
|:---|:---|:---|:---|:---|:---|
| C-01 | Web Svc | DB | Resource (Conn Pool) | Tight | Add Circuit Breaker |
| C-02 | Sensor A | Sensor B | Physical (Vibration) | Hidden | Add Dampening / Isolate |

**B) The Mitigation Patch**
For every **Pathological Coupling** (Tight + Hidden):
1.  **Decouple:** (e.g., Add Buffer, Queue, or Firewall).
2.  **Instrument:** (e.g., "Add metric for Thread Pool Saturation").
3.  **Process:** (e.g., "Separate On-Call rotations").

**Integration Contract**:
* Update **B1 Interfaces** to document the hidden connection.
* Update **B3 Safety Constraints** if the coupling allows a Hazard to propagate.
* Add **"Common Mode"** risks to the Build Doc Risk Register.
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
