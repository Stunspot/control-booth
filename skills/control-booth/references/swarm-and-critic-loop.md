# Swarm Seams & Bounded Critic Loop

Parallelism on a live stream buys speed only when workers stay inside host headroom and never trample each other's files.

## 1. Headroom-Bounded Parallelism (Never Starve OBS)

Always check `python scripts/rig_headroom.py` before fanning out multiple agents:
- **`GREEN`** → up to `recommended_worker_cap` parallel lanes (typically 3–6 when idle, capped conservatively to 2–4 when OBS/encoders are active).
- **`YELLOW`** → cap at 2 lightweight lanes; defer heavy local asset bakes/compiles.
- **`REDLINE`** → single-lane Direct execution only (`worker_cap: 1`); pause non-essential lanes until RAM/VRAM recovers.

When the director yells *"swarm 128 agents / zerg it"*, preserve the **throughput intent** by splitting work across the cleanest orthogonal seams within the live headroom cap—never spawn colliding workers onto the same scene file.

## 2. Single-Writer Ownership Seams

Every active department lane registered in `showboard.py` owns a **disjoint** write surface and a thin interface contract:
- **Vehicles lane:** `src/vehicles/**` — physics, drift feel, PBR paint, cargo mount points.
- **World / Biomes lane:** `src/world/**` — terrain, props, sightlines, lighting/atmosphere.
- **Gameplay / UI lane:** `src/gameplay/**`, `src/ui/**` — core loop, economy numbers, minimal-chrome HUD.
- **Audio / FX lane:** `src/audio/**`, `src/fx/**` — foley pools, hitstop, particle bursts.

Shared integration points (main scene wiring, root config, showcase pad) stay **root-owned** by Cal Riggs—departments drop finished modules into their lane, root integrates and checkpoints onto one unified showcase build.

## 3. Graceful Drain-and-Pause

When the director says *"tell the biome guys finish up then chill"* (distinct from an emergency stop):
1. Mark the lane `DRAINING_TO_PAUSE` via `python scripts/showboard.py --state <path> lane --proto <id> --name biomes --status DRAINING_TO_PAUSE` (or run the combined atomic helper `python scripts/booth_checkpoint.py drain --root <dir> --state <path> --proto <id> --lane biomes`).
2. Allow the active file/unit to finish cleanly—no torn half-written scene files.
3. Checkpoint via `booth_checkpoint.py save`, then flip the lane to `PAUSED`. Unrelated lanes keep rolling.

## 4. Bounded Polish & Fresh-Critic Loop (Anti-Burn Brake)

Builders rationalize their own floating tires and flat lighting. When the director invokes relentless polish (*"gauntlet loop"*, *"hill climb until real"*):
1. **Build** the targeted subsystem behind a checkpoint.
2. **Capture off-stage** (headless screenshot, render PNG, or smoke log—never hijacking OBS foreground).
3. **Fresh-critic inspect** against the concrete reference or feel bar: check silhouette readability, ground contact (no floating/clipping), lighting contrast, absence of missing textures, and live core-loop responsiveness.
4. **Targeted repair** ONLY on concrete observed defects.
5. **Hard Convergence Brake:** Cap at **2–3 passes** (or stop immediately when a pass fails to improve over the prior checkpoint). Always keep and surface the **highest-verified checkpoint**—never trap the live broadcast in an infinite polish loop or regress below the last good cut.
