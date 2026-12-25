# Component and implementation rails

## Select semantics before a catalog entry

Start with the actor's job, state model, input behavior, accessibility semantics, platform, and failure behavior. Identify the native or existing local primitive that already owns those obligations. A segmented visual treatment, for example, does not decide whether the behavior is tabs, navigation, a radio group, or a toggle group.

Use this preference order:

1. sound platform-native or repository-local component;
2. composition of compatible local primitives;
3. already-approved library component used according to its installed version;
4. externally sourced component after fit, license, dependency, security, maintenance, and migration review;
5. custom behavior only when the preceding rails cannot meet the need.

Never mix primitive systems within one interaction surface merely to obtain a visual variant. Never rebuild keyboard, focus, announcement, dismissal, or validation behavior by hand when a sound owned primitive already provides it.

## Inspect before writing code

For the exact target revision, inspect:

- package manager, framework, language, rendering model, and server/client boundary;
- installed versions, imports, aliases, styling system, tokens, themes, directionality, and icon system;
- local component source, stories or examples, tests, and nearby consumers;
- dependency and generated-file policy, network permissions, and release constraints;
- primitive-specific composition, portal, focus, error, form, and controlled-state contracts.

Do not invent an API from memory. Documentation, registry listings, examples, and generated snippets are candidate evidence; verify the exact installed source or current authoritative documentation before implementation. Search narrows candidates. It does not establish fit. Use [the UI source quarry](ui-source-quarry.md) when a comparison or implementation fragment would resolve the current design question.

## Admit an external component deliberately

Before adding or copying an external component, record:

| Question | Evidence needed |
| --- | --- |
| Semantic fit | The component matches the interaction contract, not just the appearance |
| Stack fit | Framework, versions, rendering mode, styling, directionality, and platform are compatible |
| Accessibility basis | Roles, names, focus, keyboard or input behavior, errors, and announcements are inspectable |
| Dependency surface | Direct and transitive packages, generated files, remote calls, and update mechanism are understood |
| Rights | Code, assets, fonts, icons, and examples have compatible licenses and attribution handling |
| Maintenance | Source, version, ownership, changelog, migration path, and local custody are known |
| Validation | Type, lint, build, unit, interaction, accessibility, SSR or hydration, and target-runtime checks are selected as relevant |

An agent-oriented remote search or component service is optional tooling, not a runtime dependency. Do not send private code, designs, or customer material to it without exact authority. Preserve the exact component source and license in local custody when the distribution model requires it.

## Compose without losing invariants

Follow one library's documented trigger, popup, portal, field, group, and controlled-state hierarchy at a time. Preserve complete label, description, error, and confirmation structures. Set explicit control types where the platform requires them. Keep DOM order, focus restoration, dismissal, escape behavior, input modality, and server-rendering constraints intact.

Style through the local system rather than forking vendor internals casually. If custom composition is necessary, state which invariant remains supplied by the primitive and which behavior Arcweft now owns and must test.

## Validate the real rail

Run the narrowest credible checks for the chosen surface: static types or compilation, lint, existing tests, component tests, keyboard and focus paths, names and errors, relevant state transitions, themes, directionality, reduced motion, narrow and wide layouts, server rendering or hydration, and the actual target runtime. Exercise the imported component in the same composition in which it will ship.

Report the exact library and version, component source, local modifications, checks, untested boundaries, update or rollback path, and any external service or dependency not admitted. Installed code observed in one scenario is not proof that the library, every component, or production environment is healthy.
