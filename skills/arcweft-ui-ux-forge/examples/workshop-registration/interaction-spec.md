# Interaction specification

## Global behavior

- Identify the page as a synthetic interactive prototype and instruct users not to enter real personal information.
- Expose the browser-resolved time-zone label and a UTC reference.
- Use semantic header, main, sections, headings, form, fieldsets, legends, labels, time elements, status regions, and buttons.
- Keep all behavior local; make no network request.
- Use native controls before custom interaction.

## Session selection

Render three synthetic sessions as radio-card choices in one fieldset.

- Available: enable the radio, show four synthetic seats, and set the submit label to Register for this session.
- Full: enable the radio, show Full — waitlist open, and set the submit label to Join the waitlist.
- Expired: disable the radio, show Registration closed, and provide a focusable Why registration is closed button.
- On selection, apply a visible selected state, announce the result, and retain local and UTC times.
- Do not claim live capacity or reserve a place.

## Required details

Provide Name and Email fields.

- Mark both visibly and programmatically required.
- Use text and email input types with autocomplete disabled because the artifact accepts synthetic data only.
- Validate trimmed name as non-empty.
- Validate email with a bounded illustrative format check; do not claim delivery or identity.
- Preserve values after every validation failure and state transition.

## Accommodation request

Provide an unchecked option labeled I want to request an access accommodation.

When checked:

- Reveal a short textarea.
- Explain: share only the functional access need, such as live captions; do not share medical history.
- Explain that the prototype keeps the synthetic draft only in the current tab and sends nothing.
- Require a non-empty functional request for this proof so the state is testable.
- Hide the textarea and remove its error state when unchecked.

Do not request diagnosis, proof, demographic traits, or unnecessary details.

## Reminder

Provide one unchecked email-reminder option. Explain that it is optional and that this prototype sends nothing. Do not preselect it, add SMS or phone collection, or merge it with required transactional contact.

## Validation and errors

On invalid submit:

1. Preserve every field and selected session.
2. Mark affected controls with aria-invalid.
3. Render one linked summary item per error.
4. Move programmatic focus to the summary.
5. Let each summary link focus the affected control or session group.
6. Keep inline field hints and labels available.
7. Clear each stale error when corrected or when its conditional field is hidden.

Do not use color as the only error signal.

## Interruption and recovery

Autosave the synthetic form state to sessionStorage on input and change. Announce whether the draft was saved or storage was unavailable.

Simulate interruption by hiding the form, showing a recovery panel, and moving focus to its heading. Resume by restoring the saved or in-memory state and focusing the registration heading. On reload, restore a saved form or synthetic confirmation when storage is available.

Provide Clear synthetic draft. Clear stored values and reset the form without affecting anything outside this tab.

## Confirmation and cancellation

For an available session, show a synthetic registration identifier. For a full session, show a synthetic waitlist identifier. Include session title, local time, reminder choice, and whether an access request was included. State that no registration, queue, message, or data transmission occurred.

On cancellation:

- Reveal a confirmation region with Keep my place and Confirm cancellation.
- Move focus to the confirmation heading.
- Return focus to the initiating button when the user keeps the place.
- On confirmation, clear sessionStorage, show cancellation success, and focus its heading.
- Offer Register again without staff involvement.

## Responsive behavior

Below 48rem, stack session cards, form groups, actions, and confirmation details. At or above 48rem, allow session cards and paired contact fields to use columns while preserving source order. Keep controls at usable widths and allow text to wrap without horizontal scrolling.

## Focus and motion

Use a high-visibility focus outline. Preserve native tab order. Move focus only after validation or major view changes where context would otherwise be lost.

Use brief visual transitions for card feedback. Under prefers-reduced-motion: reduce, remove transitions, transforms, and smooth scrolling. Preserve equivalent state information without motion.

## Fidelity and evidence boundary

This is an interactive prototype, not a production implementation. It can demonstrate local behavior, state transitions, semantic intent, responsive rules, and a synthetic self-test. It cannot prove usability, assistive-technology behavior, browser coverage, delivery, persistence, security, privacy sufficiency, compliance, production integration, capacity integrity, or outcomes.
