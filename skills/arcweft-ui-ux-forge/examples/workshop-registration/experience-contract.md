# Experience contract

Status: synthetic proof-case design; human review required before adaptation to a real product.

## Dominant journey

Enable a community member to understand workshop time in their own device time zone, register for an available session or join a full session's waitlist, optionally request a minimal access accommodation and reminder, recover from errors or interruption, receive a clear synthetic confirmation, and cancel without staff intervention.

## Primary actor and context

The primary actor is a synthetic community member using a modern web browser on a narrow or wide viewport. They may arrive without knowing the event's source time zone or whether capacity remains. They may use a keyboard, prefer reduced motion, or need to state a functional access need without disclosing medical history.

No administrator journey is included. The local prototype simulates system responses without accounts, a server, email delivery, capacity mutation, or personal-data processing.

## User outcomes

- Identify which time is local and retain a UTC reference.
- Distinguish available, full with waitlist, and expired sessions before submitting.
- Enter only a name and email for the synthetic registration.
- Request an accommodation through optional, minimal free text with a visible privacy boundary.
- Opt in to an email reminder; leave it off by default.
- Correct validation errors without losing entered information.
- Resume an interrupted form from storage limited to the current browser tab.
- Understand whether the result is a registration or a waitlist entry.
- Cancel the synthetic registration or leave the waitlist without contacting staff.

## Product outcomes

Demonstrate how no-show reduction can be pursued through comprehension and optional reminders rather than coerced contact collection. Preserve a buildable interaction and acceptance record for a future real product owner.

No outcome metric is claimed. No reminder or notification is actually sent.

## In scope

- One responsive workshop-registration journey.
- Three synthetic session states: available, full with waitlist, and expired.
- Browser-local time plus UTC reference.
- Required name and email; optional accommodation request and email reminder.
- Client-side validation, programmatic error focus, and preserved input.
- Synthetic confirmation, waitlist, cancellation, interruption, and recovery.
- Semantic HTML, visible focus, narrow and wide layout rules, and reduced-motion CSS.
- Dependency-free local HTML, CSS, and JavaScript.

## Constraints and assumptions

- Treat all dates, capacity, people, and identifiers as synthetic.
- Use browser Intl support to render local time; do not infer location beyond the device time-zone setting.
- Use sessionStorage only to demonstrate same-tab recovery; never transmit data.
- Ask users to enter synthetic data in this proof artifact.
- Keep transactional registration or waitlist notice conceptually separate from optional reminders.
- Use native controls and no remote fonts, libraries, analytics, cookies, network calls, or hosted services.

## Success signals for this proof

- Exercise available registration, full-session waitlist, expired-session notice, validation with preserved input, optional access request, reminder opt-in, interruption/resume, confirmation, and cancellation.
- Expose local-zone labeling and UTC reference.
- Preserve focus movement for validation and major view transitions.
- Apply distinct narrow and wide layout behavior and reduced-motion overrides.
- Pass the repository's bounded schema and static HTML checks after construction.
- Report every untested evidence boundary.

These are artifact acceptance signals, not evidence of user value.

## Risks

- Browser-generated local time may be misunderstood without participant testing.
- Session storage can retain entered synthetic content until the tab closes or the draft is cleared.
- Free-text accommodation requests could collect excessive real information if adapted without product and privacy controls.
- A prototype cannot prove email delivery, capacity integrity, cancellation authorization, accessibility conformance, or production behavior.
- Static and headless checks cannot replace keyboard-only, assistive-technology, cross-browser, or representative-user evaluation.

## Non-goals

- Real registration, authentication, payment, messaging, calendar integration, staff administration, production persistence, analytics, experimentation, recruitment, or deployment.
- Legal, privacy, security, accessibility, regulatory, or standards compliance certification.
- Participant research, assistive-technology validation, cross-browser or device-lab coverage, production readiness, or outcome measurement.

## Done boundary

Complete this case when the artifact set is self-contained, experience-case.json validates against the current schema, declared local artifact hashes verify, the prototype is dependency-free and operable in an available local browser, bounded static and scripted checks are recorded, and unsupported evidence claims remain explicitly withheld.
