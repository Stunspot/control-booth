# Worked design: keep the recoil, break the corner monopoly

This is a hypothetical expansion proposal for an arcade prototype, informed by inspection of a supplied recoil-shooter implementation. It is not a shipped change or a playtest result. Its numerical choices are starting hypotheses. Use the causal method, not the values, in another game.

## Find the pleasure and the incentive

The signature is coupled action: casting attacks in one direction and kicks the player in the other. A light rapid spell, a spread shot, and a heavy explosive spell give different offensive shapes and escape impulses. Comic occult-carnival presentation makes self-endangerment part of the joke. Preserve that coupling and readable spell identity.

Suppose the player wins by surviving a timer. A corner reduces enemy approach angles while absorbing outward recoil. The player can fire inward from a stable defensive position, retaining damage while avoiding movement cost. That is a rule-and-geometry incentive, not a player behaving incorrectly. Higher enemy health merely makes camping last longer.

Compare three remedies. Harmful bouncing rails restore the motion cost but can punish accidental novice contact. A clearly telegraphed perimeter crawler periodically pressures edges while allowing temporary tactical use. Rewards or objectives away from the border pull players toward circulation but may turn collection into chores. Combine only the interventions that the observed problem warrants.

Provisional choice: predictable inward bounce at solid border contact; a visible perimeter pursuer for extended occupation; clearly safe warp openings. Start with bounce without contact damage, then test whether the crawler sufficiently breaks prolonged camping. If damage is needed, test a short warning/heat policy instead of randomly lethal walls. Random timing can be a designed uncertainty; it must still give the player a usable warning and escape option.

## Specify the intersection, not just the feature

Boundary rule: resolve an eligible warp crossing before solid-wall response. On a solid rail, project the body into the legal arena and apply an inward normal impulse. Tangential momentum survives within the speed cap. Holding movement into the rail must not pin the player there. Count a collision once, with a short contact cooldown that does not disable collision resolution. If later tuning adds damage, specify separately whether guard applies and never grant close-call points for self-created repeated rail contact.

Why the last detail matters: a prototype may already use one damage function for enemy contact and projectiles, suppress damage during recoil guard, and award a close-call bonus. Calling it for walls without examining those semantics can produce a new invulnerability or score-farming strategy. A function name is not the design contract.

Illustrative obstacle material matrix:

| Material | Player | Ground enemy | Flying enemy | Friendly shot | Hostile shot | Blast influence |
|---|---|---|---|---|---|---|
| Stone plinth | Blocks | Blocks | Passes above | Stops | Stops | Occludes behind |
| Rune curtain | Passes | Passes | Passes | Passes | Stops | Passes |
| Iron lattice | Blocks | Blocks | Blocks | Passes | Passes | Passes |

These are deliberately different tactical tools. Give each a distinct shape/pattern and inspectable legend as well as color. Never let a visual disguise silently change its material behavior. Choose sizes from bounded ranges. Reject overlap with the start, enemy spawns, warp exits and required route corridors. Check navigable connectivity with clearance for the actual player body, not just zero-width points. Keep a known valid fallback layout when generation exhausts a bounded retry budget.

Portal rule: crossing the gap's outward plane with the player's center triggers travel when the whole body fits its opening. Transform position and momentum into the paired exit's local frame, place the body fully inside valid free space, and preserve useful momentum within the cap. Pair lifetime, eligible entity classes, cooldown/re-entry latch, occupied exit fallback and camera/audio cues are explicit. A latch clears after leaving the exit zone; a timer alone must not permit repeated in-place teleporting. Show the pairing before it matters. Do not assume shots or enemies teleport because the player can.

## Give expansion an arc

A possible first session teaches attack/movement coupling in a safe opening, introduces one terrain property, combines it with a readable enemy role, then offers a choice that changes the next encounter. A projectile-bending upgrade and an explosive escape upgrade support different spatial decisions. Avoid selecting two differently named damage multipliers and calling that build variety.

A complete run escalates from learning to combination to a culminating test, with breathing space and an intelligible end. A reward should create the next question: “I got a ricochet—what route can I now exploit?” A replay can change the spatial problem, combinations and pressure without hiding the fundamental rules. Keep a satisfying stopping point. The number of acts, run length and permanence of upgrades are design choices to test against the requested experience, not requirements of this example.

## The discriminating playtest

Use one fixed seed and one fresh seed. Compare active circulation, deliberate corner camping, and occasional tactical edge use. Observe survival, damage, score, route choices, understandability and whether recoil still feels useful. Ask players what they believed the rails, curtain and portals would do. A rough percentage of edge time can locate a behavior; it cannot tell you whether the player enjoyed it.

Probe rail contact during guard, diagonal corner hits, portals under strong recoil, blocked exits, pause/resume while firing, overlapping explosions, and generated narrow gaps. A numeric or script test can verify collision invariants; human play is needed to assess the intended pleasure. Keep the previous working build. Select the revision only if it improves the experience without destroying expressive movement. No result is recorded here because this example was not played.
