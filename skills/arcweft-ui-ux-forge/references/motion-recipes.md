# Give motion a coherent character

Use these starting recipes after deciding that movement serves the user. The existing product, platform, task frequency and access needs decide the final treatment. Motion can feel deliberate through a small duration palette, a consistent settling curve and a recognizable entrance relation; personality does not require extra animation.

## Choose a starting time, then watch it

| Operation | Initial range | Judgment that changes it |
| --- | --- | --- |
| Hover or tiny acknowledgment | 80–120 ms | Repeated expert operations may need an immediate static response |
| Press or toggle feedback | 120–180 ms | Reflect input immediately; keep completion independent of decorative settling |
| Icon/state transformation | 150–250 ms | Preserve the same object's identity and make the final state clear |
| Card/panel arrival | 200–350 ms | Use distance and spatial continuity; ready controls stay usable during travel |
| Modal focus transition | 300–400 ms | Move focus and expose semantics at the correct state, independent of animation end |
| Change of workspace or page | 400–600 ms | Large travel can help orientation, but repeated navigation must remain efficient |
| Rare narrative reveal | 600–1200 ms | Earn the hold with comprehension or story; routine UI needs a smaller budget |

These ranges are craft starting points adapted from LottieFiles, not platform standards, performance findings or accessibility requirements. Shorten or omit them when frequency, input, urgency or reduced motion makes that better. Confirm any platform-specific curve against its current owning guidance before claiming compliance.

An arrival often benefits from rapid initial travel and a soft deceleration; a dismissal often benefits from acceleration out. An on-screen relocation needs continuity at both ends. A physical object may justify a spring with recognizable weight and damping. Watch overshoot and settling, not just the nominal duration. Keep springs interruptible and retarget from the current state so a quick reversal stays continuous.

## Compose attention

Give the main action a clear lead. Supporting movement earns a place by making the relationship easier to read; a static background is often the best support. Use a stagger only when order itself teaches something. Start from short gaps, calculate `(item_count - 1) × gap + item_duration`, and judge the total wait for the actual list length. A pretty four-item cascade can become an unusable forty-item queue. Allow the user to act before ornament finishes and remove unnecessary delay from repeated paths.

Keep travel related to the source and destination. Match shared objects through a transition; distinguish an entering new object from an existing object relocating. A nearby transform or opacity change often conveys continuity with less sensory cost than sweeping a whole surface. Palette, material, weight and voice inform movement without imposing a fixed archetype or three mandatory motion layers.

## Tune beside the user

When the task warrants iteration, expose a few controls that describe the visible decision: travel, settle time, stagger, damping or emphasis. Provide replay and pause, preserve a useful current preset in the project, and keep reduced motion available. A small native control surface or an existing parameter library can do this; a new dependency is earned only by the real task. Translate feedback such as “less boing” into damping and overshoot, then inspect the result together.

## Exercise the continuation

Try fast repeated activation, reversal halfway through, cancellation, keyboard input, off-screen/background behavior and the target's reduced-motion setting. Meaning and operation must survive when spatial motion is removed. Use the existing motion-and-microinteraction and accessibility references for the full task boundary. When the request points to another animation, continue with [reference matching](reference-motion.md).

Source and permissions: [third-party notices](../THIRD-PARTY-NOTICES.md). The recipes are a contextual derivative of LottieFiles' motion-design skill; their mandatory layers, universal ratio rules and vendor setup suggestions are not adopted.
