# Decision and risk log

Status: synthetic proof case; proposed decisions require human product review before real use.

## Decisions

| ID | Decision | Status | Owner | Rationale | Revisit trigger |
| --- | --- | --- | --- | --- | --- |
| D1 | Use one progressive form | Proposed | Future product owner | Smallest complete structure for the bounded journey | Participant evidence or policy adds enough complexity to change structure |
| D2 | Show browser-local time plus UTC | Proposed | Future product owner | Improves immediate context without inferring location | Research requires event-zone choice, travel mode, or another reference |
| D3 | Keep full session selectable for waitlist | Proposed | Future product owner | Provides a useful alternate rather than a dead end | Real waitlist or capacity policy differs |
| D4 | Reveal a minimal optional accommodation field | Proposed | Privacy and access owners | Reduces disclosure and keeps functional need visible | Authorized privacy, retention, or accommodation process exists |
| D5 | Leave reminder unchecked and collect no phone | Proposed | Product and privacy owners | Preserves opt-in and rejects unsupported data collection | Necessity, consent, delivery, and ethical policy are established |
| D6 | Demonstrate recovery with sessionStorage | Proposed | Product, privacy, and security owners | Shows interruption recovery without a server or cookie | Real account, persistence, retention, and security architecture exists |
| D7 | Offer self-service cancellation | Proposed | Product and policy owners | Preserves control and removes staff dependence | Real identity, refund, abuse, or capacity rules require added safeguards |
| D8 | Use dependency-free native controls | Authorized for synthetic proof | Augment example owner | Keeps the example portable and state behavior inspectable | A target stack and design system are supplied |

## Risks

| ID | Severity | Status | Description | Mitigation | Re-entry condition |
| --- | --- | --- | --- | --- | --- |
| R1 | High | Open | Real accommodation free text could collect sensitive or excessive information | Keep proof synthetic; require privacy and access authority before adaptation | Approved data purpose, access, retention, deletion, and support workflow |
| R2 | High | Open | A real cancellation flow could require identity, refund, fraud, or capacity policy | Make no live mutation; retain self-service principle as a proposal | Authorized product and policy rules plus technical design |
| R3 | High | Open | Static and Chrome-headless checks could be misrepresented as accessibility or browser coverage | Preserve explicit evidence boundaries and untested scenarios | Independent manual and target-environment evidence |
| R4 | Medium | Mitigated for proof | Time-zone display could be mistaken for location or source time | Label it as a device setting and retain UTC | Participant comprehension or new time policy |
| R5 | Medium | Mitigated for proof | Session storage can retain synthetic text until tab close or clear action | Warn synthetic-only; provide clear draft and cancellation cleanup | Real privacy and security design before personal data |
| R6 | Medium | Open | Fixed capacity and dates can be mistaken for live truth | Repeat synthetic labeling and make no network request | Real source of truth and stale/concurrency design |
| R7 | Medium | Open | Browser email-format validation does not establish identity or delivery | Call it illustrative and send nothing | Authorized backend validation and notification evidence |
| R8 | Low | Mitigated for proof | Headless visual capture can misrepresent scroll and viewport behavior | Retain stable entry screenshots and exact innerWidth; discard unusable capture | Manual target-browser rendered review |
| R9 | Critical | Blocked outside proof | Deployment or real data processing without product, privacy, security, and release authority | External actions remain unauthorized | Exact owner authorization and independent verification |

No risk is accepted for production. “Mitigated for proof” means the synthetic artifact contains the issue within its declared boundary, not that a real product is safe.
