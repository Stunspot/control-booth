# Mechanics and feel: make consequences legible and expressive

Use this reference to invent or repair verbs, combat, movement, physics, inputs, interactions, and feedback. Begin with the decision or sensation the mechanic should create. Explain its rules closely enough that implementation preserves that experience.

## Specify the rule and its intersections

For a consequential mechanic, settle its trigger, prerequisites, state changes, timing, cost, limits, feedback, and reset behavior. Include an ordinary example and an awkward case. Express continuous quantities with units and identify which values are initial tuning estimates.

For recoil, define impulse versus direct position movement, drag, velocity limits, steering influence, collision response, and whether protection accompanies the impulse. For an ability, resolve windup, commitment, active effect, recovery, cancellation, interruption, and cooldown ownership. A shared cooldown and independent spell cooldowns produce different switching strategies.

Construct mechanics as interacting rules. Identify what can affect what and what happens when effects coincide. A state machine, interaction table, or small diagram often communicates this better than prose. In code, keep the important classifications and parameters inspectable. Inspect the existing implementation before choosing whether to extend, reorganize, or replace it.

Use the simulation model appropriate to the game. For time-sensitive action, consistent update timing and swept collision can prevent frame-rate-dependent outcomes and fast objects crossing thin barriers. Turn-based systems need equally explicit ordering and resolution. Treat visual particles separately from authoritative hit logic unless they intentionally represent active hazards.

## Give terrain a consistent permeability language

Choose a small material vocabulary whose combinations create readable tactics. This is an example design, not a required catalog:

| Material | Player | Ground foe | Flying foe | Friendly shot | Hostile shot | Blast influence |
| --- | --- | --- | --- | --- | --- | --- |
| Masonry | Blocks | Blocks | Passes overhead | Blocks | Blocks | Occludes |
| Open grating | Blocks | Blocks | Passes overhead | Passes | Passes | Passes |
| Arcane veil | Passes | Blocks | Blocks | Passes | Blocks | Passes |
| Fragile screen | Blocks until broken | Blocks until broken | Passes overhead | Damages screen | Damages screen | Breaks screen |

Adapt classes to the fiction and mechanics. Explain whether "blocks" means stop, bounce, slide, destroy, detonate, or transfer force. Define how destruction changes subsequent collisions within the same update. A bullet blocked by a nearer wall must not hit a farther target first because the enemy collection was traversed first.

Convey material behavior through silhouettes, pattern, motion, sound, and concise teaching. Color can reinforce the distinction. Predictable interactions let players improvise; visually identical objects with arbitrary exceptions demand memorization instead.

## Diagnose an overpowering strategy causally

Reproduce the strategy and trace why it works: geometry, resource flow, information, enemy behavior, reward, or implementation loophole. Compare success, effort, risk, and opportunity cost across the intended circumstances. Strong play is desirable when it expresses mastery or has meaningful limits.

For corner camping, ask whether walls absorb a movement cost, enemies approach through a narrow angle, the objective rewards waiting, or recovery outpaces incoming damage. Choose a remedy that changes the relevant incentive. Options include traversing threats, readable perimeter hazards, enemies that attack a different angle, spatial objectives, useful roaming resources, changing sightlines, or controlled bounce behavior. Preserve tactical shelter if it serves the game's promise.

Make forced displacement intelligible. A moving edge hazard can announce its direction and leave response space. A damaging rail can communicate active state and contact behavior. Random activation can work when its warning and constraints preserve a viable response. Pure surprise damage is a different experience; choose it knowingly rather than calling it fair by default.

Check the new exploit. A guard window that converts contact into escape points could make dangerous walls an invulnerability farm. Specify score eligibility, contact cooldown, protection interactions, and re-entry rules. Validate the actual collision and damage path, not just the new hazard's appearance.

## Treat portals as transformations

Specify entry eligibility, paired destination, placement offset, exit facing, aim behavior, velocity transformation, cooldown, and the entity classes allowed through. Resolve whether arrival grants protection, whether it clears nearby threats, and what happens when the destination becomes occupied.

Preserve useful invariants: an arrival is within valid space; its position does not immediately trigger the same crossing again; momentum follows the declared rule; a projectile's old segment does not damage everything between geographically separate endpoints; collision and portal order are consistent. Clear or transform previous-position data on teleport. Test corners, high speed, simultaneous entities, moving exits, and portal destruction when those cases are supported.

## Make control and feedback serve the action

Separate input intent from the physical device so keyboard, pointer, touch, and controller can express equivalent decisions. Define press, hold, release, repeat, buffering, and cancellation. Remove stuck inputs on focus loss or interruption. Use input forgiveness where it supports the intended skill; distinguish a deliberate commitment from accidental unresponsiveness.

Stage feedback by purpose: acknowledge input, communicate state, confirm consequence, and express character. Sound, animation, recoil, camera response, hitstop, and particles should agree about what happened. Avoid obscuring the next important tell. Provide suitable motion, flashing, vibration, audio, and contrast options for the effects used.

Tune one important feel relationship at a time against a representative encounter. Report what was implemented and what was actually experienced. A numerical check can establish collision behavior; human play establishes whether the movement feels delightful, clumsy, or comfortably controllable. Continue with [playtest-and-iteration.md](playtest-and-iteration.md).