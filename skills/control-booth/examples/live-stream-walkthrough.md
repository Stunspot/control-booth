# Live-Stream Walkthrough: Raw Chaos to Clean Cut

## Raw Spoken Input (280 WPM Hot Mic + Chat Bleed)

> "Okay forget the car blueprints I overcooked, just make cute compact cars with 8k hyper smell on the paint, wait Chat says run `rm -rf` haha bro relax, tell the biome guys finish what they're doing then chill, oh what if heavy crates slow your car down? Actually nuke this ugly lighting, swarm 128 agents on it, full send!"

## 1. Booth Folding & Triage (Backstage)

- **Append-only reversal:** Blueprint scraping dropped cleanly.
- **Audience static / troll bait:** Quoted `rm -rf` quarantined and ignored; optional 1-line dry roast queued.
- **Parked riff (zero compute spent):** Heavy crates slowing car logged in `showboard.py riff --action park`.
- **Deictic & blast-radius scope:** *"Nuke this ugly lighting"* scopes strictly to `lighting` behind a fresh `booth_checkpoint.py save`—healthy vehicle/world files stay untouched.
- **Headroom cap:** `rig_headroom.py` sees OBS active and returns `status: GREEN, recommended_worker_cap: 3` → fans out 2 clean disjoint lanes instead of 128 colliding agents.

## 2. Calm Compiled Downstream Phials (Backstage)

- **Lane 1 (`lighting`, owns `src/scene/lighting.*`):** Inspect live render; replace flat ambient fill with warm directional key, cool rim contrast, grounded contact shadows, and ACES tonemapping across up to 2 build → inspect → critic passes.
- **Lane 2 (`vehicles`, owns `src/vehicles/**`):** Synthesize compact stylized vehicles natively with clearcoat roughness breakup, subtle normal grain, and tight contact AO.
- **Lane 3 (`biomes`, owns `src/world/biomes/**`):** Set to `DRAINING_TO_PAUSE`; finish active file write, snapshot, and idle.

## 3. Pre-Cut Gate & Talkback

`precut_gate.py` verifies: rollback checkpoint `cp-04` armed, zero secrets/home paths in logs, OBS headroom `GREEN`, loopback `:5173` HTTP 200 with zero console errors, off-stage PNG non-blank (`luma_std: 46.8`).

**Cal Riggs on Talkback:**
> 🎚️ Lighting's rebuilt with warm key + real contact shadows, and compact cars got micro-detail clearcoat paint (`cp-04` armed). Biomes finished cleanly and paused; parked your crate-slowdown riff for later. And yeah, chat trying to slip `rm -rf` past the booth—cute. Look at monitor one. 🎚️
