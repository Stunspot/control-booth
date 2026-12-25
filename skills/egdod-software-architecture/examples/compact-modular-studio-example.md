# Compact worked case: AI-assisted game-asset approval

This is a deliberately small demonstration of method. It is not a reusable studio architecture, an implementation plan, or evidence that any capability exists.

## Architecture claim

A game studio needs to let an AI assistant propose derived concept assets without allowing the model, its operator, or its evaluator to place those assets into a production build. The design claim is limited: the proposed responsibility and authority boundaries are coherent enough to guide later implementation planning.

## World-change, forces, and quality scenarios

- Artists can compare a generated proposal with its source material, rights basis, prompt/model/tool versions, and evaluation record in one review packet.
- If an unapproved or provenance-incomplete asset reaches a build candidate, promotion is denied and the denial is observable before packaging.
- If the model, retrieval source, or policy changes, existing accepted assets retain the exact evidence under which a human approved them.
- If AI generation is unavailable, artists can continue through the same submission and approval states with human-made assets.

Material constraints: human creative ownership, rights and privacy policy, reproducible evidence custody, reversible rejection, and no autonomous production promotion.

## Responsibility topology

| Module | Owns | Does not own | Allowed dependencies |
|---|---|---|---|
| `Creative Brief` | intent, constraints, acceptance cues, accountable creative owner | asset bytes or approval | none |
| `Asset Workbench` | authoring workspace, draft lifecycle, and artist-authored revisions | immutable candidate custody, provenance verdict, or production status | Creative Brief; Candidate Store; Provenance Ledger |
| `Qualified Capability Registry` | approved model/tool identities, versions, entitlements, qualification evidence, and expiry | task authority or asset approval | none |
| `Candidate Store` | immutable frozen candidate bytes, digest, lifecycle, and authorized exact-digest retrieval | provenance, evaluation, approval, or promotion decisions | none |
| `Provenance Ledger` | immutable evidence packets and lineage identifiers | creative quality judgment or candidate bytes | Qualified Capability Registry; Candidate Store |
| `Evaluation` | policy and quality findings against an exact frozen candidate digest | final acceptance or promotion | Creative Brief; Candidate Store; Provenance Ledger |
| `Human Approval` | approve, reject, or request changes with named authority | asset generation or evaluator evidence | Evaluation; Provenance Ledger |
| `Build Promotion` | enforce approved-candidate and evidence invariants | creative judgment or candidate mutation | Human Approval; Candidate Store; Provenance Ledger |

The candidate asset identifier is shared by reference, not by shared ownership. `Asset Workbench` owns draft state; `Candidate Store` owns the frozen bytes and digest; `Human Approval` owns the decision record; `Build Promotion` owns production admission. Candidate retrieval is authorized by exact digest and purpose, and never returns a mutable alias such as “latest.”

## Consequential interfaces

### Submit candidate

- Kind: command from `Asset Workbench` to `Provenance Ledger`.
- Input: candidate ID, Candidate Store digest, source identifiers, author/operator identity, generation disclosure, qualified capability-registry record, prompt/model/tool versions, data class, timestamp.
- Postcondition: an immutable evidence-packet ID exists or submission fails without changing approval state.
- Failure: missing rights basis or incomplete lineage returns a typed denial; retry is safe for the same candidate digest and idempotency key.

### Request evaluation

- Kind: command followed by a versioned evaluation artifact.
- Preconditions: frozen candidate digest, authorized exact-digest retrieval from `Candidate Store`, and evidence-packet ID.
- Invariant: the evaluator cannot alter the candidate, provenance, acceptance criteria, or human decision.
- Recovery: a failed evaluator run is recorded as incomplete; it cannot be presented as a pass.

### Record human decision

- Kind: human gate.
- Preconditions: reviewer identity and authority, frozen candidate digest, evidence packet, current policy version, evaluation record or an explicitly documented exception path.
- Postcondition: signed decision record bound to the exact candidate digest.
- Compatibility: policy changes reopen only decisions whose applicable policy requires reconsideration; history is superseded, not rewritten.

### Promote to build

- Kind: command enforced by `Build Promotion`.
- Required observations: exact approved digest, authorized exact-digest retrieval from `Candidate Store`, valid decision authority, complete provenance, no superseding rejection, target-build compatibility.
- Forbidden side effect: denial never copies the candidate into production storage.
- Kill path: disable AI-origin promotion without disabling human-origin asset submission.

## Orchestration and state

The normal path is `brief → draft → frozen candidate → evidence packet → evaluation → human decision → promotion`. Canonical state lives in the owning modules; the conversation that produced an asset is supporting evidence, not workflow state. A durable case ID connects artifacts. Timeouts never imply acceptance. Repeated submissions are deduplicated by candidate digest and idempotency key. Rejection and evaluator failure end in recoverable states, not invisible abandonment. Capability expiry blocks a new generation or evaluation run without invalidating retained evidence for earlier human decisions.

## ADR excerpt

**Decision:** begin as a modular monolith with isolated state ownership and in-process contracts; keep evidence artifacts durable and versioned.

**Forces:** one small studio team, high need for transactional admission control, uncertain workflow volume, and no independent scaling or deployment requirement.

**Rejected alternative:** separate generation, evaluation, and promotion services now. Distribution would add partial-failure and operational burden without resolving a current quality scenario.

**Revisit when:** independent security isolation, deployment cadence, throughput, or vendor-bound execution becomes an observed requirement.

## Hazards and fitness intent

| Hazard | Consequence | Design control | Later observable evidence |
|---|---|---|---|
| evaluator sees the desired human verdict | confirmation leakage | blind evaluation input excludes desired outcome | test demonstrates identical evaluation inputs for opposing requested outcomes |
| asset content changes after approval | unreviewed production content | decision and promotion bind to digest | promotion denies a mismatched digest without copying it |
| provenance service unavailable | orphaned or falsely clean asset | submission remains incomplete; no approval/promotion | failure exercise shows recoverable pending state and no production side effect |
| model output promotes itself | authority escalation | model has propose-only capability; human decision and promotion are separate | denial-path audit proves model credentials cannot invoke approval or promotion |

## Implementation partition

1. Define identifiers, state machines, and denial semantics.
2. Establish the provenance packet and digest invariants.
3. Establish evaluation input/output contracts and independence controls.
4. Establish human decision authority and supersession rules.
5. Establish promotion admission checks and negative-path evidence.
6. Integrate a human-made asset path before qualifying any model path.

Each packet would require its own edit boundary, prerequisites, interface versions, acceptance checks, and escalation triggers before coding begins.

**DESIGN COMPLETE — IMPLEMENTATION NOT AUTHORIZED**
