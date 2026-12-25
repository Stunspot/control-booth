# Sensory-to-Primitives Craft Card

Translate visceral director shorthand, rough analogies, and embodied demos into concrete engineering moves native to the active stack. Inspect the live build before mutating.

## Visual & Material Hyperbole

| Director cue | Underlying perceptual gap | Native technical primitives |
|---|---|---|
| *"8k hyper smell"*, *"feel the fiber"*, *"taste the carpet"* | Flat albedo, plastic specular, zero micro-scale grounding | Multi-frequency normal/roughness maps, subtle crevice AO, non-uniform gloss/clearcoat breakups, grounded contact shadows, scale-accurate texel density |
| *"Default engine slop"*, *"looks stupid/flat"* | Uniform ambient fill, washed contrast, dead skybox | Directional warm key + cool fill/rim contrast, ACES/AgX tonemapping, atmospheric depth haze (tuned to preserve sightlines), restrained bloom, silhouette contrast against background |
| *"Make it a crescendo"* | Flat tier progression, visually indistinguishable upgrades | Escalating silhouette mass, trim accents, emissive/trail signatures, and audio harmonics from scrappy Tier 1 up to spectacle Tier N—each tier readable at a glance |
| *"Cute compact cars"*, *"GTA airport loaders"* | Oversized generic boxes or sterile CAD meshes | Stubby wheelbase-to-height ratio, chunky wheel wells, slightly exaggerated cabin glass, clean readable trunk/crate cargo bed that never clips payloads |

## Movement, Combat & Game Feel

| Director cue | Underlying feel gap | Concrete rule & feedback levers |
|---|---|---|
| *"Feel like Tekken 8"*, *"heavy"*, *"snappy"* | Floaty linear motion, mushy impacts | Crisp startup / active / recovery frame budgets, **3–6 frame hitstop** on heavy contact, directional micro-screenshake with rapid decay, anticipation + overshoot poses, spark/dust bursts at impact point, layered sub-thud + transient crack SFX |
| *"Walking on wooden blocks"*, *"awful shoes"* | Harsh, repetitive, mismatched surface foley | Surface-keyed SFX pools (carpet damp low-pass vs. hard-floor crisp tap vs. gravel grit), 6–10 randomized pitch/velocity variations per surface, ducked mix headroom |
| Webcam roll / physical acting clip | Unverbalized timing curve & weight shift | Extract keyframe timing ratios (anticipation crouch → tucked rotational arc → grounded recovery beat), root-motion displacement curve, and camera follow lag; synthesize original rig animation |

## Eyes-Up UX & Sightlines

- ***"People don't want to read"*** → Replace floating text labels (*"Lifeguard Tower"*, *"Crate"*) with unmistakable silhouette, color-coding, and environmental storytelling. Reserve HUD text strictly for actionable live telemetry (speed, capacity, upgrade price, countdown).
- ***"Enabled by the UI, not harassed"*** → Keep screens clean during play; surface upgrade prompts contextually when capacity hits full or player enters a hub zone; keep sightlines open so distant standout biomes pull players forward visually.
- **Fun first, shine second:** Lock the core playable verb (drive, pick up, dodge, score, reset) before spending passes on shader polish—if the prototype isn't fun to push around in 15 seconds, fix the verb first.
