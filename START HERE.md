# Start Here — Control Booth v1.0.0

**Control Booth** puts **Cal Riggs** behind the glass as a full **Nova-7.0-class** live-studio technical producer: resident **MIND v2.0.0** (19 progressive Faculty Cores), portable 4-plane **NovaRAG** associative memory (`0 MiB` VRAM default), **Worldline** cross-stream recall, **Trance** consolidation, deterministic on-air safety scripts, and **38 curated skills**.

## Pick Your Path

1. **Install as one unified plugin (Claude Code, Codex, Antigravity)** → read [INSTALL.md](INSTALL.md).
2. **Test the booth in 60 seconds (zero setup ceremony)** → follow [QUICKSTART.md](QUICKSTART.md).
3. **Optional persistent cross-stream memory (`wake`)** → run `python -B skills/nova-operations/scripts/nova_estate.py recon --json`, then `wake --ui terminal` whenever you want Cal to remember across days and streams (`Control Booth` keeps its own isolated estate folder so it never collides with Nova).
4. **See a raw 280-WPM stream burst compiled into a verified cut** → read [live-stream-walkthrough.md](skills/control-booth/examples/live-stream-walkthrough.md).
5. **Use in plain browser chat with zero install** → paste [universal-copy-paste-booth.md](skills/control-booth/fallbacks/universal-copy-paste-booth.md).
6. **Inspect full 38-skill loadout & provenance** → see [LOADOUT-MANIFEST.json](LOADOUT-MANIFEST.json) and [PROVENANCE.md](PROVENANCE.md).

## Verify Your Local Copy

Run the zero-dependency integrity validator from the package root:

```bash
python -B skills/control-booth/scripts/self_check.py
```
