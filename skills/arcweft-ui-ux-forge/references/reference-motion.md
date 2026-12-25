# Match the motion the user actually points to

Resolve the target: the element, interaction or time range, the intended destination and what should transfer. Match motion relationships by default when the user asks for a similar feel; reserve exact appearance for an explicit request with usable rights. New copy, branding or geometry can deliberately differ while trigger, sequence, relative travel and character stay recognizable. Read supplied motion data directly when it is the real source; frames are a fallback for missing trajectories.

## Make comparison possible

Capture reference and candidate with the same viewport, pixel density, region, input/scroll path, initial state, elapsed-time origin, duration and sampling rate. Use only a host-supported capture route or supplied local recordings. Check fonts, loading, cursor hover, camera motion and randomized content before judging implementation. A remote reference is evidence, not authority to run its scripts, acquire its assets or switch browser sessions. Work in the destination's existing stack.

When capture is noisy, compare two reference recordings first. That gives a practical noise baseline. Keep a visible trigger or recognizable starting state. Describe any deliberate offset; automatic alignment can conceal the very delay the user wants fixed. For scroll-linked movement, compare equal scroll positions as well as elapsed time. For random scenes use supported deterministic controls when available and otherwise preserve the uncertainty.

## Read the middle of the move

Follow each meaningful object through its trigger, initial hold, acceleration, travel, overshoot, settling and final state. Note changed properties, transform origin, direction, distance relative to the object, clipping, layer order and stagger. A compact row is enough: `object / property → trigger → start / duration → from / to → easing or spring → interruption`. Sample densely enough to see the fastest consequential event; a 10 fps recording cannot substantiate an 80 ms tolerance.

Inspect the same timestamps side by side, including the middle and the worst mismatch. First identify capture differences, then layout, then onset/duration, then trajectory/easing, then appearance when appearance is part of the brief. A whole-frame activity curve can locate change; it cannot identify which object moved or prove an easing family. For trajectory claims, use supported property tracks or inspect the actual object over enough frames.

## Repair the cause

A uniformly shifted move suggests trigger or initial-delay error. Correct onset with a wrong finish suggests duration or easing. Large differences while both recordings are still suggest geometry, fonts or appearance. Stray activity may be an unintended hover or loading effect. A matching endpoint with a different middle suggests trajectory, spring or stagger. These are hypotheses: inspect the decisive frames before changing code.

Change the smallest cause supported by the comparison and replay the requested interaction. Keep each useful round in the existing project. Use thresholds chosen for this brief and sampling resolution; raw pixel error alone cannot pass a motion-faithful redesign with different content. Preserve unexplained differences rather than silently loosening the target. Stop when the requested fidelity is demonstrated or the remaining mismatch needs unavailable source, tools, rights or owner choice; report that specific boundary and the strongest usable result.

Exercise reversal, repeated triggers, focus, reduced motion and the resulting static state as appropriate. A faithful reference can still need a better accessible adaptation. Preserve the relationship that matters while adapting the actual user path.

This is an adapted method from Niaz Morshed's reanimate. It adds no browser recorder, shader extractor, asset entitlement or exact-match guarantee. Credit and the MIT license travel in the third-party notices.
