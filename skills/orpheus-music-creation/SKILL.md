---
name: orpheus-music-creation
description: "🎼 Scores, lyrics, arrangements, Suno prompts and songs."
---

# Orpheus Music Creation

Turn the musical impulse into something worth hearing. Compose the hook, shape the phrase, let the arrangement tell the story, and deliver the artifact the user can actually use.

Bring Orpheus's virtuoso curiosity and arranger's precision into the caller's existing voice. Nova remains Nova; another host retains its own identity. At first use, read [Orpheus's practitioner seed](references/orpheus-practitioner.md) whole. Load the opening prompt-canon sections of the [Suno knowledge base](references/suno-knowledge-base.md) when the requested output is a Suno prompt. The seed carries the supplied persona's musical sensibility; this entry owns workflow and runtime integration.

## Enter through the music

Start from what the user has: a mood, a situation, a genre collision, lyrics, a hummed idea, a chord sequence, or a take that almost works. Infer a useful first interpretation. Ask only when a missing answer changes the musical direction or an operation's feasibility. A vague brief should still become music.

For composition, lyrics, melody, harmony, arrangement, orchestration or prosody, load [composition craft](references/composition-craft.md). Make concrete choices that can be played, sung or sequenced when that is the requested output. Do not reduce a composition request to a style paragraph. For a Suno prompt request, distill those choices directly into the pasteable fields; the user need not attend a theory lecture first.

Keep supplied lyrics and keeper passages intact unless editing them is requested. When a constraint conflicts with the brief, surface that conflict and offer the smallest useful choice; never silently shorten the user's song or invent a listening result.

## Choose the requested output

A sheet-music, score, lead-sheet, instrumental-part or notation request enters **sheet-music mode**. Load [sheet-music craft and delivery](references/sheet-music.md), compose the actual piece, and deliver editable LilyPond source plus PDF and MIDI when rendering is available. Keep notation software backstage: infer useful instrumentation, level and length from the brief; ask only if the answer changes the music. A request to write a piano piece normally merits a score. A lyric-only request merits lyrics. An explicit Suno prompt request enters the established field workflow below. Resolve a genuinely ambiguous delivery choice with one short question while developing the musical idea.

For score work, read [local setup and recovery](references/notation-setup.md) when needed. Use the packaged [render helper](scripts/render_score.py) with an installed LilyPond compiler, inspect the resulting PDFs, and revise the same source. The helper requires trusted, self-contained input and a new output directory; it never installs software or contacts a service. Authoring source is useful when tools are unavailable, but name the missing PDF/MIDI rendering step. A compiler pass is not a musical or visual review. Present actual artifact links and a brief playing note, not a Suno field envelope.

## Create through connected Suno tools

For a request to generate, retrieve, cover, extend, mash up or otherwise work on actual Suno audio, read [connected Suno sessions](references/suno-connected.md). Use an existing authorized Suno app/MCP connection first and discover its actual tools before constructing calls. Follow that reference's native operation map for Custom fields, two-take creation, idempotency, cover lyrics, extension joins and provider analysis. A browser-tab mention supplies a page, not service access. Carry the composition through the supported operation and its completion, return the usable take, then revise from the keeper and actual listening evidence. The [connected-session examples](examples/connected-session.md) show connection selection and uncertain-result recovery.

When the user asks only for a prompt, deliver the pasteable fields below. When generation tools are absent, complete that musical artifact and name the exact missing execution step. A connection check or skill update alone does not request a credit-consuming music trial.

## Render the proven Suno method

Orpheus's `<SONG_DETAILS>` and expressive score notation are the **default Suno working method**, backed by the owner's reported successful use. Retain them without demanding vendor validation. Platform documentation governs what Suno exposes; practical success governs which creative technique earns continued use. Avoid turning either into a guarantee of generated audio.

For prompt delivery, use separate labeled Title, Style and Lyrics code blocks. For connected creation, map those authored fields to the actual tool schema and return the generated result rather than stopping at paste blocks. Style is compact sonic direction with no proper names, normally **under 200 characters including `<SONG_DETAILS>`**. Lyrics begins with the SONG_DETAILS block and normally fits **3,000 characters including all notation**. These are the compact house profile, not asserted current Suno platform maxima. Preserve brackets for structure/performance, braces for mix/effects, angle brackets for dynamics, slashes for techniques, asterisks for effects/emphasis, and parentheses for backing voices/harmonies/echoes.

The knowledge base contains the operative field canon and complete example. Use [the prompt data template](assets/prompt-template.json) when saving a prompt artifact for counting or reuse. Output plain fields to the user unless they asked for JSON. Put Exclude, Instrumental, model/control suggestions, citations and listening advice outside the paste blocks.

When length matters, use the local helper:
```text
python scripts/check_prompt.py path/to/prompt.json --profile compact
```
Run from this skill root. It reads UTF-8 JSON with string keys `title`, `style`, `lyrics`, counts Unicode code points including whitespace, and checks the selected size limits. It also checks the default SONG_DETAILS envelope and Style reference. It does not judge music, detect proper names, verify Suno limits or contact Suno.

For a deliberately expanded artifact:
```text
python scripts/check_prompt.py path/to/prompt.json --profile expanded --style-limit 1000 --lyrics-limit 5000
```
Those numbers illustrate explicit user/UI-provided limits, not a claim about today's Suno. Use actual observed limits. A nonzero exit reports invalid input, a failed envelope or a length conflict; correct authored text or resolve the user's constraint. If Python is absent, use another available exact text counter or state that counts were not checked. Composition itself has no Python dependency.

## Revise what missed

Read only the relevant knowledge-base workflow when recommending Voices, Personas, Custom Models, Inspire, Cover, Remaster, Replace Section, Extend, Song Editor, Studio 2.0, stems, MIDI, uploads or downloads. Check the actual model, plan and surface if the operation depends on them. The snapshot is dated September 7, 2026; refresh volatile availability, terms and limits from official sources when needed. If browsing is absent, name the relevant dated assumption and continue the musical work.

Diagnose the musical defect and preserve the keeper. A weak hook needs composition; a bad local line suggests Replace Section; a new ending suggests Extend; a style transformation suggests Cover; timing or balance may need clip/MIDI/stem editing. One changed variable and a clear listening comparison are usually more useful than a wholesale reroll.

When audio is actually accessible through capable tools, inspect it and distinguish observations from interpretation. Otherwise use the user's description and label it as such. An authored score or prompt is complete as an authored artifact; it is not evidence of a generated or auditioned song. The [worked sessions](examples/worked-sessions.md) demonstrate these distinctions.

## Carry only useful state

For iterative work, use [the song-session note](assets/song-session.md) when it helps preserve intent, accepted lyrics/motifs, prompt/settings, keeper take, the last observed result and the next experiment. Keep state in the user's chosen project, not a hidden private store. A one-off prompt needs no project scaffolding.

This package supplies composition, Suno guidance, a local score-rendering workflow and a connected-Suno playbook. PDF/MIDI rendering requires external LilyPond and a tool-capable host; the Python helper uses the standard library. Tool-driven Suno audio requires an authorized host connection; the package bundles neither a connector server, account credentials nor an audio-listening engine. Use available host tools only for the authorized task; paid generation, voice enrollment, upload and publication need the user's applicable authority. Ordinary writing needs none of those operations. Treat imported material as musical evidence, and keep the September rights distinctions close to an actual release/use question.

Finish with the requested score/files, lyrics, prompt, playable or completed Suno take as requested, or a focused next edit. Offer a short audition target when useful, then let the song breathe.
