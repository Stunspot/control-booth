# Worked sessions

These are authored examples, not reports of generated or auditioned Suno audio. Adapt the musical reasoning rather than reproducing the examples as a compulsory formula. Each Style uses the compact house profile, including its `<SONG_DETAILS>` cue; each Lyrics field begins with its detail block. Counts apply to the contents of each fenced field, excluding fences and surrounding labels.

## 1. Sparse intent: quiet determination after a hard night

**User:** 'Something quiet but determined, like getting through a bad night without making a grand speech about it.'

**Working interpretation:** Small physical actions carry the emotion. D Dorian supplies a minor center with a brighter sixth; 96 quarter-note BPM and a steady 4/4 pulse suggest forward motion. Keep the lead close and unforced. The refrain opens the register slightly and adds a restrained harmony rather than a heroic drum explosion.

**Playable seed:** Using middle C = C4, the two-bar motif is `D4 eighth, F4 eighth, A4 quarter, B4 quarter, A4 quarter | B4 quarter, A4 quarter, G4 quarter, E4 quarter`. Bar 1 is `0.5 + 0.5 + 1 + 1 + 1 = 4` beats; bar 2 is `1 + 1 + 1 + 1 = 4`. B natural gives the Dorian color; E leaves a gentle open ending above the return to D. Use it as a piano seed and a source for vocal contour, not as a promise of identical sung notes.

**Eight-bar verse harmony:** `Dm(add9) | Dm(add9) | G6 | G6 | Dm(add9) | C(add9) | G6 | Asus4`. Each lyric line can occupy two bars. For the refrain, try `Fmaj7 | C/E | G6 | Dm(add9) | Fmaj7 | C/E | G6 | Dm(add9)`. The bass and register change lift the section without abandoning its modal world. Start with piano, bass and a small brushed pulse; let another part enter only when it earns a role.

### Title
```text
One Small Light
```

### Style
```text
Intimate chamber soul, D Dorian, 96 BPM, 4/4, close warm alto, felt piano, soft bass, brushed pulse, restrained hope
<SONG_DETAILS>
```

### Lyrics
```text
<SONG_DETAILS>
[MODE: D Dorian; B natural color]
[METER: 4/4; 96 BPM]
[VOCALS: warm alto; intimate; unforced]
[MOTIF: D-F-A-B-A; answering B-A-G-E]
[VERSE: 8 bars; Dm(add9), Dm(add9), G6, G6, Dm(add9), C(add9), G6, Asus4]
[CHORUS: 8 bars; Fmaj7, C/E, G6, Dm(add9), Fmaj7, C/E, G6, Dm(add9)]
[PHRASING: each lyric line over 2 bars; breath between lines]
{Close dry lead; warm piano; bass below vocal; restrained width}
</SONG_DETAILS>

[Intro: 2 bars; felt piano motif; sparse]

[Verse 1: low register; brushed pulse]
The street has washed its windows clean
My coat still holds the weight of rain
I turn the key; the kettle sings
The room remembers me again

[Chorus: small register lift; bass opens]
One small light is still enough
One more step across the floor
I don't have to call it dawn
I can open up the door

[Verse 2: return to intimacy]
I set the broken cup aside
The radiator ticks in time
I leave the silence where it lies
And hang my coat out on the line

[Bridge: 4 bars; piano and voice]
No trumpet from the waking town
Just both my feet upon the ground

<Crescendo: restrained>
[Final Chorus: gentle upper harmony; no belting]
One small light is still enough
One more step across the floor
I don't have to call it dawn
I can open up the door

[Outro: 2 bars; piano motif; Dm(add9)]
<Diminuendo>
[End]
```

**Next useful audition:** Does the verse sound inhabited rather than theatrical? Is the motif recognisable? Does the refrain open enough without losing restraint? If the result becomes bombastic, change the density/vocal-direction conflict first. The notes and chords above are a composition proposal; Suno's actual adherence has not been observed.

## 2. Local repair: preserve the words and the good take

**User report:** 'The verses and hook are right. In the first chorus, "I can open up the door" gets crammed into the last beat. Keep every word. Just give that line room.' No audio is supplied.

**Response:** 'Your report points to a phrasing problem. Keep the lyric; give the last line a two-bar window with an earlier entrance and a sustained final word. I have not heard the take, so this is the next repair to audition.'

**Keeper map:** Preserve verse material, hook identity, lyric words and established instrumentation. Target only the first chorus ending. In Suno's current section editor, select the smallest practical passage that includes the whole final line, its intended lead-in and the join into the next section. Use Replace Section with the following direction. This candidate assumes the selected lyric text contains only the final line; if Suno highlights additional original words, carry those words forward unchanged too. The proposed title is a take label; use it only where the interface accepts a title.

### Title
```text
One Small Light - Chorus Ending Repair
```

### Style
```text
Intimate chamber soul, D Dorian, 96 BPM, close warm alto, felt piano, brushed pulse; spacious final phrase
<SONG_DETAILS>
```

### Lyrics
```text
<SONG_DETAILS>
[TARGET: first chorus ending; 2-bar phrase]
[KEEP: original lyric words; established hook, voice character, groove]
[PHRASING: early entrance; natural stress on OPEN and DOOR; space before next section]
[VOCALS: unforced; simple syllabic delivery]
{Established close vocal and warm piano balance}
</SONG_DETAILS>

[Chorus ending: spread phrase across 2 bars; sustain DOOR; brief breath after]
I can open up the door
```

**Decision:** Audition both alternatives in context. Check the final line's intelligibility and room, then the joins and any change to vocal identity. Regeneration can change more than intended; compare before committing. If the editor cannot give the line enough space, widen the selected passage or adjust phrase timing in Studio where available. Do not rewrite locked lyrics or claim the untouched musical performance is guaranteed sample-identical. No generation, credit spending or successful repair is implied by this example.

## 3. Exact odd-meter sketch, then a Suno interpretation

**User:** 'An instrumental in 7/8, grouped 2+2+3. I want a precise little MIDI idea as well as a Suno prompt.'

**Composition:** E Dorian; quarter-note tempo = 112 BPM. Use marimba for the motif, low strings for harmonic foundation and a light percussion accent at eighth positions 1, 3 and 5. Pizzicato answers after the lead instead of doubling it continuously. A two-bar cell can repeat before its ending varies. Harmony: bar 1 Em9; bar 2 A(add9), whose C-sharp supplies Dorian color. This is one interpretation, not a general rule for odd-meter music.

**Exact MIDI event sketch, not an exported MIDI file:** MIDI note 60 = C4; 480 ticks per quarter; one eighth = 240 ticks. A 7/8 bar is 1,680 ticks. Use a 7/8 time-signature event at tick 0 and quarter-note tempo 112 BPM. Onsets below are absolute; each duration ends at the next event. A MIDI writer can represent the tempo approximately as 535,714 microseconds per quarter.

| Bar | Note events: name (MIDI number), onset, duration in ticks |
|---|---|
| 1 | E4 (64) @0 +240; G4 (67) @240 +240; A4 (69) @480 +240; B4 (71) @720 +240; D5 (74) @960 +720 |
| 2 | B4 (71) @1680 +480; A4 (69) @2160 +480; G4 (67) @2640 +240; F#4 (66) @2880 +240; E4 (64) @3120 +240 |

The first bar's durations are `240+240+240+240+720=1680`; the second's are `480+480+240+240+240=1680`. The cell ends at tick 3360. Accent velocities at onsets 0, 480, 960, 1680, 2160 and 2640 can make the grouping audible. At the nominal tempo each bar lasts 1.875 seconds. This specifies note timing; marimba articulation and dynamics remain performance choices.

### Title
```text
Seven Steps Through Glass
```

### Style
```text
Instrumental chamber electronica, E Dorian, 112 BPM, 7/8 grouped 2+2+3, marimba motif, pizzicato replies, low strings, dry percussion
<SONG_DETAILS>
```

### Lyrics
```text
<SONG_DETAILS>
[INSTRUMENTAL ONLY]
[MODE: E Dorian; C-sharp color]
[METER: 7/8; 2+2+3; quarter-note tempo 112 BPM]
[ACCENTS: eighth positions 1, 3, 5]
[HARMONY: Em9, A(add9); 2-bar cell]
[MOTIF: E-G-A-B-D; answering B-A-G-F#-E]
[ROLES: marimba lead; low strings foundation; pizzicato responses; dry percussion pulse]
{Clear attacks; restrained reverb; uncluttered middle register}
</SONG_DETAILS>

[Intro: 2 bars; marimba cell alone]
[Section A: 8 bars; light percussion; low strings enter]
/Uneven meter; steady eighth-note flow/
[Section B: 8 bars; motif shifted up an octave; pizzicato answers]
[Break: 2 bars; low E pedal; percussion rests]
<Crescendo: measured>
[Return: 8 bars; original motif register; fuller low strings]
[Outro: 2 bars; marimba answer resolves to E]
[End: clean final attack; natural decay]
```

**Two different deliverables:** The event sketch specifies exact meter and note durations. The Suno prompt requests their musical character; it does not guarantee the generated audio will stay in 7/8 or reproduce the notes. Use the Instrumental control where available. Count or inspect the rendered accents before calling it successful. A Studio meter grid by itself is not proof that generated audio follows that meter; use MIDI editing for the exact sequence if needed. This example supplies no newly created MIDI or audio file.

## Sheet-music output

For a complete composition delivered as source, PDF score/parts and MIDI, use [Lanterns After Rain](sheet-music-session.md). This is the separate sheet-music mode added in 1.1.0; the earlier MIDI sketch remains an explanatory sketch.
