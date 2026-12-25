# Worlds and content: author situations with consequences

Use this reference for levels, procedural spaces, enemies, bosses, puzzles, quests, characters, narrative, art direction, and sound. Create actual usable content at the fidelity requested. Give each element a role in play and an expressive purpose; either may be primary in a particular game.

## Build a vocabulary, then compose

Define the useful content axes before producing a large catalog. An encounter might combine threat role, spatial constraint, information, objective, and recovery. A puzzle might combine a transformation, ordering constraint, hidden relationship, and feedback. A narrative scene might combine desire, stakes, actionable information, and a consequential choice.

Vary a few axes deliberately. Distinguish a new decision from a tougher number and a visual variation from a behavioral one. Each can earn its place. Document enough of the vocabulary that later content remains coherent, while allowing surprises that teach a new consistent rule.

Make a representative unit immediately: a playable room, an enemy state machine, a quest with outcomes, a puzzle with solution and reset, or a scene in its actual interface. Use that unit to discover production cost and design weaknesses before promising hundreds of them.

## Teach, test, combine, then bend

Introduce a rule where its consequence can be perceived and retried. Test whether the player can use it without explanation, combine it with established rules, then introduce a meaningful variation. Let the genre set the pacing; this sequence can unfold across seconds, rooms, or chapters.

For an enemy, specify its pressure, recognition cues, targeting, windup, commitment, active threat, recovery, and counters. Explain how it affects other actors. A charger commits to a lane; a suppressor discourages waiting there; a fragile summoner competes for attention. Their combination can matter more than increased health.

For a boss, define what acquired understanding it tests and what new twist it offers. Give phases distinct decisions and readable transitions. Consider time spent learning after failure, restart friction, healing access, and whether attrition obscures the intended skill. A mandatory victory condition needs a finishable fight and an explicit defeat transition; an optional bounty supports a different session arc.

For puzzles, specify the state, available transformations, solution logic, allowed alternate solutions, irreversible actions, and recovery. Check whether a brute-force solution bypasses the intended discovery, whether that matters, and whether failure conveys useful information. Preserve player ingenuity when it satisfies the game's rules and promise.

## Shape space around player verbs

Design routes, sightlines, encounter boundaries, landmarks, safe observation points, and meaningful tradeoffs. Account for the actual camera, body sizes, movement speeds, attack ranges, interaction reach, and input precision. A layout that is navigable for the player may trap a companion or a large enemy.

Use multiple route qualities where the game benefits: short and exposed, long and sheltered, resource-rich and risky, or accessible only through mastery. Explain why the player would choose each. Include entry, escalation, climax or discovery, release, and exit where a level needs that arc.

For random obstacle sizes and locations, define ranges and constraints together. Preserve sufficient clearance, connected traversable regions, valid spawns, usable camera coverage, and exits. Reserve protected space around the initial player and portal arrivals. Consider which entity classes require their own navigation graph; permeability changes connectivity. See [mechanics-and-feel.md](mechanics-and-feel.md).

Generate, validate, and either repair or reject within a bounded attempt count. Keep a known-valid fallback. Record seeds when reproducibility matters. Judge variation by the decisions it creates and the spaces players can actually use, not by a screenshot's apparent randomness.

A fresh layout should change the player's problem under stable, readable rules. Preserve enough familiar grammar that discovering a changed route, combination, or threat is a decision rather than a decoding exercise.

## Make narrative, art, and sound carry meaning

Start from the intended world and experience. Develop a recognizable visual grammar for agents, hazards, affordances, rewards, and background. Match scale, silhouette, motion, lighting, typography, and material treatment to their job. A coherent identity can be central to why a game works; protect it during expansion.

Give narrative systems state and consequences. Track what characters know, what the player has done, what can change, and how the world expresses that change. Write dialogue, environmental details, quests, or outcomes in the appropriate voice. Integrate exposition with player attention and avoid placing essential combat information inside easily missed flavor text.

Use sound to establish place, timing, material, threat, and character. Define priorities when multiple events overlap, spatial and distance behavior where relevant, and alternate signals for essential audio information. Rhythm or sound may require early implementation to prove the concept.

For artwork creation, use the available image-generation or art-production capability when appropriate; deterministic geometry can serve diagrams, blockouts, interface elements, and procedural rendering. Keep the production method faithful to the user's request. Specify integration needs such as dimensions, animation states, transparency, readability, looping, and asset rights without claiming unavailable assets have been produced.

Establish enough fiction before fixing a world's property table. Decide what its materials, powers, beings, and transformations mean, then make their interactions consistent with that meaning. Let mechanics also suggest discoveries in the fiction. If an existing persona or character collection is available, treat it as an optional IP pool for fitting allies, adversaries, inhabitants, or resources. Its availability does not make a collectible deck or cast showcase the default game.

## Deliver content someone can use

Supply the actual room plan, rules data, encounter sequence, dialogue, quest logic, asset brief, or integrated implementation that the request needs. Include representative parameters and the important edge case. Keep content extensible through the project's existing authoring conventions.

Include a substantive how-to-play at the point of delivery: who the player controls, where they are, what important symbols and spaces mean, what a turn or round represents if applicable, available actions, how effects resolve, and how to win, fail, retry, or recover. Pair this with visible labels and timely feedback. Modest assets make clear explanation especially valuable.

Preserve authored discoveries and intentional constraints when reconciling changes. Explain a cut in terms of its cost and effect on the experience. Verify that a new combination remains readable and finishable; the number of possible combinations does not establish their quality. Use [playtest-and-iteration.md](playtest-and-iteration.md) to check the decisions players really make.