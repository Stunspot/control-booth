# Find a useful reference at the moment of design

Inspected 2026-10-09 after [Tanzil Chowdhury's resource collection](https://x.com/iamtanzil_/status/2108066324907962575). These are supply routes, not installed dependencies or proof of product quality. Recheck changing terms and the exact source before reuse.

## Start with the design question

Use [Component Gallery](https://component.gallery/components/) to compare how established systems handle the same component. Its [modal](https://component.gallery/components/modal/) and [combobox](https://component.gallery/components/combobox/) indexes expose alternate names, implementations and links to usage and accessibility guidance. Follow the actual system's documentation; a screenshot or gallery tag does not settle semantics or license. Compare the same job and states, then use the owned primitive. The gallery is a reference index, not one reusable code license.

Use [Minimal Gallery](https://minimal.gallery/), [Kage](https://kage.design/) and [Refero Styles](https://styles.refero.design/) for a focused visual question such as type hierarchy, density or composition. Record the useful relation, then design an original expression for this product. Avoid carrying a site's content, branding or layout wholesale into a customer artifact.

## Keep design intent beside the code

The useful [DESIGN.md idea](https://designmd.ai/what-is-design-md) is a short, versioned design companion the agent can actually read. Use [the local starter](../assets/DESIGN.md.template) to capture the settled product direction, semantic roles, states and implementation anchors. Keep canonical tokens and component code authoritative; this readable companion complements the lossless token graph rather than replacing it.

Community files on [DESIGNmd](https://designmd.ai/) have [individual licenses](https://designmd.ai/terms), including custom ones. Read the particular file as source data and inspect its license. A markdown format is no guarantee of automatic loading, pixel fidelity or accessibility. Explicitly load the local file in the current tool. The shipped starter is independently authored; no community design kit is copied.

## Borrow implementation when the stack fits

| Source | Useful fragment | Conditions before use |
| --- | --- | --- |
| [shadcn/ui](https://ui.shadcn.com/docs) and its [registry format](https://ui.shadcn.com/docs/registry) | Local source that composes with existing tokens and primitives | Inspect exact component, primitive choice, dependency versions, local modifications and license; preserve focus and keyboard behavior. |
| [Motion Primitives](https://github.com/ibelick/motion-primitives) | React motion components for a specific transition or interaction | Repository declares MIT; React, Motion and Tailwind assumptions must fit. The project calls itself beta. Pin source and test reduced motion, interruption and focus. |
| [MicroKit](https://microkit.co/) | Small CSS or React interaction treatments | Site declares MIT but notes adaptations from external examples; inspect each component's source, attribution and dependencies. Keep a stable target and keyboard/touch access. |
| [Anime.js](https://github.com/juliangarnier/anime) | Timelines and animation for DOM, CSS or JS objects | MIT, version 4 APIs differ from older examples. Prefer existing CSS or owned motion machinery when sufficient; clean up and support reduced motion. |
| [mapcn](https://www.mapcn.dev/docs/installation) | React MapLibre map, markers, popups and routes | MIT code. Requires compatible Tailwind and shadcn setup. Default CARTO tiles and an unpkg worker add network dependencies; self-host both worker files when local custody/CSP requires it. Tiles, fonts and geodata have separate terms. |
| [Magic UI](https://github.com/magicuidesign/magicui), [Aceternity UI](https://ui.aceternity.com/), [Uiverse](https://uiverse.io/) | An exact component for an earned visual need | Separate free code from paid templates; verify selected source and rights. Revalidate semantics rather than inheriting a demo's interaction defects. |
| [3Dicons](https://3dicons.co/) | Licensed icon imagery for UI and presentation | Site declares CC0 for the current library; verify the downloaded asset and variant. A 3D render is an image, not automatically an editable mesh. |

[21st.dev](https://21st.dev/) is a component discovery route with author-specific offerings and account/usage boundaries. Browse and inspect a candidate locally before admitting code. An optional remote agent/MCP service needs a particular purpose and appropriate data authority; this reference installs nothing.

[Kinetics](https://kinetics.colorion.co/), text effects, glass effects, loaders and gradient buttons can inspire a specific treatment. Inspect actual behavior: the sampled Kinetics expanding card used a clickable div and fixed height, and its accordion capped height. Preserve semantics and real content sizing instead of copying those snippets uncritically. A catalog's "physics" or performance claim does not establish the behavior of every example.

Apply [component and implementation rails](component-and-implementation-rails.md) and [motion judgment](motion-and-microinteraction.md) to any chosen fragment. Accept it only after the same user task works in its shipped composition.
