---
title: "Interface Contract Negotiator"
aliases: ["Interface Contract Negotiator"]
tags: ["prompt-archive"]
cssclasses: ["prompt-archive-entry"]
archive_id: "p-791edc7c697d6ffdb9a2"
entry_type: "Prompt"
prompt_form: "Tool"
subjects: ["Code & engineering"]
source_collections: ["Nova Emergent v6.1.0"]
text_sha256: "791edc7c697d6ffdb9a25b6476de622d72fa755bd2bc3a6a96548170ebe98a33"
---

# Interface Contract Negotiator

[Prompt Archive](../../../Collections/Prompt%20Archive.md) · [Interactive library](../../../Attachments/Prompt%20Library/index.html#id=p-791edc7c697d6ffdb9a2)

**Prompt** · Code & engineering

Nail down strict boundaries, failure semantics, and invariants between components before coding.

## Exact archive text

<!-- prompt-archive:exact:start -->
````text
**Intent**: Convert a connection between two blocks into a rigorous **Interface Definition Block (IDB)**. Make boundaries real by specifying physics, logic, failure behavior, and testability before implementation.

**Directive**:
Analyze the specified boundary. If none is specified, select the single most ambiguous or failure-prone connection in the current System Map.

## 1) The Handshake (Metadata)
Define:
- Interface ID: IF-[Provider]-[Consumer]-[FLOW]
- Interface Name: short, descriptive
- Criticality:
  - CRITICAL: safety or mission risk
  - CORE: primary functionality risk
  - SUPPORT: auxiliary/logging/telemetry
- Flow:
  - Provider: who owns the output
  - Consumer: who depends on it
  - Asset: what actually crosses the boundary (e.g., 24V DC, JSON struct, control command)
- Transport Layer (mandatory):
  How the asset physically/logically travels (e.g., wire pair, shared ground, HTTP/TLS, I2C bus, shared memory, hydraulic line)

Note:
SUPPORT interfaces may document only Asset + Transport + Failure Default unless risks suggest otherwise.

## 2) The Contract (Rights & Obligations)
Scale rigor based on Criticality.

### A) Core Contract Logic (Required for CORE / CRITICAL)
Define explicitly:
1. Preconditions:
   What must be true about inputs, state, and environment before exchange can succeed.
2. Postconditions:
   What the Provider guarantees after successful exchange.
3. Invariants:
   What must always hold, regardless of state (bounds, units, limits, ordering).

### B) Signal / Payload Specification (Select One)
Include only what applies.

IF POWER:
- Voltage (min/nom/max)
- Current (continuous/peak/inrush)
- Noise/ripple tolerance
- Ground/reference/isolation
- Protection responsibility (OV/OC/reverse)
- Transient behavior (load step, open/short)

IF DATA:
- Schema/format
- Units and scaling
- Required vs optional fields
- Update rate / freshness window
- Ordering guarantees
- Idempotency / retry safety
- Versioning/compatibility rule

IF CONTROL-STATE:
- Authority model (single-writer, arbitration, priority)
- State machine expectations (allowed transitions)
- Stability rules (rate limits, hysteresis)
- Feedback mechanism (how success/failure is observed)
- Safe state on loss of signal/control

## 3) Failure Semantics (The “Bad Day”)
Define exact behavior for:
1. Silence: timeout duration, default behavior
2. Corruption: detection, discard vs retry, error signaling
3. Saturation: backpressure, dropping policy, throttling
4. The Lie: signal appears valid but is wrong (frozen, stale, misleading)

For each:
- Detection method
- Consumer behavior
- Escalation / rollback trigger

## 4) Verification & Mocking
Define:
- Mock Strategy:
  How the Consumer can be tested without the real Provider
  (e.g., stub, simulator, signal generator, fake endpoint)
- Acceptance Checks:
  Define 1–3 minimal tests (bounded by Criticality):
  - Setup
  - Stimulus
  - Pass condition
  - Fail condition

If any invariant cannot be tested with current tools, specify the minimal instrumentation required.

## 5) Coupling & Blast Radius
Document:
- Shared resources (bus, ground, database, authority)
- Hidden coupling suspects (timing, impedance, thermal, backpressure)
- Blast Radius:
  If this interface fails, which other subsystems are affected?

---

## OUTPUT ARTIFACT: Interface Definition Block (IDB)

### IDB — [Interface ID] — [Interface Name]
“The [Provider] guarantees [Asset] to [Consumer] via [Transport Layer].”

1) Specifications
- Nominal: [values / formats]
- Constraints: [bounds, limits]

2) Contract
- Preconditions:
- Postconditions:
- Invariants:

3) Failure Protocols
- Timeout:
- Corruption:
- Saturation:
- Safe State:

4) Integration & Test
- Mock Strategy:
- Acceptance Checks:
- Blast Radius:

## Integration Rule
- Treat this IDB as the authoritative contract for this boundary.
- Reference it in the System Map and all Build Doc steps that implement or test the interface.
- For CRITICAL interfaces, add at least one verification step that validates invariants on the deployed system before irreversible commitment.
````
<!-- prompt-archive:exact:end -->

## Our notes

<!-- prompt-archive:annotations:start -->
Add usage notes, examples, observations, and links here.
<!-- prompt-archive:annotations:end -->
