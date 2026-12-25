# Accessibility and inclusive interaction

Authority access date: 2026-08-14

## Contents

- [Specify accessibility as journey behavior](#specify-accessibility-as-journey-behavior)
- [Use native meaning before custom behavior](#use-native-meaning-before-custom-behavior)
- [Make the complete path operable](#make-the-complete-path-operable)
- [Make content and change understandable](#make-content-and-change-understandable)
- [Preserve perception across presentation changes](#preserve-perception-across-presentation-changes)
- [Include disabled people without turning them into props](#include-disabled-people-without-turning-them-into-props)
- [Evaluate in evidence layers](#evaluate-in-evidence-layers)
- [Write claims at the evidence level](#write-claims-at-the-evidence-level)
- [Primary sources](#primary-sources)


Apply this guidance to the requested interface responsibility and target platform named in the experience contract. For web targets, use [WCAG 2.2](https://www.w3.org/TR/WCAG22/) for normative web success criteria, [HTML](https://html.spec.whatwg.org/multipage/) and [WAI-ARIA 1.2](https://www.w3.org/TR/wai-aria/) for semantics, and WAI resources for informative practice. For native and device targets, use the platform accessibility APIs, current official platform guidance, supported assistive technologies, and applicable legal or procurement requirements. Paige still owns the context-sensitive interaction decision.

Do not call a design, prototype, generated implementation, automated scan, or short manual pass accessible or compliant without evidence that supports that exact claim.

## Specify accessibility as interface behavior

For every critical, alternate, error, recovery, permission, empty, loading, success, and interrupted state, record:

| Concern | Required annotation in `interaction-spec.md` |
| --- | --- |
| Purpose and structure | Visible purpose, heading and landmark placement, content order, and relationships that remain available without styling |
| Control identity | Visible label, accessible name, native element or justified role, current state, and available action |
| Input | Keyboard, pointer, touch, voice or switch implications, plus an alternative to any complex gesture or dragging action |
| Focus | Entry point, logical movement, visible treatment, behavior after updates, and return point after a temporary surface closes |
| Feedback | Visible response, programmatic status or error announcement where needed, timing, and recovery action |
| Platform adaptation | What reflows, resizes, changes density, changes navigation, scrolls, truncates, persists, or changes priority across supported windows, device classes, orientations, system text settings, zoom, and input modes |
| Sensory alternatives | Text or structural equivalent for color, position, shape, sound, motion, imagery, and media |
| Evidence | Criterion or pattern consulted, inspection performed, result, environment, and untested boundary |

A happy-path screen is not the interface. Trace the person through the requested task, alternate paths, failure, withdrawal, interruption, and safe return without requiring hidden knowledge or a specific input device.

## Use native meaning before custom behavior

- Choose the target platform's native semantic control or established accessible component when its meaning and behavior match the task. Do not rebuild buttons, links, headings, lists, form controls, tables, dialogs, menus, or selection controls from generic primitives for visual convenience.
- Keep visual, reading, navigation, and focus order coherent when layout or window state changes.
- Associate each input with a persistent, meaningful label. Keep the visible label within the programmatic name where the platform exposes one so voice and switch users can invoke what they perceive.
- Expose structure, names, descriptions, values, relationships, errors, and status changes through the target accessibility API. Appearance alone is not structure.
- For web targets, prefer native HTML and use ARIA only where HTML cannot express the required semantics. Keep role, state, property, focus, keyboard behavior, and visual feedback synchronized; consult the [ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/) before inventing a widget.
- For native targets, inspect the actual platform accessibility tree or equivalent and exercise supported assistive technologies where the claim requires it.

## Make the complete path operable

- Make every action available from every input mode the target promises, including keyboard operation where the platform supports it, without a trap. Preserve a visible focus indicator and prevent sticky regions, overlays, or animation from obscuring it.
- When focus moves because a dialog, menu, error summary, route change, or injected state requires it, move it deliberately and document the reason. Return focus to a logical control when the temporary context closes.
- Provide a single-pointer alternative to multipoint or path-based gestures. Provide a non-drag alternative when the task uses dragging. Avoid hover-only disclosure and actions.
- Evaluate target size and spacing against WCAG 2.2 criterion 2.5.8 and its exceptions. A platform convention may recommend a larger target, but do not turn one platform's measurement into a universal web rule.
- Do not bind essential operation to device motion, timing precision, or one orientation unless the task truly requires it and the applicable criterion permits it.
- Preserve skip or bypass mechanisms where repeated blocks precede the journey's work.

## Make content and change understandable

- Use concrete labels and instructions that state the expected action or input. Do not use placeholder text as the only label.
- Put essential context before commitment: scope, price or cost, local date and time, data requested, consequence, and what happens next.
- Identify an error in text, associate it with the affected control, explain how to correct it when known, and preserve valid input. Do not erase a person's work as punishment for one invalid field.
- For a failed submission, keep a visible summary and field-level guidance. Set focus only when doing so helps recovery and does not create a new surprise.
- Announce important asynchronous changes without stealing focus unnecessarily. Loading, saved, added-to-waitlist, expired-session, and cancellation states need perceptible feedback.
- Keep help, navigation, and repeated controls consistent. Avoid requiring the person to re-enter information already supplied in the same process unless necessary for security or correctness.
- Avoid memory puzzles and cognitive-function tests in authentication. Apply WCAG 2.2 accessible-authentication requirements to the applicable flow and document exceptions rather than improvising them.
- Use plain, direct language and familiar patterns. The [W3C cognitive-accessibility note](https://www.w3.org/TR/coga-usable/) offers supplemental patterns, but it is nonnormative and does not establish WCAG conformance.

## Preserve perception across presentation changes

- Never use color as the only carrier of meaning. Pair it with text, shape, iconography, pattern, or structure that remains understandable.
- Calculate contrast deterministically, then inspect the real state and context. WCAG 2.2 commonly requires 4.5:1 for normal text, 3:1 for large text, and 3:1 for applicable user-interface components and meaningful graphical objects; consult the exact criteria and exceptions before recording a pass.
- Test normal, hover, focus, active, selected, disabled, error, and visited states. A palette-level calculation does not prove component-level contrast.
- Support text scaling, contrast, magnification or zoom, window resizing, orientation changes, and layout adaptation without loss of content or function. For web targets, inspect reflow and the applicable WCAG zoom conditions; for native targets, exercise supported operating-system text and display settings. Document any content that legitimately requires two-dimensional layout.
- Let content wrap. Treat truncation as a documented exception with a way to obtain the full value. Check long names, translated text, validation messages, high zoom, and user-generated content.
- Provide text alternatives for informative images and an empty alternative for decoration. Describe purpose and relevant information, not pixels or decorative trivia.
- Give media the applicable captions, transcript, audio description, controls, and alternatives. A generated caption is a candidate until checked.
- Avoid flashing and offer control over nonessential animation. Respect reduced-motion preferences where the implementation can, while preserving state change and task comprehension.

## Include disabled people without turning them into props

Follow [WAI guidance on involving users](https://www.w3.org/WAI/planning/involving-users/) when participant work is authorized.

- Include people with relevant disabilities and varied assistive-technology experience early enough to change the design, not only after polish.
- Obtain informed consent, protect privacy, meet access needs, compensate appropriately, and allow withdrawal. Participant contact and research operations require explicit authority.
- Do not generalize one participant's behavior to everyone with the same disability. Report participant characteristics, task, environment, method, and limits.
- Treat a persona, simulated impairment, AI critique, or expert inspection as a hypothesis source. None is a replacement for people using their own strategies and technology.
- Combine representative-user evaluation with standards inspection. User feedback can expose real barriers but cannot cover every disability, technology, or success criterion.

## Evaluate in evidence layers

Run only layers supported by the environment and keep their claims separate.

1. **Specification inspection:** Map the applicable platform requirements or guidance, native semantics, focus and navigation behavior, errors, adaptation states, and content alternatives. For web work, include relevant WCAG criteria and APG patterns. Establishes design intent only.
2. **Deterministic inspection:** Calculate contrast and inspect bounded HTML invariants. Establishes only the properties checked by the script on the exact artifact.
3. **Target-runtime manual pass:** Exercise promised input modes, visible focus or selection, text and display scaling, layout adaptation, reduced motion, pointer or gesture alternatives, content extremes, and failure recovery in the named runtime, platform, device or window state, and settings.
4. **Assistive-technology pass:** Exercise the named responsibility with the identified runtime, operating system, screen reader or other technology, version, and settings. One combination does not establish interoperability everywhere.
5. **Representative-user evaluation:** Observe authorized participants performing named tasks and report the sample and method. Findings remain bounded to that evaluation.
6. **Formal conformance work:** Requires the applicable scope, complete processes, accessibility-supported technologies, sufficient evaluation, and accountable reviewer. It is not inferred from the earlier layers.

Automated results contain false negatives, false positives, and items that require human judgment. A clean scan never means “no accessibility issues.”

## Write claims at the evidence level

Prefer:

- “The interaction specification maps the bounded journey to the listed WCAG 2.2 criteria.”
- “Static inspection found no detected unlabeled form controls in the exact HTML candidate.”
- “Keyboard operation was observed for the named path in runtime X at version Y.”
- “Screen-reader behavior, representative-user usability, and formal conformance were not evaluated.”

Avoid:

- “WCAG compliant” from a checklist, linter, contrast calculation, or partial flow.
- “Accessible by design” without implementation and evaluation evidence.
- “Works with screen readers” when no identified screen-reader and target-runtime combination was exercised.
- “Usable for everyone,” which no bounded evaluation can establish.

Record defects by user consequence and blocked task, not by cosmetic embarrassment. Repair the journey, rerun the affected evidence layer, and retain the untested boundary.

## Primary sources

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) — normative W3C Recommendation.
- [WAI-ARIA 1.2](https://www.w3.org/TR/wai-aria/) — normative W3C Recommendation.
- [HTML Living Standard](https://html.spec.whatwg.org/multipage/) — normative living web specification.
- [ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/) — informative pattern guidance.
- [Making Content Usable for People with Cognitive and Learning Disabilities](https://www.w3.org/TR/coga-usable/) — nonnormative W3C Working Group Note.
- [Involving Users in Web Projects](https://www.w3.org/WAI/planning/involving-users/) and [Involving Users in Evaluation](https://www.w3.org/WAI/test-evaluate/involving-users/) — informative WAI process guidance.
