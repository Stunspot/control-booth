# Handoff and acceptance

## Handoff claim

Deliver a self-contained, dependency-free interactive prototype and evidence-bounded design record for one synthetic workshop-registration journey. Do not treat it as production implementation, approved policy, accessibility conformance, or validated user value.

## Artifact entry points

- Start with experience-case.json for scope, evidence, state, artifacts, decisions, risks, and re-entry.
- Read experience-contract.md for the journey boundary.
- Read journey-state-model.md and interaction-spec.md before adapting behavior.
- Open prototype/index.html locally to operate the proof.
- Add ?selftest=1 to the local file URL to expose the synthetic runtime self-test.
- Read evaluation-record.md before repeating or widening any claim.
- Use prototype/evidence/narrow-entry.png and prototype/evidence/wide-entry.png only as bounded visual evidence.

## Acceptance criteria

| ID | Scenario and actor | Preconditions | Expected behavior | Evidence method | Status |
| --- | --- | --- | --- | --- | --- |
| A1 | Attendee reads time | Modern browser with Intl | Device zone is named; each session shows local time and UTC | Chrome runtime and screenshots | Passed locally |
| A2 | Attendee registers for available session | Synthetic name and email | Available state leads to REG-SYN-1042 confirmation without network action | Chrome self-test | Passed locally |
| A3 | Attendee joins full-session waitlist | Select full session | Submit label and result distinguish waitlist; no queue claim | Chrome self-test | Passed locally |
| A4 | Attendee inspects expired session | Expired choice visible | Choice is disabled; explanation button focuses status notice | Chrome self-test | Passed locally |
| A5 | Attendee requests access support | Check accommodation; leave text blank | Privacy boundary appears; minimal functional text is required; no diagnosis requested | Chrome self-test and source inspection | Passed locally |
| A6 | Attendee chooses reminder | Reminder initially unchecked | Opt-in is preserved in confirmation; no reminder is sent | Chrome self-test | Passed locally |
| A7 | Attendee submits invalid data | Name retained; email invalid | Error summary receives focus, links to fields, and entered values remain | Chrome self-test | Passed locally |
| A8 | Attendee is interrupted | Synthetic form partly complete | Interruption heading receives focus; resume restores values and focus | Chrome self-test | Passed locally |
| A9 | Attendee cancels without staff | Synthetic registration or waitlist confirmation | Symmetric keep/cancel choice; confirm clears local state and shows cancellation | Chrome self-test | Passed locally |
| A10 | Narrow and wide presentation | Effective widths below and above 48rem | Session grid computes one and three columns without state loss | Chrome self-tests and screenshots | Passed for tested widths |
| A11 | Reduced motion | Host requests reduced motion | Session-card transition duration computes to 0s | Chrome self-tests | Passed in tested environment |
| A12 | Static structure | Local files present | HTML inspector reports valid with no findings; references remain local | Repository inspector | Passed |
| A13 | Case integrity | Final files frozen | Current schema validates and declared hashes match local artifacts | Case validator | Passed |

## Required human and specialist review before adaptation

- Product owner: target users, real fields, capacity, waitlist, cancellation, reminder, and success policy.
- Privacy and security: data purpose, minimization, storage, access, retention, deletion, transmission, and threat model.
- Accessibility specialist and target users: keyboard, screen reader, zoom, reflow, motion, cognition, error recovery, and comprehension.
- Engineering: real stack, server validation, stale capacity, concurrency, identity, notification, observability, failure, and rollback.
- Legal or regulatory owner when the actual context requires one.
- Release owner: exact target, deployment, monitoring, and external state.

## Re-entry

Resume from experience-case.json. Re-run case and artifact validation after any file changes. Re-run JavaScript syntax, static HTML, relevant contrast arithmetic, narrow and wide runtime scenarios, and visual inspection after prototype changes. Preserve old observations as superseded rather than silently extending them to a new fingerprint.
