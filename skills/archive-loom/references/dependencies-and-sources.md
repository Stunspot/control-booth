# Optional tools and source boundaries

Archive Loom's local vault, text import, packet validation, versioned notes, search and explorer use Python's standard library. Acquisition and media processing use separately installed optional tools. This package redistributes no yt-dlp executable, Python runtime, ffmpeg binary, Whisper implementation or speech-model weights. Run `doctor` in the actual chosen runtime; tool presence and working acquisition are separate observations.

## yt-dlp package choice

Upstream identifies its repository and PyPI source/wheel code as Unlicense; bundled standalone executables have additional licenses, notably GPLv3+. Mutagen is a GPLv2+ optional metadata/thumbnail component. Use plain `yt-dlp` with deliberately selected dependencies; avoid the `default` and `pin` extras when omitting Mutagen. This supports the current design's downloading without choosing thumbnail embedding. [Licensing and dependency declarations](https://github.com/yt-dlp/yt-dlp#licensing), [package dependency groups](https://github.com/yt-dlp/yt-dlp/blob/master/pyproject.toml).

An optional environment setup, when the user asks to enable downloads, is:

```text
python -m pip install --require-hashes --only-binary=:all: -r requirements-media.txt
```

The file pins the complete Python dependency closure and verifies artifact hashes. It requires wheels; a platform without compatible wheels fails visibly rather than building code. Install in the interpreter used for `loom.py`, preferably a fresh environment selected for the task. Check existing dependencies before installing. The command is a dependency choice, not a guarantee that a previously populated environment contains no GPL packages. Check the actual resolved environment if packaging or redistribution becomes a separate task.

Full YouTube support needs `yt-dlp-ejs` plus a supported JavaScript runtime. The Archive Loom launcher discovers Deno first, then Node. Upstream supports additional runtimes, but those are not wired into this launcher. Runtime version requirements still apply. Configure only what the actual source needs and re-run `doctor`. ffmpeg/ffprobe are used for merged formats and media transformations. [Upstream requirements](https://github.com/yt-dlp/yt-dlp#dependencies), [JavaScript support](https://github.com/yt-dlp/yt-dlp/wiki/EJS).

## Match support claims to the actual source

| Source family | Supported upstream route to attempt | Bound the claim |
|---|---|---|
| YouTube | Individual videos and upstream collection/tab extractors | Runtime/JS requirements, source access and caption availability can differ per item |
| Vimeo | Videos, users, channels, groups and albums | Account/privacy restrictions and extractor behavior apply to the specific URL |
| PeerTube | Video and playlist/collection extraction on recognized instances | Do not claim every federated host works; matching and instance behavior matter |
| Internet Archive | `archive.org` audio/video items | An item is not automatically an arbitrary searchable collection or complete website archive |
| Direct media and RSS | Generic extractor handles suitable media and feed entries | Generic extraction covers supported structures, not every page or feed |

These are upstream capability boundaries, not live-qualified Archive Loom success claims. Record the actual extractor, item outcome and observed failure for each attempted collection. Upstream explicitly notes that listed extractors can break as sites change. [Supported extractor list](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md), [PeerTube extractor](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/extractor/peertube.py), [generic extractor including RSS](https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/extractor/generic.py).

## ffmpeg, speech and host vision

ffmpeg and ffprobe are external executables. ffmpeg's licensing depends on how a binary was configured, with optional components changing the applicable terms. Use an existing suitable installation or a specifically selected installation route; bundling any binary is a separate distribution decision. [FFmpeg legal documentation](https://www.ffmpeg.org/legal.html).

The optional local transcription path uses OpenAI Whisper and a locally available model. Whisper requires ffmpeg; its code and model weights are published under the MIT license. Installing the software and downloading a model are separate from actually transcribing a source. The host performs visual interpretation of extracted frames using its available image tools; the Python engine does not supply a vision model. [Official Whisper repository](https://github.com/openai/whisper).

Source references checked during construction on 2026-09-13. Read current official requirements when changing dependency choices or diagnosing a source-specific compatibility failure. Licensing of a download tool does not itself grant rights to every recording acquired with it.

## Decoder safety before a capture

Version 0.6.3 checks optional native HTTP decoders before returning a downloader command. Install `requirements-media.txt` in the interpreter used for Archive Loom; it requires Brotli 1.2.1 or newer. An existing `brotlicffi` binding must be 1.2.1.0 or newer. A detected older or unidentified binding stops acquisition; recreate a separate media environment rather than forcing the request through it. A curl-cffi package can embed an old decoder even when its Python package is current. If the check reports that condition, use a media environment without curl-cffi until that native dependency is fixed.

The launcher selects Deno first, then checks the actual Node executable before selecting it. Node must expose the Brotli fix marker; Node 24.22.1 is a supported fixed release. Updating Python packages does not update Node. Run `doctor` after correcting the environment: `runtime_safety.safe` must be true before capture. A failed check needs no vault reset. Import supplied files, watch saved media and work with existing notes while the optional capture environment is repaired.
