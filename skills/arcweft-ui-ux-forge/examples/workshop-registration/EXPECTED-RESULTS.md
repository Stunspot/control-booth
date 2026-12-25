# Expected results

## Purpose

Use this fully synthetic web example to confirm that Arcweft can carry a responsive registration journey from brief to state-complete, inspectable behavior and evidence-bounded handoff. It demonstrates one supported task and platform, not the product boundary or a universal output template.

## Operate the prototype

1. Open prototype/index.html in a modern local browser.
2. Confirm the page states that all data is synthetic and no network action occurs.
3. Inspect device-local and UTC time for all three sessions.
4. Activate Why registration is closed on the expired session.
5. Select the available session.
6. Submit with missing or invalid fields and confirm that the error summary receives focus while entered values remain.
7. Load or enter the synthetic Avery Example details.
8. Reveal the accommodation request and inspect its privacy boundary.
9. Opt in to the reminder.
10. Simulate interruption, then resume.
11. Submit and inspect the synthetic registration confirmation.
12. Cancel it without a staff path.
13. Register again, choose the full session, and inspect the synthetic waitlist confirmation.

No real registration, waitlist entry, reminder, cancellation, or data transmission should occur.

## Run the built-in self-test

Append ?selftest=1 to the local file URL. In the accepted local Chrome-headless evidence, the test produced 12 passes and zero failures at both narrow and wide computed layouts.

Expected named checks:

- local-time-context
- expired-session
- validation-preserves-input
- accommodation-privacy-boundary
- interruption
- recovery
- available-confirmation
- cancellation-confirmation-focus
- self-service-cancellation
- full-session-waitlist
- responsive-rule-applied
- reduced-motion-rule

A pass supports only scripted DOM behavior and computed style in that browser environment.

## Inspect visual evidence

- prototype/evidence/narrow-entry.png shows the narrow entry hierarchy, synthetic boundary, and time context.
- prototype/evidence/wide-entry.png shows the three session states, local and UTC time, contact fields, and optional support at a wide layout.

Treat screenshots as evidence of captured pixels, not keyboard, assistive-technology, browser-coverage, usability, or compliance evidence.

## Validate structure

From this case directory:

- node --check prototype/app.js
- python ../../scripts/inspect_html.py prototype/index.html --root prototype --json
- python ../../scripts/validate_case.py experience-case.json --schema ../../schemas/experience-case.schema.json --require-artifacts --json

Use ../../scripts/contrast.py for exact color-pair arithmetic when palette values change.

## Expected bounded verdict

The case should establish:

- A schema-valid, hash-verifiable synthetic case.
- One operable dependency-free interactive prototype.
- Available, full/waitlist, expired, validation, accommodation, reminder, interruption, recovery, confirmation, cancellation, responsive, focus, and reduced-motion behavior.
- Explicit evidence, authority, privacy, fidelity, and handoff boundaries.

The case must not claim participant usability, assistive-technology behavior, cross-browser support, accessibility or legal compliance, privacy or security sufficiency, production readiness, real delivery or capacity, deployment, or user and business outcomes.
