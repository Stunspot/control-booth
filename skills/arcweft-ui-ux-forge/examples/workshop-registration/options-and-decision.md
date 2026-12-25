# Options and decision

Status: proposed synthetic design decisions; human product review remains required.

## Consequential alternatives

### Option A — one progressive form

Show session selection, minimal contact fields, optional access request, and optional reminder in one page. Reveal accommodation details only after opt-in. Change the primary action between Register and Join waitlist.

**Benefits**

- Keeps local time, capacity, privacy guidance, and entered information visible.
- Makes switching between available and full sessions inexpensive.
- Supports validation and preserved input without cross-step navigation.
- Fits a bounded journey with few required fields.

**Costs and risks**

- Produces a longer narrow-screen page.
- Requires strong headings and grouping.
- Does not prove that real users prefer one page.

### Option B — three-step wizard

Separate session selection, details, and review/confirmation.

**Benefits**

- Reduces the amount visible at once.
- Creates an explicit review step before submission.

**Costs and risks**

- Hides prior context and complicates time or session changes.
- Adds step state, progress semantics, navigation, interruption, and validation recovery.
- Can make a small task feel bureaucratic.
- Requires more implementation and evaluation than the current uncertainty earns.

### Option C — session cards opening a side drawer

Keep session browsing visible and collect details in a drawer.

**Benefits**

- Preserves visual connection to the schedule on wide screens.
- Supports quick comparison.

**Costs and risks**

- Creates narrow-screen and focus-management complexity.
- Risks treating the drawer as a modal without complete semantics.
- Offers no demonstrated advantage for this bounded proof.

## Selected direction

Select Option A for the proof. It provides the smallest complete interaction that exposes all required states and remains editable if future evidence favors a wizard or drawer.

Do not infer user preference from this decision. Revisit when representative task evidence shows excessive scanning, confusion, or abandonment, or when real policy adds enough fields to change the information architecture.

## Supporting decisions

| Decision | Rationale | Revisit trigger |
| --- | --- | --- |
| Show browser-local time and UTC | Give immediate comprehension plus a stable reference without inferring location | Research shows users need event-zone selection or travel planning |
| Keep a full session selectable for waitlist | Make the alternative explicit instead of presenting a dead end | Real capacity or waitlist policy differs |
| Keep expired session visible but disabled | Explain why registration is unavailable and preserve schedule context | Product policy requires hiding past sessions |
| Require only name and email | Demonstrate minimum registration data | Authorized product operations establish other necessary data |
| Reveal optional accommodation details | Minimize disclosure and explain the functional-need boundary | Privacy and access owners approve a different workflow |
| Leave reminder unchecked | Preserve genuine opt-in and avoid coercive no-show tactics | Authorized policy and evidence establish another lawful, ethical default |
| Store recovery data only in sessionStorage | Demonstrate interruption recovery without a backend or cookie | Real privacy, account, persistence, and security design exists |
| Offer self-service cancellation | Preserve user control and avoid staff dependence | Real refund, identity, capacity, or abuse controls require additional steps |
| Use dependency-free native controls | Keep the proof portable and reduce custom-interaction risk | A real product stack and design system are supplied |

Reject the synthetic stakeholder request to collect a phone number and preselect every reminder. The brief provides no necessity, consent, delivery, privacy, or outcome evidence to justify that collection or default.
