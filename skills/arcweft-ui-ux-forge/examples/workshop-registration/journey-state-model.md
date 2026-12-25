# Journey and state model

## Actors and permissions

| Actor | Permission in this proof | Excluded authority |
| --- | --- | --- |
| Synthetic attendee | Inspect sessions, enter synthetic details, register or waitlist, interrupt and resume, cancel or leave waitlist | No real account, payment, email, capacity, or event rights |
| Prototype | Format local time, validate local input, retain a same-tab draft, simulate responses | No network, identity verification, notification, production storage, or authorization |
| Future product owner | Review policy assumptions and acceptance criteria | Not represented as approving this synthetic case |

## Information architecture

1. Prototype boundary and local-time explanation.
2. Session choice with availability and source-time reference.
3. Minimal contact details.
4. Optional access request with privacy guidance.
5. Optional reminder choice.
6. Registration or waitlist action.
7. Confirmation and self-service cancellation.
8. Evidence limits.

Keep session status adjacent to the session name and time. Keep the reminder independent of the required email field. Reveal accommodation details only after the user chooses to request one.

## State graph

| ID | State | Trigger | Visible and programmatic behavior | Next or recovery |
| --- | --- | --- | --- | --- |
| S0 | Entry | Load prototype | Announce synthetic boundary; show detected device time zone and UTC reference | Select a session |
| S1 | Available selected | Select Designing Trustworthy Forms | Mark selected card; explain four synthetic seats; submit action becomes Register | Continue or change selection |
| S2 | Full selected | Select State Maps That Survive Reality | Mark selected card; explain session is full and waitlist is open; submit action becomes Join waitlist | Continue or choose available session |
| S3 | Expired inspected | Activate Why registration is closed | Move focus to a status notice explaining that the session ended and another session is required | Choose available or full session |
| S4 | Contact entry | Enter name or email | Preserve text; validate only at submission | Correct in place |
| S5 | Access request revealed | Check access-request option | Reveal optional details and privacy boundary; require a short functional need only for this proof | Uncheck to remove requirement or enter a request |
| S6 | Reminder choice | Check optional email reminder | Preserve an explicit opt-in; leave unchecked by default | Toggle without affecting registration eligibility |
| S7 | Validation error | Submit missing or invalid fields | Show linked error summary, mark affected fields, move focus to summary, preserve every entered value | Follow link, correct, resubmit |
| S8 | Interrupted | Activate Simulate interruption | Save current synthetic draft to sessionStorage, hide form, show interruption explanation, focus recovery heading | Resume registration |
| S9 | Resumed | Activate Resume registration or reload with saved draft | Restore fields and selection; announce restoration; return focus to registration heading | Continue from preserved state |
| S10 | Registered | Submit valid available-session form | Show synthetic registration identifier, local time, reminder choice, and access-request status; focus confirmation heading | Cancel or start over after cancellation |
| S11 | Waitlisted | Submit valid full-session form | Show synthetic waitlist identifier and state that no actual queue or notification exists; focus confirmation heading | Leave waitlist or start over |
| S12 | Cancel confirmation | Activate Cancel registration or Leave waitlist | Reveal symmetric Keep and Confirm cancellation choices; focus confirmation heading | Keep place or confirm |
| S13 | Cancelled | Confirm cancellation | Clear same-tab draft; show cancellation status and no-staff recovery path | Register again |
| S14 | Narrow layout | Viewport below 48rem | Stack session cards, controls, and confirmation content; retain reading order | Resize without losing state |
| S15 | Wide layout | Viewport at or above 48rem | Present session cards and grouped fields in available columns; retain DOM order | Resize without losing state |
| S16 | Reduced motion | Browser requests reduced motion | Remove transitions and smooth scrolling; keep state feedback immediate | Continue with identical functionality |

No asynchronous loading state is simulated because the prototype has no network or backend. A real implementation must add loading, stale-capacity, concurrency, server-error, authentication, notification, and persistence states.

## Local-time behavior

Store each synthetic start as an ISO instant. Render it with the browser's resolved time zone and label that zone. Also render UTC as a stable reference. Do not call the browser zone the user's location and do not hide the source reference.

The expired session is fixed as unavailable in the synthetic data. The prototype does not compare server time or reserve capacity.

## Data and privacy lifecycle

- Hold entered proof data in form controls and sessionStorage for same-tab recovery.
- Mark the prototype for synthetic data only.
- Never send, log, track, or place values in a URL.
- Store only session choice, synthetic name and email, accommodation opt-in and text, reminder opt-in, view, and synthetic confirmation identifier.
- Clear the stored draft when the user clears it or confirms cancellation.
- In a real product, replace this demonstration with an authorized retention, access, security, and deletion design.

## Responsive and focus continuity

Keep DOM order stable across viewports. Use CSS grid only for visual arrangement. Move focus to the error summary, interruption heading, confirmation heading, cancellation confirmation, expired notice, and cancelled heading after their respective state transitions. Preserve visible focus and native keyboard operation.
