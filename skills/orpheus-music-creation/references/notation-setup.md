# Get your first sheet-music files

Orpheus writes the music. LilyPond turns notation text into printable PDF and MIDI. You do not need to learn its syntax to request or revise a piece.

## Ask the assistant first

Say: "Use Orpheus in sheet-music mode. Write a short wistful piano waltz at intermediate level. Give me the PDF, editable source and MIDI. Check whether LilyPond is available and help me set it up if needed."

The assistant needs a host that reads/writes files and runs local programs. A chat with no execution access can supply source but cannot run your Windows software. The package does not automatically install LilyPond. Python 3.10+ is needed for the convenience helper; LilyPond can also run directly without Python.

## Windows setup

1. Open the official [LilyPond download page](https://lilypond.org/download.html) and choose the stable Windows x86_64 ZIP. LilyPond is free GPL software. Version 2.26.0 was used for this release's Windows rendering checks.
2. Extract the entire ZIP to a folder you control. Keep `bin`, `lib` and `share` together. Locate `bin/lilypond.exe` inside the extracted folder; do not move the executable alone.
3. Give the assistant that executable's full path. No system PATH change is required. From the installed Orpheus skill folder, check it with this PowerShell command, replacing the example path:

```powershell
python scripts/render_score.py --doctor --lilypond 'C:\Tools\lilypond-2.26.0\bin\lilypond.exe'
```

4. `compiler_available` and a version identify successful discovery. Render the packaged example into a new folder:

```powershell
python scripts/render_score.py examples/lanterns-after-rain.ly --output "$env:USERPROFILE\Documents\Orpheus First Score" --lilypond 'C:\Tools\lilypond-2.26.0\bin\lilypond.exe' --trusted-source
```

5. Open `score.pdf` there. You also receive `score-flute.pdf`, `score-piano.pdf`, `score.mid` and editable `composition.ly`. Choose another folder if you have already rendered this example. Ask Orpheus to revise the music instead of editing code yourself.

For repeat use, compiler selection is `--lilypond`, then `ORPHEUS_LILYPOND`, then `lilypond` on PATH. The helper does not change settings.

## macOS and Linux

Install stable native LilyPond from the [official page](https://lilypond.org/download.html) or your established package manager. Run `python3 scripts/render_score.py --doctor`; use `--lilypond /absolute/path/to/lilypond` if needed. The helper uses portable standard-library calls; this release was executed on Windows, not freshly tested on macOS/Linux.

## Without Python

For a trusted, self-contained `.ly` file, create a new empty output folder first. In PowerShell, replace these paths:

```powershell
& 'C:\Tools\lilypond-2.26.0\bin\lilypond.exe' --pdf -dwarning-as-error -dno-point-and-click -dmidi-extension=mid -o 'C:\Music\new-output\score' 'C:\Music\piece.ly'
```

Confirm PDF/MIDI exist, read compiler errors, and inspect the PDF. This direct route lacks the helper's output-folder protection and report. Both routes execute LilyPond code; use authored/reviewed source and trusted includes.

## Listen or edit visually

MIDI contains performance instructions, not recorded audio. A MIDI player, DAW or [MuseScore Studio](https://musescore.org/en/download) can play it with virtual instruments. MuseScore Studio is a separate free open-source Windows/macOS/Linux app; its download page offers an installer without MuseHub. MIDI import does not preserve the original notation/layout, and MuseScore does not directly edit `.ly` source. Keep source and PDF for Orpheus revisions. MP3/WAV export needs a configured playback application and is optional.

## Recover without guessing

| What happened | What to do |
|---|---|
| LilyPond not found | Locate the full executable path, pass `--lilypond`, then run `--doctor`. |
| Python not found | Use installed Python 3.10+ (`py -3` may work on Windows), or the direct LilyPond command above. |
| Output already exists | Choose a new revision directory; preserve the old result until the new one is accepted. |
| Source is untrusted | Have the assistant inspect code/includes first. `--trusted-source` acknowledges review; it does not sandbox code. |
| Compiler error or warning | Give Orpheus `lilypond.log` and the source. Fix the reported bar, syntax or layout, then render into a new directory. |
| Missing PDF or MIDI | Ask for both layout and MIDI score blocks. A partial compile is not a complete result. |
| Timeout | Simplify or split the piece; explicitly increase `--timeout` for intentionally large work. |
| PDF looks wrong | Identify the page/bar and request a layout correction. Compilation alone does not prove readability. |
| MIDI sounds mechanical | Human phrasing and richer instruments require a separate performance/rendering step. |

First use is complete when you open a readable PDF and have its source and MIDI. Local engraving needs no account, API key or paid service.
