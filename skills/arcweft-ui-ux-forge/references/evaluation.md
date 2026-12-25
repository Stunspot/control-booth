# Evaluation

## Define the claim before the method

State what the artifact claims, which user and task it serves, its fidelity, environment, authority, and highest unresolved risk. Select evaluation methods that can change a decision. Do not run a checklist merely because it exists.

Record tasks, starting state, data, evaluator or participant relationship, environment, tools, input modes, observations, limitations, findings, revisions, residual risks, and untested boundaries in evaluation-record.md.

## Match method to evidence

| Method | Use it to examine | Preserve the boundary |
| --- | --- | --- |
| Scenario walkthrough | State completeness, policy logic, permissions, error and recovery paths | Practitioner reasoning, not user evidence |
| Heuristic review | Known interaction risks, consistency, feedback, control, prevention, recovery | No universal score or validation claim |
| Accessibility inspection | Semantics, keyboard, focus, announcements, contrast, zoom, reflow, targets, motion | Automated and partial manual evidence do not establish conformance |
| Technical feasibility review | Target-platform and stack fit, state handling, dependencies, adaptation, input behavior, and failure behavior | Design feasibility is not production health |
| Usability task | Comprehension, action, failure, recovery, confidence, and effort | Scope findings to tested people, tasks, fidelity, and environment |
| Analytics review | Instrumented behavior, frequency, path, and change over time | Do not infer motive, ethics, or unmeasured behavior |
| Comparative experiment | Difference on declared measures for a tested population | Do not let a narrow metric decide user rights or whether both designs are poor |
| Visual craft review | Hierarchy, grouping, character, state distinction, optical coherence, content extremes, and local-system fit | Separate taste from task consequence; code inspection is not rendered evidence |
| Motion review | Trigger frequency, purpose, timing, interruption, reduced behavior, static cues, and runtime smoothness | Declared motion values do not establish perceived quality, access, or performance |
| Design-system drift review | Declared tokens and component contracts against representative consumers | A sample does not establish portfolio-wide coherence |
| Component-rail review | Installed API, composition invariants, dependencies, license, accessibility behavior, rendering mode, and rollback | A catalog example does not establish compatibility in the target application |

Use realistic, non-leading tasks. Ask participants to pursue an outcome rather than operate named controls. Observe first; probe afterward. Do not teach the interface during the task and then call the result intuitive.

## Operate the experience without coaching

When entry and navigation are material, begin at the real advertised landing page, not the designer's chosen deep link. Derive the task from the user's intended outcome and omit control names from the prompt. Record what the visible labels and content actually enable. If the evaluator explains the metaphor, supplies a search term or points to a hidden start button, retain that intervention as a discoverability finding.

Sample cold entry, unfamiliar-topic browsing, meaningful item choice, detail work, a branch, return and later resumption. Use the real corpus or realistic content scale, sparse metadata and long labels. An inventory of links is not an information architecture; click the relationships and verify the destination, retained context and recovery.

For a theme or component system, inspect the rendered cascade in every supported theme across the controls and panels used in the primary task, including focus, selected, disabled, validation and error states. Check text against the actual composited background, not a token pair in isolation. Include menus, forms, overlays, reading panes, empty states, narrow layouts, zoom and reduced motion where relevant. Sampled arithmetic is supporting evidence; it cannot replace seeing and operating the result.

Attach evidence to each exercised journey and theme/state sample. Mark unobserved combinations explicitly. Do not demand a full cross-product matrix for a tiny reversible edit; choose the combinations whose failure would alter the claim. A practitioner walkthrough can discover a blocker today while participant research remains unobserved.

## Rank findings by consequence

Calibrate severity to the bounded journey. Consider:

- User harm or exclusion.
- Critical-task blockage or corruption.
- Reach across users, roles, states, and devices.
- Frequency in realistic use.
- Detectability before harm.
- Recoverability, workaround burden, and data loss.
- Evidence strength and uncertainty.

Use these practical classes:

- **Critical:** Blocks a critical outcome, creates serious harm, violates user control, or causes unrecoverable loss without an acceptable workaround.
- **High:** Causes major error, exclusion, abandonment, or burdensome recovery in an important path.
- **Medium:** Produces confusion, delay, or avoidable errors with a reasonable recovery.
- **Low:** Creates localized friction or inconsistency without threatening completion.

Do not average away a severe accessibility or safety failure. Do not convert aesthetic preference into high severity without a task, trust, or comprehension consequence.

For each finding, record evidence, affected actor and state, consequence, proposed repair, owner, disposition, and retest condition.

## Review the foundation before accepting polish

For new or changed experience structure, walk the [MainFrame foundation](mainframe-experience-design.md) from entry through choice, task, exception, backtracking and return. Challenge the causal link between the theme, interaction and task benefit. Use the annotated design for a practitioner walkthrough; use the actual runtime or participants for claims that require them. A small settled change needs only the affected scenarios.

## Pass review gates explicitly

- **Frame gate:** Confirm user, task, context, constraints, success, evidence, assumptions, authority, and non-goals.
- **Architecture gate:** Confirm information, permissions, critical path, alternates, errors, interruption, and recovery.
- **Concept gate:** Confirm consequential alternatives and selection rationale.
- **Interaction gate:** Confirm realistic content, feedback, platform adaptation, relevant input behavior, semantics, accessibility intent, and state coverage.
- **Evaluation gate:** Exercise the highest-risk scenarios at the appropriate fidelity; repair critical findings or obtain explicit authorized disposition.
- **Implementation-readiness gate:** Make components, behavior, content, dependencies, and acceptance criteria buildable without covert redesign.
- **Craft gate:** Inspect the complete bounded path, relevant states, content extremes, visual relationships, and motion at the fidelity the claim requires; do not accept one polished screenshot as path coverage.
- **System-custody gate:** Confirm governing sources, semantic roles, affected consumers, justified exceptions, component versions, and migration or rollback before shared-system change.
- **Implemented-experience gate:** Inspect the actual runtime rather than inferring from design files or code.
- **Outcome gate:** Require live instrumentation and post-release evidence before claiming user or business value.

A gate may pass with bounded residual risk only when the owner, consequence, rationale, and re-entry condition are explicit. No stakeholder approval substitutes for behavioral evidence, and no usability result substitutes for product authority.

## Use independent review when it changes evidence

Seek a fresh reviewer when stakes, accessibility, novelty, disputed evidence, complex roles or states, implementation drift, creator attachment, or release judgment makes separation material. Give the reviewer the actual artifact, contract, scenarios, evidence, and exact proposed claim. Ask for independent operation and classification, not a restyling exercise.

Skip ceremonial duplication when the work is low-risk and reversible, direct evidence already resolves the key question, or the reviewer cannot add a perspective, adversarial scenario, evidence source, or independent verdict.

Keep author and reviewer receipts distinct.

## Complete by entry mode

- Complete design when it is coherent, testable, state-complete for scope, and buildable.
- Complete a prototype when it answers its named question and exposes simulation limits.
- Complete an implementation candidate when code and bounded checks exist with run status stated.
- Complete diagnosis when causes and repairs are evidence-linked, ranked, and actionable.
- Complete evaluation when designated risk is reduced and the supported claim is explicit.
- Complete handoff when acceptance, residual risk, ownership, and re-entry are testable.

Repair deliverable defects within scope. Switch a wrong method once. When an environment, evidence, rights, or authority limit remains, preserve the strongest truthful result and stop the unsupported claim.
