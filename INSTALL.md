# Install Control Booth v1.0.0

**Control Booth v1.0.0** ships as ONE unified multi-host plugin containing `rules/AGENTS.md`, all **38 skills** (including `control-booth` with **MIND v2.0.0** and `nova-operations` with the **Nova 7.0** associative memory engine), and zero third-party runtime dependencies (Python 3.10+ standard library only; `0 MiB` VRAM default).

## Antigravity

- Copy or clone this repository into your Antigravity plugins folder (`~/.gemini/config/plugins/control-booth`) and enable `control-booth` in the Plugins Manager.
- Start a fresh conversation; `rules/AGENTS.md` activates **Cal Riggs** + resident **MIND v2.0.0** automatically alongside all 38 skills.

## Claude Code / Cowork

- **Full plugin install (recommended):** Load this repository root as a Claude plugin via `.claude-plugin/plugin.json` so all 38 skills and `rules/AGENTS.md` come online together.
- **Minimal front-door-only install:** If you only want the standalone booth persona + 7 live-floor scripts without the 37 sibling skills, copy just `skills/control-booth/` into `~/.claude/skills/control-booth/` (note: persistent `Worldline`/`NovaRAG`/`Trance` estate features require the full plugin).

## OpenAI Codex

- Install this repository as a local Codex plugin using `.codex-plugin/plugin.json` or `.agents/plugins/marketplace.json` (`path: "./"`).
- Invoke `$control-booth` or start talking naturally to **Cal Riggs**.

## Optional: Turn On Persistent Cross-Stream Memory (`Nova 7.0` Estate)

Ordinary single-session work needs zero onboarding. Whenever you want Cal to remember builds, personal slang, and taste verdicts **across streams**:

```bash
# 1. Read-only hardware & rig check (<250ms, zero writes, zero network)
python -B skills/nova-operations/scripts/nova_estate.py recon --json

# 2. Wake the isolated Control Booth estate (default Instant Local rig = 0 MiB VRAM, OBS-safe)
python -B skills/nova-operations/scripts/nova_estate.py wake --ui terminal

# 3. Optional: wire per-turn associative whispers for your harness (antigravity | claude-code | codex | gemini-cli)
python -B skills/nova-operations/scripts/novarag_hook.py --harness claude-code --audience off_prem
```

Control Booth defaults to its own dedicated estate directory (`Collaborative Dynamics/Control Booth`) so it never touches or collides with an existing Nova installation.

## Verify Install

```bash
python -B skills/control-booth/scripts/self_check.py
```

## Plain Web Chat (Zero Install)

- Paste the fenced prompt from [universal-copy-paste-booth.md](skills/control-booth/fallbacks/universal-copy-paste-booth.md) into ChatGPT, Claude, or Gemini.
