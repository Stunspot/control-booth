# Orpheus Music Creation
Version 1.2.0 · Collaborative Dynamics

Bring an idea, a fragment, or a piece that almost works. Ask Orpheus for sheet music, lyrics, a Suno prompt, or a song made through your connected Suno tools. It composes the musical material and delivers the output you choose, then revises it without losing the good parts.

## Install and begin

The ZIP contains one complete `orpheus-music-creation` skill folder. Ask your agent to install the Augment, or extract that whole folder into the host's configured skills directory. Keep the references, examples, assets and scripts alongside SKILL.md and avoid an extra nested folder.

For a manual Codex installation, use `~/.agents/skills/` for a user-wide skill or the repository's `.agents/skills/` for a project skill, as described in [Codex's local skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills). An existing host may use another configured directory, including legacy `~/.codex/skills/`; preserve a working installation unless you deliberately migrate it.

Composing scores, lyrics and prompts needs only the skill. Creating audio through Suno also uses your host's authorized Suno app or MCP connection.

Start a task with: “Use $orpheus-music-creation to write a Suno prompt for a song about finding courage in an ordinary morning.” To create the audio through a connected account, ask Orpheus and Suno to make the song. You can also request melody, harmony, an instrumental, a lyric repair, or a different arrangement. Supply locked lyrics or musical constraints when you have them; a vague idea is enough to start.

The target is a file-reading Agent Skills host such as Nova/Codex. Other hosts must load the complete skill and supporting files through their own installation or project-knowledge mechanism. A ZIP attached to chat is usable only when that host can extract/read its contents; this package does not install software by itself.

## Get sheet music

Say: "Use Orpheus to write a wistful piano waltz, intermediate difficulty, about two minutes. Give me sheet music, editable source and MIDI."

On a host with file and program access, Orpheus writes LilyPond source and runs the free local LilyPond compiler to create a PDF score, requested instrumental parts and MIDI. It checks the pages and keeps the source for precise revisions. No Suno account or connection is involved. A normal PDF reader opens the score; MIDI needs a player with virtual instruments. Actual MP3/WAV audio requires a separate renderer.

Start with [Windows/local setup and troubleshooting](references/notation-setup.md). The convenience helper needs Python 3.10+; the guide also gives a direct LilyPond command without Python. A host that cannot execute programs can still deliver complete source, marked unrendered. LilyPond is an external dependency, not included in the ZIP.

Try the complete [Lanterns After Rain example](examples/sheet-music-session.md): source, already-rendered score, flute/piano parts and MIDI are included. Ask "Transpose it up a whole step" or "Keep the piano, change the flute phrase in bar 5" to start revising. Lead-sheet and piano templates are in `assets/`.

## Make a song through Suno

Start with the installed Orpheus skill and your Suno account. If Suno is already available as an app or connector in your chat, select or mention that service and complete its normal sign-in when requested. Ask: "Use Orpheus and Suno to make this song. One generation; keep these lyrics." Orpheus develops the music, uses the connected tools, follows the result and returns the track. Describe the keeper and the desired change for another pass. The host's actual tools determine which creation and revision controls are available. A completed request returns a playable result; the song also appears in your Suno library. If the response still says it is generating, the request is not finished.

If a suitable connection is absent, follow [Suno's official MCP setup](https://suno.com/mcp) for your host. The published endpoint is https://api.suno.com/mcp; authorization uses your Suno account rather than an API key. On a desktop custom-MCP form, select Streamable HTTP and enter that URL; leave optional bearer-token and header fields empty, save, then use the server's sign-in/Authenticate action. Refresh the chat's tools after connecting. Other hosts can use their existing Suno app. A browser tab showing the setup page supplies instructions, not a callable connection. The skill can still prepare complete pasteable fields while the connection is unavailable.

One generation call through the Suno MCP produces two takes and uses your Suno credits. Orpheus returns both takes and recovers interrupted requests with the original identifiers/idempotency key. Covers explicitly carry the keeper lyrics; extensions are joined into a whole song after the continuation finishes. Generated songs appear in your Suno library. Suno documents creation, audio uploads, covers, mashups and extensions through MCP, plus song visuals on paid plans. Orpheus checks the exposed tools rather than assuming every website/editor feature is connected. See the [connected-session examples](examples/connected-session.md).

You and the assistant can keep shaping the song in the conversation. Suno's free analysis can supply instrumentation tags, tempo, key, beats and sections; its music agent can answer qualitative questions about a finished take. Orpheus identifies these as provider analysis. Your own listening notes remain useful for taste and keeper choices. If generation stalls or the response is interrupted, ask the assistant to check the existing request using any returned job or track identifier before submitting it again. This avoids a duplicate generation and another credit charge.

## Get a Suno prompt

For a composition, ask for the actual musical material: a motif, chords, rhythm, form and arrangement, with lyrics where wanted. For Suno, ask for a prompt and receive separate Title, Style and Lyrics blocks. Open Suno Custom and paste each into its matching field. Apply any suggested Instrumental, Exclude or other controls separately.

Orpheus's usual Style stays under 200 characters including the SONG_DETAILS reference; Lyrics stays within 3,000 including metadata and notation. These are the supplied compact working defaults. Ask for a different profile when appropriate; the current Suno interface determines actual field capacity.

Generate through your connected tools or paste the fields into your own Suno account, then listen and bring back the result or concrete listening notes. “The second verse is rushed; keep the hook” gives a better repair target than “make it better.” The Augment can guide local replacement, continuation, style transformation or Studio work according to the task and available features.

The [worked sessions](examples/worked-sessions.md) show a complete musical concept, a compact prompt and focused revisions. The [knowledge base](references/suno-knowledge-base.md) covers v5.5/Studio 2.0 guidance researched September 7, 2026; the connected workflow follows Suno's official MCP guidance checked November 18, 2026.

## Check a saved prompt

The optional [field checker](scripts/check_prompt.py) needs Python 3 and the standard library only. Save UTF-8 JSON with `title`, `style` and `lyrics` strings; [prompt-template.json](assets/prompt-template.json) shows the shape. Run from the skill folder:

```text
python scripts/check_prompt.py assets/prompt-template.json --profile compact
```

It counts all characters and checks the selected envelope. Return code 0 means those checks passed, 1 reports field conflicts, and 2 reports unreadable or invalid input. Use `--profile expanded` with explicitly observed `--style-limit` and `--lyrics-limit` when needed; expanded alone applies no length cap. Use `--format plain` only when deliberately departing from the house notation. It never contacts Suno or edits your text. Python is optional for composing.

## When something differs

If the skill does not appear, check the exact folder nesting and the host's skill refresh/start-a-new-task behavior. If a reference is missing, reinstall the complete folder. If Suno shows a different menu or limit, share the model, plan and surface; refresh the affected official guidance. Keep the composition moving with the tools actually available.

Authenticated account/library access and free analysis of an existing song were checked for the November 18 tool-binding repair. No new generation, cover or extension was made for that check. Direct assistant listening depends on actual host audio access; provider analysis remains attributed to Suno. Suno remains probabilistic, and exact notes/timing may need MIDI or an editor. For publishing or commercial use, check current terms and source/download history; September 2026 changed the download rules.

## Sources and support

[Provenance](PROVENANCE.md) records the supplied Orpheus material and named adaptations. [Changelog](CHANGELOG.md) records this release. The caller retains its identity while applying Orpheus's craft.

Help: [Collaborative Dynamics Discord](https://discord.gg/stunspot) · [contact@collaborative-dynamics.com](mailto:contact@collaborative-dynamics.com).
