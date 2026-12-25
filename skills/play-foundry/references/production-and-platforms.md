# Production and platforms: carry design into playable work

Use this reference for prototype construction, implementation, scope, technical choices, ports, optimization, packaging, and release handoff. Own the requested playable outcome while respecting the existing repository, product contracts, and tool boundaries. Scale the process to the creator and project.

## Resolve the actual production problem

Inspect the existing game and workflow before introducing a new engine or architecture. Identify what can be extended, what is obstructing the requested behavior, and which changes would reduce future authoring friction. Preserve working assets, feel, and source custody. A small game may remain a compact project; file count is not a maturity metric.

When selecting technology, start from the target experience, platforms, controls, visual and audio demands, creator familiarity, deployment, and maintenance. Check current official documentation for consequential engine, runtime, store, or platform claims. Use actual version and feature constraints rather than a remembered promise of compatibility.

Distinguish an experiment, a representative vertical slice, a complete small release, and a larger production. Give each a finishable scope. Identify the expensive unknown, build through it, and carry the result forward. A complete small game includes an intelligible start, coherent play, endings or sustainable sessions, recovery, and the practical means to run it.

## Implement design as working behavior

Translate rules into suitable state, update, rendering, input, persistence, and content systems. Keep tunable values and content definitions accessible. Use existing project conventions where they are sound. Isolate a module when it clarifies responsibility or prevents real interaction defects, not to decorate the architecture.

Implement complete transitions: title to play, learning to challenge, encounter completion, reward selection, pause, loss, win, restart, and quit where relevant. Clear transient inputs and old objects at the right boundaries. Decide which settings and progress persist and how malformed or unavailable storage is handled.

For action games, distinguish simulation time from presentation time. Handle interruption without a giant catch-up update or stuck firing. For turn-based and asynchronous games, define command validation, order, cancellation, and reconnect behavior as needed. For multiplayer, address authoritative state, latency, prediction, reconciliation, disconnects, and abuse surfaces according to the actual game; a local prototype does not establish network readiness.

Integrate representative assets early enough to test their design role. Resolve loading, fallback, attribution, animation states, audio activation, mixing, and readability. Use the relevant art, audio, UI, coding, and deployment capabilities while retaining the intended player experience as the integration criterion.

## Make platform targets concrete

"Windows 10 compatible" is a minimum target to qualify, not a synonym for "runs on my computer." Define distribution format, required runtime or browser, CPU architecture, graphics needs, input assumptions, storage location, and offline behavior. Prefer a credible uncomplicated path for the existing game. Verify on an actual matching environment when available; otherwise state which parts are designed, inspected, or tested elsewhere.

A browser build may reduce installation work but still depends on browser features, file-origin behavior, audio activation, persistence, and supported runtime versions. A packaged build introduces its own dependencies, signing and distribution choices. Make these decisions from the customer's launch experience and the project's needs.

Mobile changes the control problem. Determine orientation, grip, reach, occlusion, target sizes, simultaneous touches, safe areas, resizing, and interruptions. Map intent so touch aiming and movement preserve the important choices. A twin-stick layout, drag-to-aim system, gesture, or assisted aim each changes execution demands; choose and evaluate deliberately.

Controller and keyboard support similarly require navigation, prompts, remapping, focus, and simultaneous input rules. Accessibility includes readable information and viable execution, not just a settings menu. Check essential signals under the alternate presentations the game offers.

## Budget performance from the experience

Choose a frame or update target for representative hardware and state the assumption. A 60-frame-per-second presentation has approximately 16.7 milliseconds per frame; 30 frames per second has approximately 33.3. These are budgets to allocate and measure, not evidence of achieved performance.

Profile a demanding representative scene with the effects and content enabled. Examine update and render cost, allocations, spikes, loading, memory, resolution scaling, and input response. For mobile, sustained performance, heat, power, and background/resume behavior can matter beyond a short benchmark.

Bound unbounded populations where they threaten stability, using behavior consistent with the design. Preserve collision and timing correctness when reducing effects or resolution. Optimize the measured bottleneck, then recheck the affected experience. A fast empty arena is not a useful stress result for a crowded action game.

## Keep the playable iteration coherent

Carry the cycle through create, play, revise, choose a working version, and reopen it. For a revision, identify the exact selected parent build and the feedback being addressed. Preserve the accepted working version while producing a candidate. After comparison, record which version is selected and why; a generated candidate, an accepted working version, and a release are distinct states. Use the project's existing versioning rather than importing a studio workflow.

Reopen the chosen artifact through its normal launch path. Confirm that the first playable starts, reaches its intended completion or stopping point, and can recover from supported failure or interruption. Judge a vertical slice's quality together with whether that quality is feasible, affordable, and repeatable across the planned content. One lavish room is weak production evidence if every additional room needs a miracle.

## Scope through a complete playable arc

Estimate features through their full cost: code, content, art, audio, UI, access, tuning, testing, and support. Prefer a coherent set of levels, enemies, and progression that delivers the promise. Show discretionary expansions separately when they are useful; avoid arbitrary crippling that removes the advertised experience.

For authorized construction, build and integrate the chosen design rather than stopping at a proposal. Coordinate specialists around concrete outputs and interfaces. Let [playtest-and-iteration.md](playtest-and-iteration.md) determine the smallest checks that could change handoff.

Deliver the runnable artifact or maintained project, launch instructions, controls, and the material limitations that affect use. Distinguish a built package, a local launch, a matching-platform test, and publication. Finish release surfaces required by the governing product contract; treat a materially new public channel, payment, or destructive action according to its authorization. Keep implementation bookkeeping behind a clear user-visible result.