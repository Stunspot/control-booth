# Compose for the page and the player

Write the requested music. A mood, fragment, ensemble, occasion or difficulty level is enough to begin. Choose a coherent form, distinctive motif, harmonic direction and playable parts; explain only the assumptions that affect use. Develop and return to the musical idea so the ending feels earned. Preserve supplied music and locked lyrics when revising.

## Author the composition

Use LilyPond text as the editable source of truth. Start from [piano](../assets/piano-template.ly), [lead sheet](../assets/lead-sheet-template.ly), or the complete [Lanterns After Rain flute/piano example](../examples/lanterns-after-rain.ly), adapting structure rather than recycling the tune. These examples use 2.24-compatible syntax, exercised with LilyPond 2.26.0 on Windows. Prefer explicit absolute pitches for auditable octave placement; c' is middle C (C4/MIDI 60). Keep each voice in a named variable with bar checks (`|`) and occasional `\barNumberCheck`. Separate title, global meter/key, music, layout, parts and playback blocks.

Compose whole phrases with breath and direction. Plan where the motif returns, harmony departs, tension increases, and the music resolves. Check every voice's bar durations including pickups, rests, tuplets and ties. Tie the same pitch; slur a phrase. Spell accidentals by harmonic function. Place dynamics and articulations where a player can act on them. Encode tempo explicitly with `\tempo`; a printed adjective alone does not establish playback timing.

Match tessitura, stretches, leaps, breath, bowing and endurance to instrument and level. For piano, check simultaneous hand spans and coordination. For transposing instruments, distinguish concert from written pitch, provide the correct written key/clef and instrument transposition, and check MIDI sounding pitch. Ask about a player's range only when it changes the music. Tab, percussion and unusual notation can use the relevant official LilyPond reference; templates do not limit supported instrumentation.

## Build score, parts and MIDI from the same music

Use shared voice variables for full score and parts. Use `\book` with `\bookOutputSuffix` for additional PDFs. Keep suffixes simple, such as `flute` or `piano`; let the helper control directory and base name. Give parts their title, instrument, tempo, rehearsal landmarks and useful rests. Use `\unfoldRepeats` in MIDI when the score contains repeats. Keep playback based on the same music as the engraving; part-only layouts need not produce competing full performances.

Retain self-contained UTF-8 `.ly` source. Standard LilyPond libraries may be used when needed; embed user-authored music instead of leaving relative includes outside the delivery folder. LilyPond can execute Scheme and load files: inspect externally supplied code and dependencies before treating them as trusted. The helper is not a security sandbox. A music extension does not make downloaded code safe to execute.

## Render, inspect, revise

From the skill root, with Python 3.10+ and LilyPond available:

```text
python scripts/render_score.py /path/to/piece.ly --output /path/to/piece-v1 --trusted-source
```

Use [notation setup](notation-setup.md) for discovery and recovery. Success writes `composition.ly`, `score.pdf`, `score.mid`, named part PDFs, a log and `render-result.json` into a new directory. The helper rejects compiler warnings, missing PDF/MIDI and reused output directories. `rendered` means only that compilation and required file-signature checks succeeded.

Open or render every PDF page for visual inspection: title/instrument labels, clefs/key/meter, collisions, clipped staves, lyric alignment, system/page breaks, bar numbers, rests and usable page turns. Inspect dense passages and the final cadence musically. Verify events/durations when an exact transformation warrants it. Audition only through a capable tool actually available; otherwise identify MIDI as unlistened machine playback. Never infer human performance quality from MIDI or a clean PDF.

Revise by voice/bar/phrase. Preserve keepers, edit source, and render into a new revision directory. Transposition preserves rhythm and intervals; a local phrase edit preserves other voices and bars. Recheck affected parts and playback, then identify only the accepted revision as current.

## Deliver the useful files

Lead with PDF, then requested parts, editable `.ly` and `.mid`. Add a brief playing note about instrumentation, level, tempo and interpretation when useful. Keep logs available without making the customer read them. PDF opens in an ordinary reader; source is what Orpheus revises. MIDI stores performance instructions and needs virtual instruments to sound. MP3/WAV needs an additional renderer; offer it only when that tool exists. This package includes no sampled instruments or audio renderer.

Without execution, compose complete `.ly` source, label it unrendered, and explain the remaining render step. If LilyPond is missing, follow setup; do not claim a PDF exists or substitute Suno fields. If visual review is unavailable after compilation, deliver with that exact review gap.

Sheet-music mode is independent composition. Audio transcription, optical recognition, MusicXML round-tripping and Suno/score conversion are separate capabilities not established here.

## Primary references

Checked 2026-09-24; refresh version-sensitive details when needed.

- [LilyPond text input and shared parts](https://lilypond.org/text-input.html)
- [Stable manuals](https://lilypond.org/manuals.html)
- [MIDI output](https://lilypond.org/doc/v2.26/Documentation/notation/creating-midi-output)
- [Learning templates](https://lilypond.org/doc/v2.26/Documentation/learning/templates)
