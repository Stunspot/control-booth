# Current UI/UX authorities

Evidence cutoff and access date: 2026-08-25

Use this register to identify what kind of authority supports a claim about an interactive product or interface. It supports Paige's judgment; it does not replace it. Preserve the difference between a normative standard, informative guidance, a platform convention, a vendor workflow, a draft, and a jurisdictional rule.

## Web authorities when the target is web

| Authority | Current status at cutoff | Supports | Boundary |
| --- | --- | --- | --- |
| [Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/) | W3C Recommendation, current edition 12 December 2024 | Testable web-content accessibility success criteria and conformance requirements | Supporting Understanding and Techniques material is informative. A design, lint result, or partial test does not establish conformance. |
| [WAI-ARIA 1.2](https://www.w3.org/TR/wai-aria/) | W3C Recommendation, 6 June 2023 | Roles, states, and properties where host-language semantics are insufficient | Prefer native HTML semantics. ARIA does not supply behavior, focus management, keyboard support, or usability by itself. |
| [HTML Living Standard](https://html.spec.whatwg.org/multipage/) | WHATWG Living Standard, last updated 11 August 2026 at access | Native elements, document semantics, forms, and browser interaction behavior | It is a living source. Recheck the relevant section before a consequential implementation claim. |

## Informative and draft accessibility guidance

- [ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/) is informative WAI guidance for accessible widget structure and keyboard behavior. Its examples teach patterns; they are not a blanket production guarantee.
- [How to Meet WCAG 2.2](https://www.w3.org/WAI/WCAG22/quickref/), Understanding documents, and Techniques help interpret and implement WCAG. They do not add normative success criteria.
- [Making Content Usable for People with Cognitive and Learning Disabilities](https://www.w3.org/TR/coga-usable/) is a W3C Working Group Note dated 29 April 2021. It is supplemental, nonnormative, and described by W3C as work in progress.
- [Involving Users in Web Projects for Better, Easier Accessibility](https://www.w3.org/WAI/planning/involving-users/) is official WAI process guidance. Combine user involvement with standards evaluation; neither substitutes for the other.
- [WAI-ARIA 1.3](https://www.w3.org/TR/wai-aria-1.3/) is a W3C Working Draft dated 4 June 2026. Monitor it; do not silently turn draft features into the release baseline.

## Human-centred design and usability standards

| Authority | Status at cutoff | Scope |
| --- | --- | --- |
| [ISO 9241-210:2019](https://www.iso.org/standard/77520.html) | Edition 2, published July 2019; confirmed 22 May 2025 | Human-centred design principles and activities across an interactive system life cycle |
| [ISO 9241-11:2018](https://www.iso.org/standard/63500.html) | Edition 2, published March 2018; currently confirmed | Usability definitions, concepts, and context of use |
| [ISO 9241-110:2020](https://www.iso.org/standard/75258.html) | Edition 2, published May 2020; confirmed 30 October 2025 | General interaction principles |
| [ISO 9241-115:2024](https://www.iso.org/standard/80773.html) | Edition 1, published March 2024 | Conceptual, user-system interaction, user-interface, and navigation design |
| [ISO 9241-112:2025](https://www.iso.org/standard/87518.html) | Edition 2, published June 2025 | Presentation of information across visual, auditory, and tactile or haptic modalities |

ISO abstracts establish scope, not the full requirements. The standards are copyrighted and commonly paywalled. Do not reproduce their text or checklists, infer unseen requirements, or claim ISO conformance without lawful access to the applicable full standard and suitable evaluation.

## Platform conventions

These are target-specific conventions, not universal UI laws. Load and apply the relevant source when the target platform becomes material; do not translate a native interface into web patterns merely because web guidance is convenient.

- Apple: [Human Interface Guidelines design principles](https://developer.apple.com/design/human-interface-guidelines/design-principles), [accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility), and [inclusion](https://developer.apple.com/design/human-interface-guidelines/inclusion) are living Apple guidance.
- Google: [Android mobile design](https://developer.android.com/design/ui/mobile), [accessibility design](https://developer.android.com/design/ui/mobile/guides/foundations/accessibility), and [accessibility implementation principles](https://developer.android.com/guide/topics/ui/accessibility/principles) are living Android guidance. The implementation-principles page was last updated 16 June 2026 at access.
- Microsoft: [Fluent 2 accessibility](https://fluent2.microsoft.design/accessibility), [design resources](https://fluent2.microsoft.design/get-started/design), and [development resources](https://fluent2.microsoft.design/get-started/develop) are living Fluent guidance. The accessibility page currently names WCAG 2.1 AA; use WCAG 2.2 as the current W3C web reference rather than inheriting an older target.
- Web implementation exemplar: the [U.S. Web Design System accessibility program](https://designsystem.digital.gov/documentation/accessibility/) documents component testing and an accessibility conformance report for USWDS 3.11.0 assessed in March 2025. It is evidence about that system, not every implementation that uses it.

Summarize and link platform guidance. Do not redistribute proprietary design kits, fonts, icons, screenshots, or brand assets under an assumed license.

## Design-to-code and component workflows

| Authority | Status at cutoff | Evidence boundary |
| --- | --- | --- |
| [Design Tokens Format Module 2025.10](https://www.w3.org/community/reports/design-tokens/CG-FINAL-format-20251028/) | Final Community Group Report, 28 October 2025; described as stable | A versioned token-interchange specification intended for implementation. It explicitly is not a W3C Standard. |
| [Figma Dev Mode guide](https://help.figma.com/hc/en-us/articles/15023124644247-Guide-to-Dev-Mode) | Living vendor documentation | Optional inspection, annotation, status, and code-linking workflow; not a runtime dependency or universal handoff method. |
| [Storybook 10.5](https://storybook.js.org/releases/10.5) and [Storybook accessibility testing](https://storybook.js.org/docs/writing-tests/accessibility-testing) | Current release observed: 10.5, July 2026; individual 10.5 features are labeled preview or experimental where applicable | Optional component-state documentation and automated checks. Automated findings are partial and require manual interpretation and broader evaluation. |

Implement formats and code only under their applicable licenses. Keep copied vendor documentation and proprietary assets out of runtime cargo.

## Informative UI craft and implementation-practice sources

These sources are examples and practice signals, not normative standards or product authority. Arcweft adapts useful mechanisms in original language and keeps the target platform, codebase, local system, accessibility obligations, evidence, and authorized owner above them.

- [Emil Kowalski skills](https://github.com/emilkowalski/skills) and [You Don’t Need Animations](https://emilkowal.ski/ui/you-dont-need-animations) inform frequency-aware motion restraint, causal feedback, interruption, and observation. Exact repository revision and file hashes are recorded in maintainer provenance.
- [ibelick UI Skills](https://github.com/ibelick/ui-skills) informs existing-system-first improvement and evidence-bounded design-system reconstruction.
- [Jakub Krehel skills](https://github.com/jakubkrehel/skills) informs optical, surface, icon, and slowed-motion inspection.
- [Impeccable](https://github.com/pbakaus/impeccable) informs whole-path craft coverage and repair-order triage.
- [COSS UI](https://coss.com/ui) and [ReUI components](https://reui.io/components) inform component discovery and exact composition/API verification. Their catalogs and agent services are optional external sources, not Arcweft dependencies or blanket accessibility guarantees.
- [Design System Checklist](https://www.designsystemchecklist.com/) informs governance questions only. No reusable content license was established, so no checklist text is copied.

Recheck living sites and vendor documentation when a target decision depends on them. Verify the exact installed library version and local source before writing component APIs. Do not transfer private material to a hosted service without exact authority.
## Privacy and deceptive-design authorities

These sources have different legal scopes. They identify issues to surface, not universal legal conclusions.

- [EDPB Guidelines 4/2019 on Data Protection by Design and by Default](https://www.edpb.europa.eu/documents/guideline/guidelines-42019-on-article-25-data-protection-by-design-and-by-default_en): final 20 October 2020; GDPR-focused guidance.
- [EDPB Guidelines 03/2022 on deceptive design patterns](https://www.edpb.europa.eu/documents/guideline/guidelines-032022-on-deceptive-design-patterns-in-social-media-platform_en): version 2.0, final 24 February 2023; scoped to social-media platform interfaces under data-protection law.
- [Digital Services Act, Regulation (EU) 2022/2065, Article 25](https://eur-lex.europa.eu/eli/reg/2022/2065/oj): jurisdictional rule for online platforms concerning interface design and organization.
- [FTC, Bringing Dark Patterns to Light](https://www.ftc.gov/reports/bringing-dark-patterns-light): September 2022 staff report; enforcement-risk taxonomy and examples, not a standalone rule.
- [California Privacy Protection Agency, Avoiding Dark Patterns advisory](https://cppa.ca.gov/announcements/2024/20240904.html): September 2024 enforcement advisory concerning clear language and symmetry in privacy choices under California law.

Record jurisdiction, product scope, and responsible human authority before applying a legal requirement. Do not describe this Augment's guidance as legal advice or certification.

## Source custody and refresh rules

1. Cite the official URL, source kind, version or publication date, and this access date.
2. Link and synthesize in original language; do not mirror a standard or vendor manual into the skill.
3. Keep normative requirements separate from informative techniques and examples.
4. Keep drafts visibly provisional. Recheck them before use; never promote them by convenience.
5. Recheck living platform and vendor guidance when the target platform or tool becomes material.
6. Recheck jurisdictional sources and applicability with the responsible legal or privacy authority before a consequential claim.
7. State what was inspected and tested. Never let a source citation impersonate observed accessibility, usability, implementation health, or compliance.
