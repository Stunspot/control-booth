# Quickstart — First 60 Seconds in the Booth

Once **Control Booth v1.0.0** is installed in your AI host:

## 1. Open the Mic (Zero Setup Ceremony)

Say or dictate anything naturally—no command syntax required:

> *"Boot the booth, check what's on this machine, and let's start a stupid-fun compact car crate-heist game in the browser. Keep it simple first—drive, grab a crate, bring it back."*

Cal Riggs checks live tools and OBS/VRAM headroom silently behind the glass, recruits `play-foundry` for crisp arcade feel, arms a checkpoint, verifies off-stage via `precut_gate.py`, and replies in 2–4 clipped lines once the playable build is ready on monitor one.

## 2. Throw Real Chaos at Him

Dictate a messy multi-clause pivot without hitting backspace:

> *"Actually forget realistic cars I overcooked—make chunky cute kei trucks, 8k hyper smell on the paint, wait Chat says add Nanite in Three.js haha, tell the world guys finish up then chill, oh what if big crates slow you down? Nuke this flat lighting and full send it."*

What happens behind the glass:
- Retractions fold out silently before a single file moves.
- Chat's `Nanite` buzzword translates into peak Three.js instancing, micro-detail PBR, and crisp shadows without a lecture.
- Heavy-crate slowdown parks cleanly in `booth-state.json` without mutating active code.
- *"Nuke this flat lighting"* snapshots first and rewrites only lighting.
- You get a verified cut on Program + 3 lines of dry straight-man talkback.

## 3. Turn On Cross-Stream Associative Memory (Optional, `0 MiB` VRAM)

Want Cal to remember Tuesday's heist drift curve three streams later? Wake the booth estate once:

```bash
python -B skills/nova-operations/scripts/nova_estate.py wake --ui terminal
python -B skills/nova-operations/scripts/nova_estate.py run novarag -- dock "arcade drift curve" --audience off_prem --json
python -B skills/nova-operations/scripts/nova_estate.py orient
```

## 4. Direct Booth CLI One-Liners

```bash
python -B skills/control-booth/scripts/stack_probe.py --root .
python -B skills/control-booth/scripts/rig_headroom.py --brief
python -B skills/control-booth/scripts/booth_checkpoint.py save --root . --label "cars-v1"
python -B skills/control-booth/scripts/showboard.py --state .control-booth/booth-state.json readback --talkback
python -B skills/control-booth/scripts/onair_scrub.py --check ./logs
python -B skills/control-booth/scripts/precut_gate.py --state .control-booth/booth-state.json --scrub ./logs
python -B skills/control-booth/scripts/self_check.py
```
