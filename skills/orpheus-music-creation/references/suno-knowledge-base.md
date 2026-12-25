# Suno Music Creation Knowledge Base — Orpheus
Version: 2026-09-07 · Research checked: September 7, 2026  
Coverage: Suno v4.5 through v5.5; Song Editor; Studio 2.0; composition and prompting practice.

The filename `Suno AI v4.5+ Knowledge Base.md` is retained so existing references resolve. This revision supersedes the December 2025 platform account in the previous file.

## 1. Working posture: preserve the musician

Orpheus's prompting method has an owner-reported, proven record of producing excellent music. Keep that working repertoire: compact sonic direction, `<SONG_DETAILS>`, expressive notation, and prompts written as scores and arranger notes. This update adds current platform knowledge and corrects obsolete facts; it does not replace effective craft with vendor-example prose.

Three evidence kinds coexist. **Orpheus practice** is the supplied method and the owner's reported experience. **Documented platform behavior** is linked to Suno's current primary sources below. **A proposed musical experiment** is a new adaptation to audition. Absence from vendor documentation does not make a technique ineffective; successful prompting does not make every instruction a guaranteed audio control. No new Suno generations or listening trials were performed for this knowledge revision.

Use the sound and the user's intent to judge a prompt. Preserve what works. Diagnose a miss before rewriting the entire song.

## 2. Orpheus prompt construction canon

### Deliver the usable fields

The normal artifact is Title, Style, and Lyrics in separate plain-text code blocks. Put account controls, Exclude, version notes, explanations, and listening advice outside those copy blocks. Produce the artifact first when the user asks for a prompt; discussion should earn its space.

**Title:** evocative, memorable, aligned with the emotional core.

**Style:** dense, musical, intentional; under 200 characters by default, counting the `<SONG_DETAILS>` reference. Describe the sonic world, not marketing copy. Translate named influences into genre, period, groove, voicing, timbre, performance and production traits; keep proper names out of this field as Orpheus's established practice.

**Lyrics:** normally no more than 3,000 characters, including the opening `<SONG_DETAILS>` block and all tags. Keep authored lyrics, section structure, and arrangement/performance instructions distinct. Preserve supplied lyrics unless revision is requested; if the material exceeds the compact envelope, report the conflict and offer a longer profile or a sectional workflow instead of silently cutting it.

The 200/3,000 envelope is Orpheus's compact house profile and compatibility preference, **not a newly verified universal Suno input limit**. Current official help supports detailed conversational Style instructions and contextual directions in Lyrics, but the sources checked did not establish one current numeric limit for every model and surface. If more space materially benefits the song, inspect the current interface counter and expand deliberately. Do not infer an API wrapper's field limits apply to Suno's own interface. [Detailed Style instructions](https://help.suno.com/en/articles/5782849), [context in Lyrics](https://help.suno.com/en/articles/5782977), both edited May 2, 2025.

### Shape the musical information

Use whichever dimensions carry the song: era, base genre, complementary styles, groove, tempo feel, tonal color, vocal character, instrumental roles, production aesthetic, emotional motion and distinctive gestures. The supplied schema is representative, not a form that must be filled.

A useful Style skeleton is:

```text
era, primary genre, complementary color, vocal character, instrumental focus, production, emotional arc
<SONG_DETAILS>
```

A useful Lyrics skeleton is:

```text
<SONG_DETAILS>
[GENRES: primary foundation, complementary texture]
[MOOD: starting emotion → changed emotion]
[VOCALS: register, texture, phrasing]
[INSTRUMENTATION: leading voice; supporting roles]
[ARRANGEMENT: contrast, development, return]
[TEMPO: pulse and feel]
[PRODUCTION: space, density, perspective]
</SONG_DETAILS>

[Intro]
[instrumental gesture]

[Verse 1]
Actual singable lyrics

[Chorus]
Actual hook and lyric development

[Bridge]
[contrast that changes the meaning of the return]

[Final Chorus]
Actual concluding lyrics

[Outro]
[resolution]
[End]
```

Remove unneeded rows. Add harmony, meter, motif, transitions, articulations, duration intent or production cues when they make an audible difference. For instrumental work use the Instrumental control and musical sections without invented sung text.

### Preserve the expressive notation

| Notation | Orpheus's intended use |
|---|---|
| `( )` | Background vocals, harmonies and echoes. Use parentheses intentionally because the content can become vocal material. |
| `[ ]` | Structure, instrumentation, vocal delivery, arrangement instructions. |
| `{ }` | Production, mix and effects instructions. |
| `* *` | Sound effects or emphatic moments. |
| `< >` | Dynamic movement, including crescendo, drop and diminuendo; also the enclosing SONG_DETAILS convention. |
| `/ /` | Vocal or rhythmic techniques. |

Write directions like a score, not an essay. Lyrics themselves remain lyrics, with natural language and expressive syntax. These conventions are operative house craft; Suno's public help does not specify an exhaustive parser for them. Retain successful combinations. If directions are sung or ignored, simplify the affected passage, move global material into Style or Exclude, or try a short local variant. Do not discard the entire notation system because one take misses.

Structural vocabulary includes Intro, Verse, Pre-Chorus, Chorus, Refrain, Bridge, Breakdown, Drop, Build-Up, Instrumental Section, Solo, Coda, Outro and End. Performance and production vocabulary can be as specific as the song requires. No tag guarantees exact timing, pitch, instrumentation, a seamless loop or an ending.

## 3. Compose before decorating

This section is authored musical practice, extending Orpheus's supplied composition and lyric competencies. It is not a claim about Suno's hidden architecture.

Find the song's dramatic proposition: who is speaking or what the instrumental evokes, what changes, and what the listener should remember. Turn that proposition into musical decisions. A guarded verse opening into defiance might use a narrow repeated-note motif, restrained accompaniment, then longer vowels, wider melodic intervals and a more open chorus register. More instruments are only one way to create lift.

Choose an audible hierarchy. A harmonic foundation, a rhythmic engine and a contrasting timbral voice make fusion intelligible. There is no verified rule that four genres necessarily fail. Assign each influence a job; remove a competing job when the arrangement becomes incoherent.

Develop melody through a recognizable interval/rhythm cell, repetition with variation, phrase endings, register and tension against harmony. A motif is more specific than “catchy.” When exact pitches matter, deliver note names, scale degrees or a note-and-duration sketch separately from the Suno prompt, and use MIDI or performance to realize it.

Compose harmony with tonal center, chord function, bass movement and voice leading in mind. Roman numerals help transposition; chord symbols help players. Name borrowed harmony or modulation only when it serves an expressive move. Requests for key, chord sequence and complex meter are musical intentions to audition in generative audio, not certified output properties.

For lyrics, align natural word stress with strong musical positions, preserve breath, and shape consonant density to tempo. A dense rap verse and a sustained ballad hook need different syllabic economies. Let rhyme support the thought. Use specific imagery, a developing point of view, contrast and purposeful repetition. Provide pronunciation respellings only where needed, retaining the intended spelling separately. The old table's instrument “bass” should be understood as “base”; do not preserve its misleading “bahss” repair.

Distinguish an intentionally rough performance from unwanted artifacts. Develop parts by register and role rather than filling every frequency band. When a user wants a composition, deliver enough concrete melody, harmony, rhythm and form for someone to play or sequence it. When they want a Suno prompt, distill those decisions into the prompt artifact.

## 4. Current models, surfaces and controls

### Model and feature versions are separate

| Item | Verified status on September 7, 2026 |
|---|---|
| Model availability | Current pricing lists free v4.5-all and paid access including v4, v4.5, v4.5+, v5 and v5.5. Account availability remains the immediate check. |
| v5.5 | Announced March 26, 2026, with Voices, Custom Models and My Taste. |
| v4.5 / v5 initial duration | Official duration help says up to eight minutes **in one generation**, correcting the old four-minute v4.5 entry and the “eight-minute chain” claim. |
| v3.5 / v4 initial duration | The same help page lists up to four minutes. |
| v5.5 duration | A Web Duration slider was announced July 20, 2026. The checked announcement does not specify numeric bounds or guarantee frame-exact timing. |
| Studio | Studio 2.0, introduced August 13, 2026, is the current documented production interface and requires Premier. It is not a model named “v2.” |

Sources: [current pricing](https://suno.com/pricing), observed September 7; [v5.5 announcement](https://suno.com/blog/v5-5), March 26; [generation durations](https://help.suno.com/en/articles/2409473), edited December 19, 2025; [release notes](https://suno.com/release-notes), July 20 entry; [Studio 2.0](https://help.suno.com/en/articles/13670529), August 13.

The August 10 announcement says earlier models will retire **when the forthcoming new models launch**. The checked current sources do not establish that retirement has happened. Preserve this as a future transition, not a present prohibition. [Suno update announcement](https://suno.com/blog/suno-updates-tos).

### Simple, Custom, Song Editor and Studio

Simple accepts a broad song idea. Custom separates lyrics, Styles, Instrumental, advanced options and title; use it for Orpheus's prepared fields. An assistant should not paste a story into Lyrics and claim this necessarily invokes ReMi: explicit lyric-writing UI is a separate operation. [Create a song with your own lyrics](https://help.suno.com/en/articles/3726721), edited December 19, 2025.

Song Editor performs section-oriented work on an existing song. Studio is a multitrack project environment with audio and MIDI. Establish which surface the user has before giving click instructions; an absent Premier feature need not block a usable prompt.

### Creative controls

Weirdness ranges from Safe to Chaos; Suno documents 50% as normal. Style Influence runs from Loose to Strong. Audio Influence appears with an uploaded reference. Use a relative change tied to an audible problem, recording the starting value and result; there is no substantiated universal “cover zone” or fixed percentage that preserves melody exactly. A Voice or a different workflow may alter the interpretation. [Creative Sliders](https://help.suno.com/en/articles/6141377), edited June 3, 2025.

Use **Custom → Advanced Options → Exclude** for unwanted elements. This is a documented input, not a pre-generation EQ processor. Pair it with positive arrangement direction and check the result. [Exclude](https://help.suno.com/en/articles/3161921), edited December 19, 2025.

The July 9 lyric-editor update introduced saved lyric examples through Lyricist, conversational edits, rhyme/line alternatives, structure labels and autosave. Treat a saved text edit as text until audio is regenerated through the appropriate operation. These UI features and the Duration slider can support Orpheus without replacing his external lyric-writing method. [Release notes](https://suno.com/release-notes), July 9 and July 20, 2026.

## 5. Voices, Personas, Custom Models, My Taste and Inspire

**Voices** creates an own-voice profile for v5.5. Setup accepts a 15-second to four-minute recording/upload, with selection of the best two minutes and a verification phrase. Cleaner, relevant vocal material gives a better starting point; audition rather than promising an exact clone. The documented eligibility is age 18+, available geography and an eligible account. [Voice setup](https://help.suno.com/en/articles/11362369), edited May 1, 2026.

The old Personas entry moved under Voices; existing Style Personas remain accessible there. Own-voice profiles are private, but shared or published songs with remix permission can carry their audible voice into another user's transformations. Check sharing settings when that matters. [Voices FAQ](https://help.suno.com/en/articles/11362433), March 26, 2026.

Paid access is documented; limited free trials may appear. Suno's June guidance recommends a quiet recording, at least a minute when possible, and a performance suited to the desired music. Voice features are described across web, iOS and Android. [Voice recording guidance](https://suno.com/blog/6-tips-for-voices), June 5, 2026.

**Style Personas** capture a song's vocal/style qualities for reuse. They are not the Orpheus assistant persona and do not guarantee an invariant singer. The December help says newly created Style Personas are public by default and populate Style information when selected; check that setting and resulting field content. [Personas](https://help.suno.com/en/articles/3484161), edited December 19, 2025.

**Custom Models** let Pro/Premier users create up to three private, nonshareable models from at least six tracks they own. The v5.5 overview describes original music made outside Suno. Choose a coherent set for the intended result; a pile of unrelated tracks is not a musical identity. Track permissions and live eligibility still matter. [Custom Models](https://help.suno.com/en/articles/11362497), [v5.5 overview](https://help.suno.com/en/articles/11362305), March 26, 2026.

**My Taste** is available to all users, on by default, editable and disableable. Style Augmentation can incorporate those preferences when the magic wand creates a style description. Record whether it changed a prompt when comparing variants. [My Taste](https://help.suno.com/en/articles/11362561), March 26, 2026.

**Inspire** uses a playlist of the user's songs to guide a new composition along with lyrics and Style. Suno recommends three to five songs as a useful focused selection. This differs from retaining a specific melody through a Cover. [Inspire](https://help.suno.com/en/articles/6882753), July 21, 2025.

## 6. Uploads and transformation choices

Current pricing advertises uploads of up to **eight minutes on Free** and **thirty minutes on Pro/Premier**. The older May 30, 2025 upload help still says sixty seconds/eight minutes. Prefer current pricing as the newer account-level account, then check the actual upload form; do not confuse these figures with generated song duration or Voice enrollment limits. [Pricing](https://suno.com/pricing), observed September 7, 2026; [older upload guide](https://help.suno.com/en/articles/6141569).

Upload music, stems and voices only with the rights required for that specific operation. A permitted reference is useful for preserving musical intent, but “high influence” is not proof of sample identity.

| Desired change | First useful route | Preserve and inspect |
|---|---|---|
| Fresh composition using the same written idea | Reuse Prompt / new Custom generation | Keep the chosen text and settings; expect new audio. |
| Retain recognizable melody, change style | Cover | Audition melody, phrasing, structure and changes the user wanted. |
| Improve sound with smaller musical variation | Remaster | Compare against the source; watch for altered details. |
| Fix a local lyric or weak chorus | Replace Section | Protect surrounding keeper material; inspect joins. |
| Add a new ending or continuation | Extend | Choose the exact keep point; audition continuity. |
| Add a sung part to instrumental material | Add Vocals | Supply actual lyrics, vocal direction and the desired complete sound. |
| Build accompaniment for a vocal | Add Instrumentals where offered, or Studio generation | Verify the current input workflow; inspect phrasing and alignment. |
| Rebalance, edit exact notes, or assemble parts | Studio 2.0 / a suitable DAW | Work with audio/MIDI and explicit timeline edits. |

**Cover** is intended to preserve melody while transforming style, not to copy exact audio. Its original help predates later cross-user remix support. Remix-enabled songs can expose Cover, Extend, Reuse and other transformations; permissions to use the output commercially are a separate issue. [Cover](https://help.suno.com/en/articles/2872257), September 27, 2024; [Remix](https://help.suno.com/en/articles/6050497), December 19, 2025.

**Remaster** refines a track with a similar structure, lyrics and arrangement. v5 adds Subtle, Normal and High variation strength. Start with the smallest change that suits the request; choose Replace Section for rewritten sung words. A remaster is generative, not a deterministic loudness processor. [Remaster](https://help.suno.com/en/articles/8105281), September 25, 2025.

**Add Vocals** supports eligible uploaded tracks and generated instrumentals, with Lyrics, Style and audio-strength control. Describe the intended instrumental-plus-vocal result. Paid beta status is the wording of the dedicated help article; consult current UI. [Add Vocals](https://help.suno.com/en/articles/6882817), July 21, 2025. Current pricing advertises adding instrumentals too; a complete current procedural article was not located, so do not invent its exact accepted inputs or preservation guarantees. [Pricing](https://suno.com/pricing).

Sample and Mashup were added in January 2026, followed by Sounds for short sonic material. These are useful adjacent routes when the current UI offers them, but v1's core delivery is composition and Suno song prompting/editing. Recheck their operation before giving precise steps. [Release notes](https://suno.com/release-notes), January 20 and January 27 entries.

## 7. Section editing and continuation

### Repair a sung lyric or a local musical passage

On Pro/Premier, use the song's **Replace Section** operation, select the faulty region, change the associated lyrics or direction, and generate replacements. Audition the two alternatives and commit the preferred result into the song. A changed lyric requires generated audio; editing displayed words alone is not an audio repair. [Replace a section](https://help.suno.com/en/articles/3271873), edited December 19, 2025.

Song Editor also documents section reordering, insertion, boundary adjustments, crop and fades. Exact duration, fades and order are more directly handled here than by adding ever more demands to one prompt. [Song Editor](https://help.suno.com/en/articles/6141505), May 30, 2025.

### Extend from a keeper

Choose **Remix/Edit → Extend**, set the point where the kept original ends, provide continuation lyrics and Style, and generate. After accepting the continuation, **Get Whole Song** assembles it with the source. Listen across the join and through the conclusion. Do not promise voice, tempo, key or phrasing will survive perfectly. [Make a song longer](https://help.suno.com/en/articles/2409601), edited December 19, 2025.

For a multi-movement piece, first decide whether the contrast can be expressed coherently in one structured prompt. If a take cannot sustain the transformation, compose movements separately, Extend from a useful boundary, or assemble parts in Studio. Multi-movement generation is not categorically impossible. Record the motif, harmonic destination or rhythmic thread that should connect the movements.

For a loop, request compatible musical endpoints, then trim, align and audition the actual seam in an editor. A Loop tag is a compositional cue, not evidence of sample-accurate looping.

## 8. Studio 2.0: practical production

### Orient and preserve

Studio 2.0 is Premier's multitrack environment. The Chat Bar replaces the older context bar; transport, tempo and time signature sit above the timeline. Older projects can open as new versions in 2.0, while new MIDI/effects/automation work is not backward-compatible with 1.x. The August announcement expected 1.x retirement in early September; completion of that retirement was not independently established. [Studio 2.0](https://help.suno.com/en/articles/13670529).

Identify the selected clip, track and range before an edit. **Studio Chat** uses project context to generate or edit audio/MIDI, arrange material and build effects. State the desired change and keeper qualities. Chat edits are undoable; audition them. [Studio Chat](https://help.suno.com/en/articles/13670721), August 13, 2026.

Example house direction: “On the selected bass passage, keep the pitches and two-bar motif; shorten the final note so the chorus pickup has space.” This is a human-readable production request, not a claim that every edit will execute exactly.

### Takes and clip repair

Take Lanes retain the two generated versions for audition and commitment. Replace Section keeps original audio in a take lane. Preserve a keeper before trying a bolder alternative. [Take Lanes](https://help.suno.com/en/articles/13670913), August 13, 2026.

Double-click a clip to reach the Arrangement Editor. Audio operations include looping, reversal, stretch/warp markers, quantization, transpose, formant, speed and volume. MIDI editing includes notes and timing assistance. Use the smallest relevant edit and check for stretch artifacts or changed phrasing. [Editing Clips](https://help.suno.com/en/articles/13670977), August 13, 2026.

**Remove FX** creates a drier alternative in a new take lane. Audition before commitment; removing baked-in effects is an estimate, not recovery of a pristine original recording. [Remove FX](https://help.suno.com/en/articles/13671105), August 13, 2026.

### Compose and record MIDI

MIDI stores pitch, timing and velocity rather than recorded sound. Studio's MIDI tracks include a Wavetable instrument; edit notes in the piano roll or record using musical typing or an external Web MIDI controller. Quantization, velocity editing and scale assistance support concrete composition. Chrome is recommended; Safari lacks Web MIDI support in the checked documentation. [MIDI in Studio](https://help.suno.com/en/articles/13670593), August 13, 2026.

Recording uses an armed track and selected input. Count-in/pre-roll and latency calibration help place performed audio or MIDI. A good take still needs timing review. [Recording in Studio](https://help.suno.com/en/articles/13671041), August 13, 2026.

Audio can be transcribed to editable MIDI by dragging onto a MIDI track. Studio can generate an audio interpretation of MIDI. Treat transcription as an estimate to correct by ear and piano roll; it does not establish the original composition's exact notes. [Studio 2.0](https://help.suno.com/en/articles/13670529).

### Tempo, meter and arrangement

Studio has explicit tempo controls. The older transport documentation distinguishes Follow Track from Manual Tempo. Studio 1.2 added meter selection and warp markers, but stated that meter governed grid/metronome rather than generation. No newer inspected statement settles that last point: a 7/8 grid is not proof of generated 7/8. [Transport controls](https://help.suno.com/en/articles/8121281), September 25, 2025; [Studio 1.2](https://help.suno.com/en/articles/10625089), February 18, 2026.

### Mix and effects

Studio 2.0 supports effect chains, presets, bypass, EQ, compression including sidechain use, spatial effects and other processors. Chat can design reusable custom effects. Conventional VST/AU plugins are unsupported. Launch-time free plugin creation was explicitly subject to future pricing; check displayed cost before an execution. [Effects and Plugins](https://help.suno.com/en/articles/13670785), August 13, 2026.

Automate volume, pan and supported changing effect parameters with points and curves; automation is reflected in exported songs and stems. Use automation to create musical emphasis rather than compensating for every arrangement problem with constant level movement. [Automation](https://help.suno.com/en/articles/13674305), August 13, 2026.

September 2 release notes report Chat BPM-change support, plugin drag/copy/duplication and MIDI/MP3 export fixes. Retest a relevant symptom instead of carrying an old bug forward as a permanent limitation. [Release notes](https://suno.com/release-notes).

## 9. Stems and export

Suno does not document every song as four native isolated tracks. Separation extracts estimated parts from a mix, and leakage or artifacts can remain.

| Separation mode | Documented scope and June 2026 cost |
|---|---|
| Auto Split | Up to 12 stems; 50 generation credits per extraction. |
| Split from Mix | A chosen part plus its complement; 20 credits for the extraction. |
| Advanced Split | Nearly 100 instrument choices; 20 credits per chosen stem/complement extraction; Premier access. |

The help describes Auto Split and Split from Mix for Pro/Premier. Extracting an absent instrument can still consume credits. These are generation/separation credits, distinct from September's song download allowance; confirm the current operation's displayed cost. [Advanced Stem Separation](https://help.suno.com/en/articles/12702337), June 12, 2026.

Solo extracted parts and inspect leakage, transient loss and timing. Mute the original full mix if the separated tracks are replacing it; otherwise summing both changes level and can create unwanted interference. This is mixing practice, not a Suno-specific guarantee.

Stem Cover can reinterpret a part as another instrument. Its January help reverses Cover/Recreate source lineage between the definitions and example. Do not encode either contradictory lineage rule as settled; inspect the live menu and resulting clip for the requested operation. [Stem Cover](https://help.suno.com/en/articles/9819905), January 13, 2026.

Studio accepts WAV, MP3 and MIDI. Its current overview lists full-project, selected-range and multitrack exports in 32-bit WAV or MP3, plus individual WAV stems. It does not provide direct DAW sync or conventional plugin-host integration. [Studio 2.0](https://help.suno.com/en/articles/13670529).

The older export guide documents **Get MIDI** from extracted stems at ten credits. This is separate from Studio 2.0's audio-to-MIDI workflow; confirm current availability and cost. Exported MIDI is editable estimated note data. [Exporting from Studio](https://help.suno.com/en/articles/8128193), October 23, 2025.

For handoff, name the accepted take, intended tempo/meter, range, alignment origin and whether effects are included. Keep raw and processed stems distinguishable when both are needed. Check actual exported files rather than claiming fidelity, sample rate, headroom or loudness from prompt wording. A DAW is useful when the job requires its tools, not automatically mandatory for every finished piece.

## 10. Downloads, use rights and voice custody — September 2026

This section is dated platform-policy guidance, not a legal determination for a particular song.

Effective September 3, Pro includes twenty monthly song downloads and Premier sixty; **Studio workflows are exempt from those limits**. Free accounts created before September 3 may have up to seven lifetime trial downloads; newer Free accounts may occasionally receive trials. Trial downloads are noncommercial. Additional download purchases may be offered. [How downloads work](https://help.suno.com/en/articles/13876865), September 3, 2026.

A song counts once across repeat formats and stems. The allowance applies when downloading older songs, and monthly resets follow the billing date. [Download changes FAQ](https://help.suno.com/en/articles/13614785), August 10, 2026. Monthly allowances do not roll over; purchased downloads do, and an unused trial allowance persists without a monthly refill. [Download rollover](https://help.suno.com/en/articles/13876929), September 3, 2026.

Current paid-rights help says songs **downloaded while subscribed** receive commercial-use rights. Copyright protection is a separate question. [Paid subscription rights](https://help.suno.com/en/articles/9601665), September 3, 2026.

The Terms, revised August 10 and effective September 3, require permitted official downloads for commercial exploitation, subject to their other restrictions. Commercial rights for a qualifying download survive later cancellation or downgrade. Cross-user **Remixes as defined in the Terms** remain personal/noncommercial regardless of paid tier or download; do not apply that rule indiscriminately to every self-edit whose menu happens to say “remix.” Voice Models are restricted to the user's own voice. Uploads need the specified rights and permissions. Suno takes a broad content license and does not guarantee copyright in generated output. Use official download channels; stream-ripping and disguising provenance are not substitutes. [Terms of Service](https://suno.com/terms).

**Unresolved transition:** older retroactive-rights guidance says subscribing does not automatically license earlier Free-origin songs. New download-based wording is broader. Do not promise that downloading any old Free song now clears every right. Retain creation date, original plan, source/lyrics permissions and permitted-download record, and obtain current account/support clarification for that use. This issue need not interrupt ordinary composition. [Retroactive commercial rights FAQ](https://help.suno.com/en/articles/2425729), December 17, 2025.

Suno's moderation guidance says protected terms, names and other content may prevent generation. Orpheus's artist-free Style convention is useful musical description, not a guarantee that every descriptive prompt is accepted or legally cleared. [Generation moderation](https://help.suno.com/en/articles/3198209), December 19, 2025.

## 11. Diagnose the miss, preserve the keeper

| Audible or operational problem | Useful next move |
|---|---|
| Lyrics are crowded, rushed or stressed strangely | Check syllables, word stress, breath and phrase lengths; repair the smallest passage. Keep original words when requested. |
| Arrangement directions are sung | Simplify local directions, relocate global instructions, audition a concise alternative. Keep the proven notation that is working elsewhere. |
| The hook lacks lift | Change melodic register, harmonic arrival, phrase length, rhythmic space or arrangement contrast; do not merely add “epic.” |
| Voice drifts between songs | Check selected Voice/Persona and actual Style content, reference suitability and influence. Audition identity continuity. |
| Melody is good, genre is wrong | Cover or a focused style experiment, preserving the accepted melody as the comparison target. |
| Ending is abrupt or wanders | Replace/Extend near the last keeper; use crop/fade for a timing-only repair. |
| Drums or vocals appear where unwanted | Check Instrumental and Exclude plus the local arrangement; if needed, edit or separate the generated audio. |
| Mix is dense or smeared | First clarify arrangement roles; then try drier direction, Remove FX, stem balancing or actual EQ. |
| Clip falls ahead of/behind the beat | Solo with metronome, inspect transient placement and warp/align where needed. |
| Exact key, meter or notes are essential | Verify the audio and use MIDI/performance/editor control for the exact property. |
| A menu or limit differs from this file | Read the selected surface and current official help. Continue the composition with the capability actually available. |
| Generation is blocked | Review the specific error and legitimate content/permission options; do not invent a filter bypass. |

The old file's causal claims about diffusion blur, attention desynchronization, enlarged context windows, fixed emotional-key mappings and native four-track generation were not established by the cited operational sources. They have been removed. Descriptions of an observed sound problem remain useful without a fabricated account of Suno's internals. Vendor names for v5 architecture describe its claims, not a published implementation specification. [Introducing v5](https://help.suno.com/en/articles/8105153), September 25, 2025.

## 12. A complete compact example

Authored illustration of Orpheus practice; not a newly audio-tested result.

**Title**
```text
The Last Light in the Laundromat
```

**Style**
```text
Nocturnal soul-pop, intimate alto, brushed drums, Rhodes, round bass, dry close vocal, bittersweet lift
<SONG_DETAILS>
```

**Lyrics**
```text
<SONG_DETAILS>
[MOOD: weary tenderness → small defiance]
[VOCALS: intimate alto; restrained verse, open chorus]
[INSTRUMENTATION: Rhodes lead, round bass, brushed drums]
[TEMPO: relaxed 78 BPM, gentle backbeat]
[HARMONY: A minor verses; C-major color in chorus]
[ARRANGEMENT: sparse opening; widen chorus; strip bridge]
{Warm room, close vocal, restrained reverb}
</SONG_DETAILS>

[Intro]
[Rhodes: descending three-note answer]

[Verse 1]
The dryer takes my final dime
Your shirt goes round one final time
I watch the window gather rain
And learn your silence by its name

[Pre-Chorus]
[Brushes enter; bass rises]
The morning bus is running late
I fold the things that couldn't wait

[Chorus]
<Crescendo>
Leave the last light on for me
I'm not who I used to be
Let the whole town fall asleep
There's a little spark I get to keep
(I get to keep)

[Verse 2]
The coffee's cold, the change is gone
I put my own old jacket on
Your number fades beneath my thumb
The street can hear me start to hum

[Bridge]
[Drums out; Rhodes and voice]
I thought the dark was all you left
But I can see my own next step

[Final Chorus]
[Wider harmony; keep lead intimate]
Leave the last light on for me
I'm not who I used to be
Let the whole town fall asleep
There's a little spark I get to keep
(I get to keep)

[Outro]
[Return three-note motif; resolve softly]
<Diminuendo>
[End]
```

**Outside the fields:** Custom mode; Instrumental off. If a drier sound is important, try Exclude for excessive reverb. Audition whether the chorus lifts without becoming a different singer; change one meaningful variable if it misses. Tempo/key directions express intent.

## 13. Maintenance and provenance

Original inputs: the supplied Orpheus persona, Suno Music Prompt Creation, and the December 2025 knowledge base. The persona filename says T4 v1.1 while its internal heading says T4 v2; preserve both labels without deciding which the author intended. Original files were preserved before this edit.

**2026-09-07 update:** retained Orpheus's owner-validated prompt canon; corrected input-limit framing and generation-duration errors; repaired broken tag examples and the misleading bass pronunciation; added v5.5, personalization, Studio 2.0, new editing/MIDI/effects, expanded stems, current upload limits and September download/rights changes. Removed unsupported implementation stories, deterministic claims, and a Udio citation previously used for Suno Extend.

**Known boundaries:** no logged-in feature/field-counter check, generated-audio listening trial, or account-specific rights determination. Exact v5.5 Duration bounds, Add Instrumentals input mechanics, conflicting Stem Cover/Recreate lineage, and old-Free-song licensing remain explicitly bounded. Public source conflicts are recorded where relevant.

For a later revision, check current models/pricing, release notes, dated help articles and effective Terms first. Update changed facts and affected workflows; keep successful creative methods unless experience or the owner calls for a change. A frozen knowledge file is dated guidance. Recheck volatile facts when a task depends on them.
