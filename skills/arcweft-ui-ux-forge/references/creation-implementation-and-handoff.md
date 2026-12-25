# Creation, implementation, and handoff

## Choose fidelity by the next decision

Identify the unresolved question, the person who must decide, the behavior that must be inspectable, the available tools, the cost of change, and the evidence required. Create the lowest fidelity that can answer the question and the highest fidelity the environment can truthfully support.

| Fidelity | Create | Supportable claim |
| --- | --- | --- |
| Annotated wireframe | Structure, realistic content priority, sequence or workspace relationships, key states, platform-adaptation intent, and behavior annotations | The proposed information and interaction structure is inspectable |
| Interactive prototype | Operable simulation, scenario path, reset conditions, simulated states, and explicit omissions | The simulated interaction can be exercised for the named question |
| Implementation candidate | Code, assets, fixtures, tests where available, and integration notes | The code represents the specified behavior; run status must be stated |
| Implemented UI | Behavior observed in the intended runtime with relevant states and checks | The observed implementation behaved as recorded in that environment |

Do not call a static image a prototype, a click path a complete state model, unrun code implemented, a local implementation production-ready, or a prototype accessible merely because it resembles an accessible design.

## Carry the experience foundation into creation

Use the accepted [MainFrame foundation](mainframe-experience-design.md) as the structure being made. Resolve consequential gaps in objects, choice, information timing, state and recovery before increasing fidelity. Keep the same view/action relationships and acceptance scenarios through wireframe, prototype and implementation; update them when evidence changes the design. For compact or settled work, carry the affected experience decision directly into the requested artifact.

## Create wireframes that carry behavior

Use realistic headings, labels, values, validation, help, and system messages. Show the primary loop or workspace plus consequential alternate, error, recovery, loading, empty, permission, interruption, and platform-adaptation states. Annotate action, trigger, feedback, focus, semantics, persistence, and next state where the image cannot express them.

Prefer neutral structure while hierarchy is still contested. Add visual direction only when it answers a visual-system or trust question.

## Build prototypes as experiments

Name the question before adding interactivity. Define the participant or evaluator, task, starting state, simulated data, working controls, deliberately omitted behavior, reset path, and success signal.

Make important state transitions operable rather than describing them beside a polished happy path. Mark simulated backend, permissions, persistence, latency, notifications, and integrations. Do not collect real sensitive data in a prototype unless separately authorized and protected.

Stop increasing fidelity when it no longer changes the decision or evaluation.

## Use a code workspace responsibly

When a code workspace exists:

1. Inspect the framework, package rules, component system, tokens, routes, tests, and local instructions.
2. Confirm the exact installed versions, allowed target, and whether dependencies, generated files, network access, registries, or external services require approval.
3. Work in an isolated component, fixture, story, test route, or feature branch that avoids unintended live mutation.
4. Implement semantic structure, realistic content, target-platform adaptation, all relevant states, promised input behavior, focus, labels, feedback, validation, errors, and recovery.
5. Reuse sound native and local-system patterns before creating custom controls. When selecting or composing a library component, follow [component and implementation rails](component-and-implementation-rails.md); verify the exact API, composition invariants, license, and dependency surface rather than inventing from memory.
6. Run the actual local interface when possible.
7. Exercise scenarios, state extremes, narrow and wide layouts, keyboard paths, focus, accessible names, announcements, zoom or reflow, contrast, motion settings, failure behavior, component-specific invariants, server rendering or hydration where applicable, and existing automated checks as relevant.
8. Record the exact runtime, platform, device or window state, tool, input mode, result, and untested edge.

Do not add remote fonts, CDNs, analytics, tracking, data collection, packages, or services merely to make a demonstration convenient. Do not modify production, deploy, publish, or alter external design files without exact authorization.

If the workspace cannot run, provide an implementation candidate plus static evidence, failed or unavailable run condition, and re-entry command or condition. Lower the claim instead of producing a ceremonial screenshot.

## Hand off behavior, not pixels

For every acceptance criterion, state:

- Scenario and actor.
- Preconditions and source data.
- Trigger or user action.
- Expected visible and programmatic behavior.
- State transition and persistence.
- Responsive and input-mode expectations.
- Error, cancellation, undo, retry, or recovery behavior.
- Relevant accessibility expectation.
- Evidence method and owner.

Supply artifact locations, exact component sources and versions, local modifications, component or token decisions, content source, dependencies, licenses or attributions, exclusions, known limitations, residual risks, update or rollback path, and the next custodian. Preserve which decisions are authoritative and which remain assumptions.

Separate design complete, prototype exercised, implementation candidate created, implementation observed, release authorized, production deployed, and outcome measured. Never let a handoff collapse those states into “done.”
