# Preview Fidelity — Carry the Vision into the Real Interface

When reskinning or building an interface, the approved direction is an acceptance target—not loose mood-board inspiration that can be quietly swapped for a generic template in related hex colors. Both working behavior and visual presence must arrive before you call a skin applied.

## Distinguish concept art from a live preview

- Prefer rendering previews directly in the real target stack with representative content and working controls.
- Whenever you generate an interface mockup with an image model, label it plainly as **concept art** rather than a screenshot. Before inviting the user to lock onto a concept image, check the target stack's actual boundaries and flag anything that would require custom shaders, assets, or layout restructuring so expectations stay grounded.
- Once a direction is chosen, translate its defining visual relationships into a brief concrete commitment: spatial hierarchy and pane proportions, surface material (translucent glass, matte paper, brushed dark metal), edge lighting and shadow depth, display vs. reading typography, control styling, and motion restraint.

## Build relationships, not just CSS variables

Loading four color tokens into `:root` does not embody a theme. Construct the optical and spatial grammar the theme promises: if the theme calls for suspended darkglass with crimson signal traces, keep broad substrates quiet and neutral-dark, build subtle edge reflection and depth separation, reserve crimson for active traces, ports, and focus halos, and keep reading copy crisp (see [the interface reasoning example](../examples/interface-reasoning.md)). Unless the user specifically asked for a narrow color tweak, redesign cramped panels, redundant chrome, and inherited control clutter freely to serve the user's real task.

## Inspect the populated runtime side by side

Before declaring an interface themed and complete:

1. **Populate a revealing state**: Render the live interface with realistic content that tests the layout—long titles, active selection, open detail drawers or modals, hover/focus rings, empty or warning banners, and both desktop and narrow/mobile viewports where applicable.
2. **Compare with your eyes**: View the rendered capture alongside the approved reference (or against the theme packet's organizing thesis when working straight from a brief). Check spatial composition, material feel, typographic hierarchy, foreground/background reading contrast, and secondary surfaces (dialogs, dropdowns, editors—an unthemed modal breaks the spell).
3. **Report state honestly**: Repair visual misses before handoff. Call the work **done and applied** only after observing the rendered target pass both functional sanity and visual comparison. If the current environment cannot render the live runtime, deliver the code/assets cleanly and note that live visual verification remains pending.
