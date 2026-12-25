# MainFrame example — Workshop Finder

**Fidelity:** annotated low-fidelity design, with a practitioner walkthrough. All names, sessions and policies are synthetic. This artifact establishes design intent; no interface, persistence backend, participant study or business outcome has been observed.

## Intent, user and success

A returning community member wants to find one suitable workshop and register or join its waitlist in a single session. Assume a responsive web app, signed-in member, known local time zone and optional email reminders. An unfamiliar visitor must also discover subjects without knowing a search term. Strategic purpose: help people choose confidently and complete registration without staff assistance. Desired success: a person can compare time, skill level and seat status, make an informed choice, receive an explicit registration/waitlist result and return to it. These are acceptance intentions, not measured conversion or no-show results.

## Theme becomes interaction

Theme: a calm field notebook; warm paper, readable ink, fine ruled boundaries, purposeful margin notes, curiosity without disorientation.

| Need | Promise | Mechanism | Expected benefit | Check |
| --- | --- | --- | --- | --- |
| Discover a subject | Exploratory calm | Literal subject shelves and useful previews | Choose without a supplied search term | Enter W1 with no query and reach a relevant W3 |
| Compare two choices | Keep bearings | Explicit compare tray; same decision fields | Compare without remembering values | W4 reveals time, level and seats together |
| Recover after an exception | Nothing quietly disappears | Retained filters, selection and named receipt | Resume without rebuilding the choice | Interrupt W5 and return to the same session |

A decorative map was considered and rejected: these workshops are chosen by subject, timing and level, rather than geographic or causal relationships. The comparison view serves an actual choice. Literal labels carry function; notebook motifs provide grouping rather than replacement vocabulary.

## Objects and route

A Subject groups Workshops; each Workshop has Sessions with time, time zone, level and capacity. A Member holds a Comparison selection and a Registration or Waitlist entry, plus Preferences. Members read public session information and manage only their own entries. Registration requires acknowledged capacity; a cached seat count cannot confirm a booking.

Route: W1 → W2 → W3 → W5 → W5 receipt → W1. Optional comparison: W2/W3 → W4 → W3/W5. W6 returns to its originating view. Browser Back restores filters, scroll and comparison selection. Settings do not interrupt the task by becoming mandatory onboarding.

Legend: `[P: action → W#]` is primary; `[S: action → W#]` is secondary. `{state}` marks a condition; `(note)` is an annotation, not displayed copy. Tab order follows reading order. IDs identify view variants as well as full pages.

## Connected wireframes

### W1 — overview / first entry / return

```text
+ Workshop Finder ------------------- [Preferences → W6] +
| Find a workshop that fits your week                    |
| Browse by subject: Writing (8) | Making (6) | Music (4) |
| [P: Browse workshops → W2]                             |
| Your next workshop: Printmaking basics / Thu 6 pm      |
| Registered · [S: View registration → W5 receipt]        |
| {new member: No registrations yet. Browse to begin.}   |
+-------------------------------------------------------+
```

Attention: purpose, discovery, then existing commitment. Subject links open filtered W2. Return opens the saved entry, not a new registration. Empty commitment explains how to begin.

### W2 — primary working view / discover and select

```text
+ [Overview → W1]  Workshops                              +
| Subject [Making v]  When [This week v]  [Clear filters]  |
| 6 workshops · times shown in America/Chicago            |
| Printmaking basics · beginner · Thu 6 pm · 3 seats      |
| [P: View session → W3] [S: Add to comparison → W4 tray]  |
| Clay handbuilding · beginner · Sat 10 am · Full         |
| [View session → W3] [Add to comparison → W4 tray]        |
| Compare selected (2) [S: Compare → W4]                  |
+-------------------------------------------------------+
```

Attention: filter context, choice fields, then actions. Results expose subject, level, local time and capacity before opening detail. Adding to comparison keeps W2 visible, updates the tray and announces the selected count; the separate Compare action opens W4. Filter changes preserve comparison but mark items outside the filter.

### W3 — session detail / drill-down

```text
+ [Back to results → W2, retain position]                 +
| Printmaking basics · Beginner · 90 minutes              |
| Thu Oct 22, 6 pm America/Chicago · 3 seats available     |
| You will make: one two-color print                      |
| Bring: clothes you can stain · Materials supplied      |
| [P: Register → W5] [S: Add to comparison → W4 tray]      |
| [What to expect +] [Access and accommodations +]        |
| {full: [P: Join waitlist → W5 waitlist]}                 |
+-------------------------------------------------------+
```

Attention: fit and commitment before submit. Disclosure exposes practical detail without hiding time, level, seat status or access information's location. Expanded content sits under its trigger; collapse preserves focus. A full session states that waiting does not reserve a seat.

### W4 — meaningful comparison / branch

```text
+ [Back to results → W2]  Compare workshops               +
|                       Printmaking       Clay           |
| Level                 Beginner          Beginner       |
| Your local time       Thu 6 pm           Sat 10 am       |
| Duration              90 min            2 hours        |
| Availability          3 seats           Full           |
| Next choice           [Register → W5]   [Waitlist → W5] |
| [Detail → W3] [Remove item] [S: Keep browsing → W2]      |
+-------------------------------------------------------+
```

Attention: aligned tradeoffs, next choice, then extra detail. Removal retains the other item and announces the count; fewer than two selections disables comparison with a visible route to add another. Registration is always bound to the selected session ID.

### W5 — commitment, result and re-entry

```text
+ [Back to session → W3]  Register for Printmaking basics +
| Thu Oct 22 · 6 pm America/Chicago · 90 minutes           |
| Reminders: [ ] Email me a reminder                     |
| [Access request +] (optional, purpose explained)        |
| [P: Confirm registration] [S: Cancel → W3]              |
| {pending: Registering for Printmaking basics...}        |
| {success: Registered. [P: Done → W1] [View details]}     |
| {waitlist: Joined waitlist. A place is not reserved.}   |
+-------------------------------------------------------+
```

The W5 waitlist variant changes the heading to "Join the waitlist for Clay handbuilding," the primary action to "Confirm waitlist entry," and pending status to "Joining the waitlist for Clay handbuilding..." Its receipt says "Joined waitlist. A place is not reserved," and its management action is "Leave waitlist." It shares the same form structure, but never labels a waitlist action as registration.

Attention: exact commitment, optional choices, submit, then explicit outcome. Reminder defaults come from W6 but remain editable. Pending submission freezes only conflicting fields/navigation in this form and keeps named status and recovery visible. A draft holds the session and reminder choice; an acknowledged result becomes a receipt. Capacity conflict retains the choice and offers Join waitlist or Back to results. A transport failure with unknown outcome opens a reconciliation state before retry, preventing a second blind registration. The receipt offers self-service cancellation with clear effect and returns to W1 after acknowledgement.

### W6 — preferences with an intelligible return

```text
+ [Back → originating W#]  Preferences                    +
| Display times in [America/Chicago v]                   |
| Default reminder: [ ] Email reminder                   |
| Follow device motion preference                        |
| [P: Save preferences] [S: Cancel → originating W#]      |
| {success: Preferences saved. [Return → originating W#]} |
+-------------------------------------------------------+
```

Attention: time interpretation then reminder choice. Save applies after acknowledgement; errors retain draft values. Cancel preserves prior saved preferences. Updated timezone changes displayed times, not the session instant. This view is earned by meaningful per-member preferences.

## Components, tokens and copy

Use a Workshop preview with literal fields and separate detail/compare actions; a comparison tray with count/removal; labeled filters; a disclosure with expanded state; a choice form; and a status/receipt panel with named target and recovery. Define focus, selected, disabled, loading, validation and empty variants for those controls. Share field labels across preview, detail, comparison and receipt so the user need not reinterpret them.

Provisional tokens: warm neutral surface, dark ink text, restrained accent for actions, separate warning/error roles with text and icons. Type roles: page purpose, section, object title, decision value, helper/status. Spacing rhythm: 4/8/16/24 units; consistent ruled borders, modest corners, labeled icons, medium result density and generous form targets. Wide layout uses a results column and compare tray; narrow layout is one column. Contrast bands separate primary content from secondary help while keeping all actionable copy legible; final colors require composited contrast checks. Motion communicates disclosure or selection without delaying action; reduced motion uses immediate state change. The motif appears in grouping lines and margin help, never replacing action names. Copy uses plain verbs, exact outcomes and helpful recovery rather than themed riddles.

## State, accessibility and adaptation decisions

| State / trigger | Feedback and next action | Work, focus and recovery |
| --- | --- | --- |
| Empty W2 / no matches | No workshops match; Clear filters | Retain comparison; focus stays on filter |
| Loading/partial W2 | Updating results; last results marked pending | Keep filters and selection; announce completion |
| Error W2 | Could not load workshops; Retry | Preserve query/scroll; return to initiating control |
| Disabled Compare | Select two workshops to compare; Browse | Visible reason and operable route; no color-only cue |
| Hover/focus preview | Same extra summary through labeled Details | Touch and keyboard can open it; focus outline remains |
| Expanded/collapsed W3 | Disclosure state announced | Focus remains at trigger; order follows content |
| Success W5 | Registered / Joined waitlist, named session | Receipt persists; focus moves to result heading |
| Error/conflict W5 | Capacity changed; offer waitlist or browse | Preserve draft; focus error summary then affected action |
| Offline/interrupted W5 | Draft retained on this device, unsent | Resume banner names target; recheck capacity before submit |
| Unknown save result | Checking registration status; show pending/unknown | Reconcile authoritative entry before retry |
| Permission/session expiry | Sign in to continue; draft retained locally | Resume same object after sign-in, disclose local retention |

Semantic headings, lists, labeled native inputs, buttons and links establish reading order. Keyboard follows overview/navigation → filters → results → tray; opening W4/W3 moves focus to its heading and Back restores the invoking choice. Announce meaningful result/count changes without reading the entire result set. Validation has a summary and linked field errors. Contrast, visible focus, zoom/text expansion and touch target dimensions need runtime checks. Never require hover, animation, color or drag as the sole means of completion.

On mobile, the compare tray becomes a labeled bottom summary that avoids covering content; W4 shows two stacked groups with repeated field labels rather than clipped columns. Filters expand in place; clear/apply and active-filter summary remain discoverable. Keep the target, status and primary completion action visible at text scaling extremes. Browser history, draft identity and scroll survive adaptation. A prototype must test whether the tray interferes with the virtual keyboard before acceptance.

## Rationale, critique and acceptance

The overview supports discovery before vocabulary. Preview fields make fit assessable before drilling down. Comparison exposes decision differences together. Separate draft, pending result and receipt states keep feedback truthful and reduce duplicate action. Saved context supports return. The notebook expression reinforces grouping and calm without withholding choices or status.

Critique: can a first-time member identify purpose and a subject; assess fit before commitment; find comparison without coaching; understand register versus waitlist; recover without losing the chosen target; and resume the acknowledged result? Check cognitive friction against the actual task rather than screenshot neatness.

Acceptance scenarios: from W1 with no query, choose Making and reach a useful W3; from W2 select two items and compare the same decision fields in W4; when capacity changes during W5, retain the target and offer an explicit alternative; interrupt an unsent form and resume the same draft; after acknowledgement, W1 opens the matching receipt. A practitioner can trace these in the wireframe; a built prototype must exercise them with keyboard and narrow layouts. Participant comprehension and outcome impact remain unobserved.

Next-pass questions: does account creation belong before browsing or only at commitment? What waitlist expiry/notification policy will the owner authorize? Which draft information may persist on a shared device? These answers would refine identity, recovery and privacy behavior.
