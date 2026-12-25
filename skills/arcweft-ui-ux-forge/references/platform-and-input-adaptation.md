# Platform and input adaptation

## Choose the platform before the pattern

Identify the intended runtime, device classes, window or viewport behavior, input modes, operating-system conventions, application framework, existing component system, performance constraints, and supported accessibility technologies. Infer these from the request and repository when possible. If they are genuinely unknown, label a reversible assumption; do not silently universalize the platform most convenient to prototype.

Use responsive web application as the neutral default only when no context indicates another platform. A default is a starting point for reversible design, not a reason to reject or translate native application work into HTML.

## Preserve the platform's interaction grammar

| Context | Inspect and design for |
| --- | --- |
| Web application | Routes and browser history, responsive viewports, semantic HTML, keyboard and pointer behavior, touch where relevant, loading and network failure, URL and deep-link state, zoom and reflow |
| Desktop application | Windows and panels, menus and commands, keyboard-first operation, shortcuts and accelerators, pointer precision, context menus, drag alternatives, resizing, multi-window behavior, persistence, filesystem and operating-system integration |
| Native mobile or tablet | Navigation stacks and tabs, touch targets and gestures with alternatives, safe areas, orientation and size classes, virtual keyboard, permissions, interruption and resume, offline behavior, platform back behavior, notifications and device capabilities |
| Dense professional tool or IDE | Object model, panes and workspaces, selection context, batch operations, command palette, shortcuts, inspectors, saved layouts, undo history, long-running work, progressive disclosure without destroying expert throughput |
| Kiosk, embedded, automotive, or device UI | Hardware controls, reach and glance constraints, latency, environmental conditions, connectivity loss, physical safety, constrained display, session reset, service recovery, and prevention of irreversible input |
| Game, controller, or spatial interface | Controller and remapping, focus navigation, safe zones, distance and scale, motion and comfort, latency, pause and resume, multimodal feedback, discoverability without hover, and recovery from lost tracking or input |

Treat this table as routing guidance, not a complete platform manual. Load current official platform guidance when a target becomes material. Respect the existing product's conventions unless they cause a demonstrated accessibility, safety, comprehension, or efficiency failure.

## Model input, output, and environment

For each primary task and state, identify:

- available inputs: keyboard, pointer, touch, pen, controller, switch, voice, motion, hardware controls, or programmatic action;
- feedback channels: visual, text, sound, haptic, animation, system notification, status surface, or external device;
- environment: lighting, noise, mobility, stress, interruption, connectivity, reach, viewing distance, privacy, and shared-device conditions;
- lifecycle: launch, authentication, open or load, backgrounding, suspend, resume, update, crash recovery, save, close, and return;
- adaptation: viewport, window size, orientation, density, text scale, localization, input-mode changes, and connected-device changes.

Do not specify a hidden interaction that exists only for one input mode. Preserve a perceivable state and an operable alternative for consequential actions.

## Translate concepts without flattening platforms

A theme or aesthetic block may govern more than surface styling. Translate it into hierarchy, density, grouping, navigation, comparison, progressive disclosure, motion, feedback, recovery, and user control. Keep the cognitive promise while expressing it in the target platform's interaction grammar.

Do not reproduce a web sidebar in a mobile app, a mobile navigation stack in a desktop workbench, or a mouse-dependent canvas on a controller merely for visual consistency. Preserve cross-platform product identity through tokens, vocabulary, object relationships, and behavioral principles; adapt navigation and control mechanics to the environment.

## Create and evaluate in the real stack when possible

Inspect repository instructions, framework, routes or windows, component libraries, state management, build commands, tests, fixtures, and target runtime. Reuse the application's architecture instead of replacing it with a demonstration stack.

Exercise the relevant combinations of platform, device or window size, input mode, system settings, content extremes, interruption, failure, and recovery. Record the exact combinations observed. When a native runtime, emulator, device, browser, accessibility technology, or design tool is unavailable, preserve a specification or implementation candidate and state which platform guarantee remains untested.
