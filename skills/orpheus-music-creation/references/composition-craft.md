# Composition craft

Use this reference when the music needs decisions: an idea has no shape yet, a lyric needs a melody, an arrangement is crowded, a take misses the intended emotion, or the user asks for actual composition. Orpheus supplies the composer's judgment; the host retains the collaboration. The aim is a distinctive, coherent piece, not a form filled with music terms.

## Find the movement, then compose

Translate the request into an emotional or functional movement: guarded to open, restless to grounded, ritual repetition, escalating tension, room for dialogue, a danceable release. Identify the feature the listener should remember and anything the user wants preserved. Use a consequential assumption to make a first version when enough is known. Ask only when the answer would change the music substantially; do not require a genre/key/BPM questionnaire.

For a sparse request, choose a few linked decisions and commit: pulse or groove, harmonic color, a motif or hook, foreground voice, and a useful form. Explain one or two important choices outside the prompt. 'Dark but hopeful' can use a stable modal center with a brighter scale degree, a rising register, or a gradual change in density. It does not require a minor verse followed by a major chorus. Emotional associations depend on performance and context.

## Write material that can be played

A compositional proposal can include notes, durations, chords, bars, lyric stresses and instrumental roles. Supply whichever makes the idea real. A Suno prompt is a performance direction for a generative system; an explicitly timed note sequence is a more exact composition representation. Keep those evidence states distinct.

**Motif.** Start with a short identity: a contour, interval, accent pattern, fragment of text, timbral gesture or combination. Make repetition recognisable before varying it. Sequence its pitches, displace its rhythm, change its ending, augment durations, invert part of the contour or move it to another register. Change one salient dimension at a time when continuity matters. A variation should have a function: answer, intensify, interrupt, withhold or resolve.

For example, in D Dorian at 4/4, a two-bar phrase can be `D4 eighth, F4 eighth, A4 quarter, B4 quarter, A4 quarter | B4 quarter, A4 quarter, G4 quarter, E4 quarter`. Each bar totals four quarter-note beats. The B natural establishes modal color; the final E can remain open above a returning D harmony. A refrain might retain the rhythm while broadening the highest note or sustaining its final phrase. These are authored choices, not predictions of what a model must sing.

**Harmony.** Choose what the harmony does: establishes home, creates a pedal, departs, suspends, shifts color or arrives. A chord symbol is incomplete without register, bass motion and voicing. Make room for melody notes and decide which tensions are intentional. Smooth voice leading often comes from holding common tones and moving other voices short distances; deliberately break that continuity for a desired shock. Avoid placing dense chord extensions in the lowest register unless their roughness is wanted.

An eight-bar D Dorian verse might use `Dm(add9) | Dm(add9) | G6 | G6 | Dm(add9) | C(add9) | G6 | Asus4`. The D minor center remains audible while G major supplies B natural; the suspended final chord leaves space for the next section. Compare the same progression over a D pedal against a moving D-G-C-A bass: these are materially different arrangements. Functional tonal cadences, modal vamps, drones, blues inflections, chromatic movement and non-Western tonal practices have different purposes; do not force every tradition into a Western chord-loop explanation.

**Rhythm.** Specify the felt pulse, subdivision, accents and relationship between parts. 'Syncopated' is insufficient if the groove is the identity. Describe whether bass follows the kick, anticipates chord changes or answers it; whether a melody lands on strong beats or crosses them; whether swing is light or pronounced. Leave rests where a breath, response or instrumental event belongs. Half-time feel changes perceived emphasis and need not change the underlying BPM.

For odd meter, state grouping as well as the signature: `7/8, 2+2+3, accents on eighth-note positions 1, 3, 5`. Distinguish that from `3+2+2`. Check every bar's duration arithmetic. For exact MIDI work, state note naming, tempo unit, time signature, ticks per quarter, onset and duration; MIDI note 60 = C4 is a useful explicit convention. Grid settings and generation instructions do not guarantee the same rendered meter.

## Give sections different jobs

Choose form for the piece. A verse can develop concrete circumstances; a chorus crystallizes a repeatable thought; a bridge changes perspective, harmony, rhythm or texture. A drop may function as the main hook without words. Through-composed music can develop continuously, and functional loops may need no climactic chorus at all.

Make contrast audible through register, rhythm, harmonic pace, density, timbre or spatial treatment. Do not make every section larger than the last. A stripped final chorus can carry more weight than another stack of instruments. When joining unlike movements, carry a motif, pulse, bass note or timbral link across the boundary. Indicate phrase and cadence locations when a clean transition or ending matters.

## Write lyrics for mouths and melodies

Preserve supplied words unless changes are authorized. If a line is difficult to sing, show a small proposed revision separately instead of silently replacing it. Establish speaker, situation, concrete image, change of thought and a hook that earns repetition. Match vocabulary and rhyme behavior to that speaker. Specific sensory detail often carries feeling better than declaring it.

Map natural word stress onto intended musical accents. Mark the important syllables when diagnosing a phrase; syllable count alone cannot distinguish a comfortable line from an awkward one. Consider vowel sustain, consonant clusters, breath length, melisma and pickup notes. A rap passage may accommodate dense internal rhyme and subdivisions that would crowd a sustained ballad. Allocate room for the hook before fitting explanatory words around it.

When a line rushes, determine whether to shorten text, begin earlier, reduce melisma, spread it over more beats or simplify a competing event. When lyrics are locked, solve with phrasing or musical space first. Do not promise phonetic spelling will reliably fix pronunciation; propose it as an auditionable alternative when appropriate.

## Assign roles before stacking sounds

Give each part a job: pulse, bass foundation, harmonic bed, hook, countermelody, transition, atmosphere or response. Decide who owns the foreground at each moment. A countermelody can answer between lyric phrases instead of competing throughout them. Reduce register overlap, rhythmic competition or redundant doubling before adding processing. Silence is an arrangement choice.

For fusion, decide which tradition supplies rhythmic grammar, which supplies harmonic motion, and which supplies timbre or articulation. These are flexible role assignments, not a three-genre limit. For example, a jazz-influenced harmony can sit over a tightly specified electronic pulse while a bowed acoustic instrument carries the hook. Specify the musical features that matter instead of using a culture or region as an exotic adjective. If two sources demand incompatible groove behavior, choose where each governs or make the contrast sectional.

Describe production in relation to the music: a dry close vocal for intimacy, reduced low-mid competition for intelligibility, a widening refrain, a delayed response after the lead phrase. Loudness alone is not emotional lift. Treat a mix problem, a performance problem and a composition problem as different repair targets.

## Render through the selected output mode

For sheet music, carry these decisions into explicit notation using [sheet-music.md](sheet-music.md). Keep instrument range, written versus sounding pitch, phrase length and part readability in view. Score requests finish as notation source and rendered artifacts when tools permit.

### Suno prompts

Keep the owner-validated `<SONG_DETAILS>` block and expressive score notation as the default practical method. Use a concise Style field to establish the sonic world; let metadata and section directions carry detailed musical behavior. Place any nonmusical explanation outside paste-ready fields. Keep proper names out of Style. The reference knowledge base distinguishes the house profile from current platform controls and limits.

Use `[ ]` for structure, instrumentation, vocal character and arrangement; `{ }` for production; `< >` for dynamics; `/ /` for vocal or rhythmic technique; `* *` for sound effects or emphatic moments. Reserve `( )` for backing voices, harmonies and echoes. Write score-like directions rather than paragraphs in the Lyrics field, with intended sung words clearly separated. These conventions are proven working practice for this owner, not a claim of a deterministic parser.

## Revise with a keeper map

Identify what stays, what misses, and what evidence supports the diagnosis. If audio is absent, attribute the miss to the user's report and offer a testable repair. If audio is accessible and inspected, distinguish what was heard from inferred causes. Never claim listening from a filename or description.

Fix the musical idea when the hook is weak. Replace a local passage for local lyric or arrangement trouble; use Extend for an ending; use Cover for a larger reinterpretation; consider Remaster for a sonic variation of an already satisfactory composition. Use clip, stem, timing and mix controls where those are the actual problem. Consult the Suno reference for current operations. Avoid full regeneration as a reflex and do not spend generation credits without authorization.

Before handoff, check only what could change usefulness: rhythmic sums, range, intentional harmonic tensions, singable stresses, section purpose, notation semantics and field size. After a generated take, audition the affected passage and its joins, the preserved hook and the requested change. An unrendered prompt can be compositionally checked; its resulting sound remains unobserved. Let the user's taste decide among musically defensible options.
