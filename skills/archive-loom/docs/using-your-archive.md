# Work with a growing archive

Begin with the result you want: a preserved collection, a connected reading, an answer to a question, or something you can apply. Name the destination vault and give the AI the link or files. Archive Loom uses that purpose to choose what to retain and how much interpretation to do.

## Archive a channel or playlist

For a collection you want to understand through its words:

> Use Archive Loom. Capture the English transcripts from this whole channel into my Research vault, make complete Yammerknits, connect the recurring ideas, and open the explorer. Report items without usable transcripts.

For demonstrations where the images matter:

> Archive this playlist in my Workshop vault. Keep full video and English transcripts. Knit the explanations, and inspect the relevant visuals when deriving procedures.

The AI checks the tools available in its active Python environment, records a capture plan, and processes the collection in resumable batches. A whole-channel request continues through the enumerated queue; the first batch is a checkpoint. The final account should state the URL and scope examined, successful sources, missing items or captions, and the interpretation completed.

A channel URL can resolve to a particular tab or subset exposed by the site. The plan records what was actually enumerated. For an exact collection, a specific playlist or tab URL makes your intent clearer.

Archive Loom has no background watcher. A plan can be resumed in a later session, and your AI can rerun collection work when you ask. Scheduled monitoring would need a separately configured host automation.

## Choose what to keep

| Retain | Choose it when | What remains available |
|---|---|---|
| Captions | You need searchable words and source-backed reading | Available captions and source metadata; no recording for later playback, frame extraction, or local transcription |
| Audio | You need listening or local transcription, without the pictures | The audio-format download available for the source, plus available captions |
| Video | Demonstrations, diagrams, gestures, or preservation matter | The recording plus available captions; separate frame and clip selections can be made later |

Full video generally needs more storage and transfer time. Optional media tools are described in [setup](getting-started.md#enable-downloads-or-media-work). If only captions were retained and they are absent, the AI must acquire suitable audio or video before local transcription is possible.

For a short first visit to an unfamiliar source, give an explicit limit: “Try the first five entries.” For the whole collection, say “all” or “the whole channel.” Download-only work can end with the usable files; knitting adds a model reading of those files.

YouTube, Vimeo, recognized PeerTube instances, Internet Archive media items, and suitable direct-media/RSS sources use their available upstream routes. Access restrictions, removed items, and site changes can produce per-item gaps. [Troubleshooting](troubleshooting.md#website-capture-is-unavailable) explains the next useful check.

## Connect sources to your own thinking

Supply the particular personal notes you want included:

> Import these project notes as my contributions, then connect this new playlist to them. Keep my wording identifiable and explain each useful bridge or disagreement.

A full Yammerknit interprets each source. Cross-source weaving then explains why ideas connect, with passages supporting that relationship. “These ideas appeared together” and “this source supports that claim” mean different things; ask for the relationship the evidence warrants.

Use annotations for comments you want to keep attached to an idea, source, or relationship:

> Add my annotation to this relationship: “This analogy helps with triage, but it does not establish the same response-time target.” Keep that wording exactly.

Annotations remain owner contributions when interpretation is refreshed. See [vault care](vault-care.md) before editing generated files or importing a corrected source.

## Build a question the archive can answer

A useful question names the decision and what evidence would resolve it:

> Create a living question: What would reduce delays in our handoff process? Assess coverage for the causes, options, trade-offs, and measured outcomes. Identify which requirements remain missing or unreviewed.

A **living question** is a saved question with explicit requirements and an assessment of the current evidence. Coverage can be supported, partial, missing, or unreviewed. “Supported” means the selected material covers that requirement; its explanation should still expose the quality and limits of the evidence.

When the decision changes, ask the AI to revise the question's requirements and reassess them. Changing a source or dependent interpretation can mark the existing assessment for review. An empty region in a graph never defines the requirements on your behalf.

## Make comparisons, learning paths, and procedures

Give the purpose and audience so the AI can choose a useful form:

> Compare these two explanations for a colleague who must choose an approach. Include their assumptions, disagreements, evidence, and conditions where the conclusion changes.

> Make a learning path for a newcomer. Put prerequisites first, explain why each step belongs, and give a small practice task with a check on understanding.

> Derive a procedure from these demonstrations. Attach the supporting passages and clips, and distinguish observed steps from your suggested improvements.

The saved output keeps references to its sources and concepts. The AI must read enough of that material to do the requested work; search hits and graph links are starting points. After saving new work, ask it to refresh the explorer so your view includes it.

## Use the recording as evidence

To inspect a diagram or gesture, name the moment or its cue:

> At the passage where the speaker explains the wiring diagram, inspect the actual frame. Explain what is visible and connect it to the spoken instructions.

To preserve an action over time:

> Extract a clip covering the full adjustment, including the setup and the result. Keep its source and time range with the procedure.

Frame and clip extraction preserves the original recording and creates a separate source-linked selection. Your AI needs an available visual tool to inspect what the images show. A still frame may omit the motion or transition that makes a procedure understandable; use the relevant clip when that context matters.

## Continue an interrupted session

> Continue Archive Loom in this vault. Inspect the existing capture plans and pending interpretation. Resume the requested collection, preserve completed work, and finish by reporting the remaining gaps.

The plan, imported sources, and committed work live in the vault, so the next session can inspect their actual state. An interrupted capture lock has a supported recovery path; see [collection recovery](troubleshooting.md#a-collection-stopped-partway-through). Use [explorer selections](explorer.md) to carry a smaller line of inquiry into the next task.
