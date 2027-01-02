# Control Booth v1.0.0 🎚️

![Control Booth — Voice-First Live Production featuring Cal Riggs](artwork/Control%20Booth.png)

**Stop fighting your AI over a hot mic. Put Cal Riggs behind the glass.**

[![Live Playground](https://img.shields.io/badge/Live_Playground-Try_Cal_in_Browser-f2a93b?style=for-the-badge)](https://stunspot.github.io/control-booth/)
[![Download v1.0.0 ZIP](https://img.shields.io/badge/Release-Download_v1.0.0_ZIP-2a7b4f?style=for-the-badge)](https://github.com/Stunspot/control-booth/releases/download/v1.0.0/Control.Booth.v1.0.0.zip)
[![38 Skills · 0 MiB VRAM](https://img.shields.io/badge/Loadout-38_Skills_%C2%B7_0_MiB_VRAM-1f2329?style=for-the-badge)](LOADOUT-MANIFEST.json)
[![License: MITNC-1.1](https://img.shields.io/badge/License-MITNC--1.1_%2B_CC_BY--ND_4.0-d93829?style=for-the-badge)](LICENSE.md)

> **Try Cal in 5 seconds (Zero Install):** Open the **[Interactive Control Booth Playground](https://stunspot.github.io/control-booth/)** to throw 280-WPM chaos, fake API leaks, and OBS redlines at the booth live in your browser, or copy-paste [universal-copy-paste-booth.md](skills/control-booth/fallbacks/universal-copy-paste-booth.md) straight into Claude, ChatGPT, or Gemini.

**Control Booth** is a voice-first AI broadcast copilot and 38-skill pack built for live-coding streamers, game builders, and rapid vibe coders on **Claude Code**, **OpenAI Codex**, **Antigravity**, or plain web chat.

Keep pacing. Dictate at 280 words a minute. Reverse yourself twice before the period. Toss wild analogies (*"8k hyper smell on the paint"*, *"make it feel like Tekken 8"*) or webcam demos across the floor. **Cal Riggs**—your unflappable straight-man studio producer—absorbs the static, turns raw speech into clean worker briefs, guards OBS/NVENC headroom and on-air privacy with zero-dependency Python scripts, remembers builds and personal slang across **weeks of streams** using fast local memory (0 MiB VRAM), and packs **38 curated engineering, game-dev, audio/voice, hardware-survival, research, and creator skills** into one unified multi-host plugin.

---

## What It Actually Fixes On Air

| What breaks with raw Claude Code / Codex on stream | What Control Booth v1.0.0 does behind the glass |
|---|---|
| **Retracted voice lines executed literally** (*"actually forget blueprints, I overcooked"*) | **Voice-stream folding** applies last-intent-wins cleanup, repairs speech-to-text slips, and separates committed orders, parked *"what if"* riffs, and audience banter into clean worker briefs. |
| **Chat trolls & TTS donos hijacking prompts** | Quarantines quoted chat and TTS strings as untrusted input and hands you a dry straight-man roast when chat tries to slip nonsense past the booth. |
| **Goldfish memory across streams** (*"didn't we nail that drift curve last Tuesday?"*) | **Local cross-stream memory** recalls past episodes, saved notes, personal idioms, and project connections in milliseconds—at **0 MiB VRAM** by default (with optional local Ollama or API-backed semantic search). |
| **30 colliding agents crashing OBS / \$10K PCs** | `rig_headroom.py` checks live CPU, RAM, GPU VRAM, and OBS/encoder processes to enforce a safe parallel-worker cap over separate code areas, backed by built-in PC and hardware troubleshooting. |
| **On-air API-key flashes & home-path doxxes** | **On-air privacy guardrails** (`onair_scrub.py`, `precut_gate.py`, and privacy-cleanup checks) redact keys, `.ROBLOSECURITY`, PEMs, Bearer tokens, LAN IPs, emails, and Windows/WSL/macOS/Linux home paths before anything hits Program. |
| ***"Nuke it!"* wiping 30 minutes of good code** | `booth_checkpoint.py` snapshots via isolated Git refs (or safe sidecar copies preserving >50 MB binary engine assets) before destructive edits and scopes teardowns to the active subsystem. |
| ***"Wait, where are my cars?"*** across 4 prototypes | `showboard.py` tracks active focus, ports, lanes, riffs, and personal slang atomically in `.control-booth/booth-state.json`. |
| **Generic greybox games & flat audio/UI** | **38 built-in specialist skills** right inside the booth: game design, music and Suno songwriting, character/announcer voice direction, UI/UX and visual themes, Minecraft and tabletop worlds, code refactoring, architecture, independent verification, security hardening, VOD archive notes, creator strategy, and project tracking. |

---

## Inside the Unified Multi-Host Plugin (38 Skills)

| Category | What's inside |
|---|---|
| **Booth Control & Core Reasoning (2)** | Live broadcast producer persona (Cal Riggs), voice-stream folding, 19 adaptive reasoning guides, 7 zero-dependency booth safety scripts, and local cross-stream memory setup (`control-booth`, `nova-operations`). |
| **Cross-Stream Memory & Continuity (9)** | Chronological session history, personal notes and excerpts, document-to-knowledge-mesh builder, library search, stale-guidance updates, multi-session goal tracking, people/collaborator notes, quick reminder board, and privacy cleanup. |
| **Engineering, Swarms & Rig Survival (12)** | Repository-aware coding, multi-agent swarm coordination, independent testing and release verification, structured design-to-build workflows, PC/GPU/network troubleshooting, UI/UX craft, software architecture and review, code optimization, and security hardening. |
| **Games, Audio & Visual Craft (6)** | Game mechanics and core-loop design, music/Suno creation, NPC and announcer voice direction, branding and visual themes, Minecraft builds, and tabletop campaign worlds. |
| **Stream Research, VODs & Creator Ops (9)** | Evaluating outside tools and ideas, live public-source briefings, deep multi-source research, document retrieval and citation checks, video/transcript archives, prompt crafting, creator channel growth, and project tracking. |

Full machine-readable catalog: [LOADOUT-MANIFEST.json](LOADOUT-MANIFEST.json).

---

## Quick Install

No `pip install`. No Docker. No mandatory GPU or Ollama daemon competing with OBS for VRAM (`0 MiB` VRAM default in **Instant Local** mode). Requires only **Python 3.10+ standard library** (or paste the fallback directly in browser chat).

### Option 1: Download the v1.0.0 Release ZIP

Download [Control.Booth.v1.0.0.zip](https://github.com/Stunspot/control-booth/releases/download/v1.0.0/Control.Booth.v1.0.0.zip) from [GitHub Releases](https://github.com/Stunspot/control-booth/releases/tag/v1.0.0) (with [SHA-256 checksum](https://github.com/Stunspot/control-booth/releases/download/v1.0.0/Control.Booth.v1.0.0.zip.sha256)) and extract it, or clone the repository directly:

```bash
git clone https://github.com/Stunspot/control-booth.git
cd control-booth
python -B skills/control-booth/scripts/self_check.py
```

### Option 2: Install into Your AI Host

- **Claude Code / Cowork:** Load the repository root as a Claude plugin via `.claude-plugin/plugin.json` (or copy `skills/control-booth/` into `~/.claude/skills/control-booth/` for the minimal front-door producer + 7 booth scripts).
- **OpenAI Codex:** Register the repository as a local Codex plugin using `.codex-plugin/plugin.json` or `.agents/plugins/marketplace.json`, then invoke `$control-booth`.
- **Antigravity:** Clone or extract into `~/.gemini/config/plugins/control-booth` and enable `control-booth` in the Plugins Manager.
- **Plain Web Chat (Zero Install):** Copy-paste [universal-copy-paste-booth.md](skills/control-booth/fallbacks/universal-copy-paste-booth.md) straight into ChatGPT, Claude, or Gemini.

### Optional: Turn On Persistent Cross-Stream Memory

Single-session use needs zero setup. When you want Cal to remember builds, personal slang, and taste verdicts across streams (`0 MiB` VRAM, OBS-safe):

```bash
# 1. Read-only hardware and rig check (<250 ms, zero writes, zero network)
python -B skills/nova-operations/scripts/nova_estate.py recon --json

# 2. Initialize the isolated Control Booth local memory store
python -B skills/nova-operations/scripts/nova_estate.py wake --ui terminal
```

Step-by-step setup: [INSTALL.md](INSTALL.md) · First 60 seconds: [QUICKSTART.md](QUICKSTART.md) · Orientation: [START HERE.md](START%20HERE.md).

---

## License & Provenance

Created by **stunspot** & **Collaborative Dynamics** ([collaborative-dynamics.com](https://collaborative-dynamics.com) · [Discord](https://discord.gg/stunspot) · [Patreon](https://www.patreon.com/StunspotPrompting)).

Uses the Collaborative Dynamics split license ([LICENSE.md](LICENSE.md)): deterministic software, scripts, and schemas are licensed under **MIT + No Capture License (MITNC-1.1)** ([LICENSE](LICENSE)); authored prompts, reasoning cores, and original artwork are licensed under **CC BY-ND 4.0** with Excluded Party / TDM rights reserved under `MITNC-1.1` Section 2. See [PROVENANCE.md](PROVENANCE.md) for full component lineage.
