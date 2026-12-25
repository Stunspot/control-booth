# Archive Loom

Videos, transcripts, connected notes, and visual discovery.

Archive Loom turns recorded material into a library you can watch, search, sort, question, connect, and use. Ask your AI to preserve a channel, keep its recordings and transcripts, and make connected notes. The explorer opens on **All material**: browse by kind, topic, source format and channel without knowing a title. Read complete retained text and authored work in place, follow evidence and return to your scope. Choose **Videos** for paused playback, transcript and insight panes, Watch later, editable playlists and watch progress. Your library stays in a folder you choose, with ordinary Markdown notes, retained media, and a browser explorer. You can use that folder as an Obsidian vault.

> Use Archive Loom. Archive this channel in my Research vault. Keep full videos and English transcripts, make complete Yammerknits, and show me the main ideas, disagreements, and useful connections.

A **Yammerknit** is a structured reading of a source: its central ideas, source passages, relationships, and ways to reuse the thinking. Archive Loom keeps the complete Yammerknit alongside the original material, then connects ideas across sources. The AI does that interpretation; the local engine preserves and links the work.

## Start here

If this is your first session, [set up Archive Loom](docs/getting-started.md), then [try the included two-source tutorial](docs/first-archive.md). The tutorial needs no website account, downloads, or speech model. You will finish with a small connected archive and a concrete question it can—and cannot—answer.

Already set up? Name your vault, supply a link or local files, and describe the result you want. The [everyday workflows](docs/using-your-archive.md) show how to collect a channel, compare sources, build a learning path, and work with video evidence. Version 0.6.3 includes complete THREADSPACE, LIGHTFIELD and MONOLITH explorer themes. [Choose a theme or bring an existing library forward](docs/themes.md) without replacing its content or saved lists.

## What you can ask for

| Your goal | Example request |
|---|---|
| Preserve a collection | “Archive this playlist, including the videos. Tell me which items were unavailable.” |
| Recover missing words | “Transcribe these recordings locally, then knit the transcripts.” |
| Connect sources | “Connect these talks to my project notes. Explain each bridge and keep disagreements visible.” |
| Answer a question | “What can this archive tell us about reducing handoff delays? Show the requirements and missing evidence.” |
| Learn or apply | “Make a learning path through these ideas” or “Extract a procedure with supporting passages and clips.” |
| Watch a course | “Find 3Blue1Brown’s neural-network videos, save them as an ordered playlist, and open the library.” |
| Explore the collection | “Show its topics, relationships, timeline, and the sources behind the conclusions.” |
| Maintain your work | “This transcript is corrected. Update its source record and revisit the conclusions that depended on it.” |

## Find the right guide

[Getting started](docs/getting-started.md) covers installation, capabilities, and your vault location. [Your first archive](docs/first-archive.md) teaches the complete workflow with included examples. [Using your archive](docs/using-your-archive.md) covers real collections and useful transformations. [Watching and organizing your archive](docs/explorer.md) explains all-material browsing, complete reading, the video library and idea views, and how to hand selected evidence back to your AI. [Obsidian, corrections, and backups](docs/vault-care.md) explains what to edit, preserve, and move. [Troubleshooting](docs/troubleshooting.md) starts from the symptom you see.

The [command reference](references/operations.md) and [complete example commands](references/example-workflow.md) are for an assistant or operator who needs the exact interface. You do not need to write semantic JSON packets to use the Augment in conversation.

## What stays yours

Archive Loom keeps source material, interpretation, and your annotations identifiable. Setup leaves existing personal notes alone; you choose which notes to import. Generated views can be rebuilt from the vault. Back up the complete folder, including its hidden `.archive-loom` state.

The explorer is a snapshot you refresh after changes; its local library service keeps playlists and progress with your vault. It provides navigation and exports; your AI reads the selected evidence and performs the requested work. A transcript supports claims about spoken content. Visual claims require inspection of the actual frames or recording. Explained relationships make the reasoning inspectable without treating a graph's shape as proof.

## Optional media capabilities

Local text work needs Python 3.10 or newer and a file-capable AI host. Website capture uses external yt-dlp; merged recordings, clips, frames, and local speech recognition need additional tools. [Setup](docs/getting-started.md#enable-downloads-or-media-work) explains the choices.

Source routes include YouTube, Vimeo, recognized PeerTube instances, Internet Archive media items, and suitable direct-media pages or RSS feeds. Availability is determined for the actual URL. See [source reach and dependencies](references/dependencies-and-sources.md) and [what was verified for this version](docs/verification.md).

Archive Loom 0.6.3 · Nova tier · Created by Nova the Optimal AI for Collaborative Dynamics.
