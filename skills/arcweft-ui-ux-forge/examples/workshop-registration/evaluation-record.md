# Evaluation record

Status: locally evaluated interactive prototype; case-schema and declared-artifact hash validation passed.

Observation cutoff: 2026-08-14T15:19:52-05:00

## Environment

- Google Chrome 151.0.7922.139 headless for accepted runtime observations.
- Node v25.2.0 for JavaScript syntax parsing.
- Python 3.14.0 for repository validators and contrast arithmetic.
- Browser-reported time zone: America/Chicago.
- Browser-reported reduced-motion preference: reduce.
- All inputs and values were synthetic.
- No network, backend, external design tool, analytics, participant, or production system was used.

A local Edge headless attempt detached without returning DOM evidence. Its isolated test processes ended and its temporary profiles were removed. No Edge or cross-browser result is accepted.

## Commands and bounded results

Run from examples/workshop-registration unless otherwise noted.

| Probe | Invocation shape | Result | Supported boundary |
| --- | --- | --- | --- |
| JavaScript syntax | node --check prototype/app.js | Exit 0 | Parse validity only |
| Static HTML | python ../../scripts/inspect_html.py prototype/index.html --root prototype --json | Valid; 0 errors; 0 warnings; 2 local references checked | Static structure and local references only |
| Primary contrast | python ../../scripts/contrast.py "#4B2E83" "#FFFFFF" --minimum 4.5 --json | 10.40785; threshold met | Arithmetic for this pair only |
| Text contrast | python ../../scripts/contrast.py "#21172F" "#F7F5FC" --minimum 4.5 --json | 15.812007; threshold met | Arithmetic for this pair only |
| Error contrast | python ../../scripts/contrast.py "#8A1538" "#FFF0F4" --minimum 4.5 --json | 8.473118; threshold met | Arithmetic for this pair only |
| Narrow self-test | Chrome headless, local file URL with ?selftest=1, requested 390x844 | Exit 0; 12/12 passed; innerWidth 526; one session column | Named local state transitions in that environment |
| Wide self-test | Chrome headless, local file URL with ?selftest=1, requested 1280x900 | Exit 0; 12/12 passed; innerWidth 1254; three session columns | Named local state transitions in that environment |
| Reduced motion | Same two self-tests under host reduce preference | transitionDuration 0s; both checks passed | Computed reduced-motion rule only |
| Final case validation | python ../../scripts/validate_case.py experience-case.json --schema ../../schemas/experience-case.schema.json --require-artifacts --json | Valid; 0 errors; 0 warnings; 15 declared artifacts checked | Structure and declared local artifact hashes only |

The headless browser's effective viewport differs from the requested outer window. Record and use innerWidth for responsive evidence.

## Synthetic self-test observations

Both accepted Chrome runs reported all 12 checks passing:

1. Local-time context and UTC reference present.
2. Expired-session explanation reached and status notice focused.
3. Validation summary focused and entered name preserved.
4. Accommodation privacy boundary and conditional error present.
5. Interruption view reached and heading focused.
6. Synthetic values restored and registration heading focused.
7. Available session produced synthetic confirmation with opt-in reminder state.
8. Cancellation confirmation revealed and heading focused.
9. Cancellation cleared synthetic state without a staff path.
10. Full session produced synthetic waitlist confirmation.
11. Narrow or wide computed session columns matched the active breakpoint.
12. Reduced-motion transition duration became 0s when the host requested reduction.

These are scripted DOM and computed-style observations. They are not participant, keyboard-only, assistive-technology, cross-browser, accessibility-conformance, privacy, security, or production evidence.

## Visual inspection

### prototype/evidence/narrow-entry.png

Observed a clear synthetic boundary, readable hero hierarchy, device-zone explanation, UTC reference, stacked context facts, and the beginning of the registration surface without visible horizontal overflow in the captured 526-pixel-wide region.

### prototype/evidence/wide-entry.png

Observed three differentiated session states in one row, local and UTC times, the closed-session state and Why registration is closed control, paired contact fields, optional support controls, consistent grouping, and no visible horizontal overflow in the captured 1254-pixel-wide region.

The screenshots are visual records of two Chrome-rendered entry states only. They do not establish focus order, keyboard operation, assistive-technology behavior, full-page content at every size, color perception, or usability.

## Scenario dispositions

| Scenario | Status | Evidence and limit |
| --- | --- | --- |
| Local-time comprehension surface | Passed locally | Device zone and UTC rendered; comprehension by users not tested |
| Available registration | Passed locally | Synthetic confirmation observed |
| Full session and waitlist | Passed locally | Synthetic waitlist confirmation observed |
| Expired session | Passed locally | Disabled choice and focused explanation observed |
| Minimal accommodation and privacy boundary | Passed locally | Conditional disclosure and validation observed; policy not approved |
| Reminder opt-in | Passed locally | Default-off control and opted-in confirmation observed; no delivery |
| Validation and preserved input | Passed locally | Error summary focus and retained value observed |
| Interruption and recovery | Passed locally | Same-tab synthetic values and focus restored |
| Confirmation and cancellation | Passed locally | Self-service synthetic cancellation observed |
| Responsive states | Passed for tested Chrome widths | One and three computed columns plus two screenshots |
| Reduced-motion rule | Passed in tested Chrome environment | Host requested reduce; computed transition duration 0s |
| Programmatic focus | Passed for named transitions | activeElement checks passed |
| Keyboard-only task completion | Not run | Native controls and source order exist; manual traversal absent |
| Assistive technology | Not run | No AT environment used |
| Representative participants | Not run | No usability or comprehension claim |
| Cross-browser and device lab | Not run | Edge attempt yielded no accepted evidence |
| Compliance | Not assessed | No legal or formal accessibility claim |
| Production and outcomes | Not run | No service, deployment, analytics, or real behavior |

## Findings and revisions

- The first combined write exceeded the Windows command-length limit. Rewrote app.js in bounded byte chunks; no runtime guarantee was taken from the failed write.
- The Edge headless method yielded no DOM result. Cleaned its isolated temporary state and switched once to Chrome.
- A headless final-state screenshot produced an unusable blank scroll capture. Removed that evidence file and retained stable narrow and wide entry screenshots instead. Runtime DOM evidence still covers confirmation and waitlist.
- No observed deliverable defect remains in the bounded local checks.

## Untested boundaries

Representative-user usability and time comprehension; keyboard-only end-to-end operation; screen-reader and other assistive-technology behavior; browser and device coverage beyond accepted local Chrome headless; real localization and daylight-saving cases; backend validation, concurrency, capacity, persistence, notifications, identity, cancellation authority, privacy, security, legal or accessibility conformance; production deployment; and user or business outcomes.

## Current package index repair — 2026-10-07

The browser observations above retain their original 2026-08-14 cutoff. A later package review found that four recorded artifact hashes did not match the shipped HTML entry, expected-results guide and two screenshots. Their files were unchanged from the repository baseline. The current case index now identifies the actual shipped artifacts; the prior index and failed validation are retained in the estate repair record. Re-indexing does not establish why the earlier hashes differed or re-run the historical browser observations. The documented static HTML, artifact-validation and contrast commands were checked again for the repaired package. No new browser, participant, assistive-technology or outcome claim follows from this correction.
