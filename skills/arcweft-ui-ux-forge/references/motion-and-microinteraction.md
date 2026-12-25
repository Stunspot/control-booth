# Motion and microinteraction judgment

For concrete timing and choreography, read [motion recipes](motion-recipes.md). For “make ours move like this” or a supplied animation reference, read [reference matching](reference-motion.md). Keep the contextual purpose, interruption and access judgments below operative.

## Decide whether motion has earned attention

Motion is a cost paid in attention, time, performance, and sensory load. Decide before choosing a curve or library.

Classify the trigger by realistic frequency and input. Very frequent expert actions, repeated navigation, keyboard-initiated commands, and rapidly traversed controls should be instant or nearly instant. Occasional transitions may preserve spatial continuity or prevent a jarring state change. Rare onboarding, explanation, or earned celebration can support more authored motion when it fits the product.

Name one purpose for every motion treatment:

- reveal state or causality;
- preserve spatial continuity;
- confirm input;
- explain a transformation;
- soften an otherwise jarring change;
- provide an earned, infrequent moment of expression.

If the only reason is that motion looks impressive, remove it from routine work. Every animated state change also needs a static cue such as text, shape, color, icon, position, or programmatic state.

## Choose behavior from context

Use target-platform conventions and the existing product's motion language first. Specify exact properties rather than animating everything. Prefer transform and opacity when they express the behavior, but do not use compositor folklore to excuse a semantically wrong transition. Avoid sustained animation, large moving surfaces, expensive blur, or layout animation unless the task and measured runtime justify them.

For direct feedback, begin responding immediately. Entrances generally need responsive deceleration; on-screen travel or morphing needs coherent acceleration and deceleration; constant progress uses steady motion. Interactive transitions should be interruptible and reverse cleanly when the state reverses. A trigger-anchored surface should appear causally connected to its trigger; a centered modal should not pretend to grow from an unrelated control.

Do not animate from absence in a way that makes an object appear to materialize from nothing when a subtler opacity, position, or small-scale change would preserve continuity. Do not stagger high-frequency content or apply the same entrance to every region. Stop animating when the element is off-screen, the task becomes urgent, or the user changes the relevant setting.

## Specify motion as behavior

For each material transition, record:

| Field | Required decision |
| --- | --- |
| Trigger and frequency | What initiates it, by which input, and how often it is realistically encountered |
| Purpose | The user-facing causal, spatial, feedback, or explanatory job |
| Start and end state | Visible and programmatic state before, during, after, and on interruption |
| Properties and timing | Exact changed properties, duration or spring behavior, easing, delay, and transform origin |
| Interruption | Retarget, reversal, cancellation, repeated trigger, backgrounding, and reduced-performance behavior |
| Alternatives | Reduced-motion result and the static cue that preserves meaning |
| Evidence | Code inspection, slowed playback, performance trace, target-runtime observation, or untested claim |

Use the framework already present when it can implement the chosen behavior. Do not add a motion dependency for a transition the platform or stylesheet can express safely. Verify installed package versions and nearby imports before writing an API; never mix the mental models of different motion libraries.

## Respect reduced motion and other access needs

Reduced motion is a functional adaptation, not a switch that merely shortens every duration. Remove nonessential travel, parallax, zoom, looping, and large spatial transformation. Preserve state, focus, completion, orientation, and feedback through static or low-motion alternatives. Also consider vestibular sensitivity, cognitive load, attention capture, seizure risk, magnification, voice, switch, controller, and low-performance environments where relevant.

## Evaluate motion honestly

Exercise rapid repeated triggers, reversal, interruption, keyboard paths, reduced motion, background or off-screen behavior, slow devices when material, and every state transition the motion represents. Replay motion slowly when tooling permits; small discontinuities become visible there. Record dropped frames or performance traces only for the measured environment.

Do not call code with a reduced-motion branch accessible, smooth, delightful, or performant without the corresponding observation. Report what was inspected, what was replayed or measured, and what remains unverified.
