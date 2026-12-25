# Start here: make a voice with the tools you choose

Voice Creation 0.3.1 helps your AI agent design a speaker, direct a performance,
compare takes and produce revisable speech. It is a skill, not a voice model or
subscription. You can use an existing local tool, a connected cloud service, or
one of the optional local adapters. The skill never requires one named model.

## Install the skill, not every engine

Copy the product ZIP from Additional Files to your chosen harness or Chat
project, attach or reference it in chat, and say, **Install this Augment.**
Ask the agent to keep any previous version recoverable and install the complete
`voice-creation` folder containing `SKILL.md`, scripts, references and examples
using that host's actual supported mechanism. Reload only if the host requires
it. A host that cannot install skills can still use the extracted instructions
as project reference material; that is not native skill installation.

Then say:

> Use Voice Creation. I want a warm, dryly amused narrator for this paragraph.
> Keep synthesis local and don't incur service charges. Check what I already
> have before proposing downloads. Start with a short audition.

Or:

> Use Voice Creation with my existing cloud voice tool. Check whether my current
> allowance covers two takes without an extra charge. Keep the same speaker;
> make one take reassuring and the other quietly urgent.

The agent should establish location and spending preferences, identify a usable
route, and explain any missing prerequisite before generation. You can develop
the voice brief immediately. A brief is not generated audio.

## What do you need?

| Your route | Required for generation | Not universally required |
|---|---|---|
| Existing local voice app | That app/model and permission to operate it; an export path | These Python helpers, a cloud account |
| Packaged local adapter | Python 3.10+ for helpers; that adapter's separate runtime/model | Every listed model, a paid API |
| Connected cloud voice tool | Tool/account access, network permission, available allowance or approved spend | Local model weights, GPU, these Python helpers |
| Manual cloud/local UI | Access to the chosen tool; copy the directed script and export audio | Automatic agent control |
| Planning only | An agent that can read the skill | A synthesis engine; no audio is created in this mode |

The optional Python helpers manage files locally. Their core uses the standard
library; the chosen inference engine may need a larger environment. Converting
MP3 or other formats into PCM WAV requires FFmpeg. Direct tool use can keep its
own files and voice IDs without using these helpers at all.

## Local/cloud and free/paid are two choices

Local open models can avoid per-generation provider fees but still use your
hardware, electricity, storage and setup time. A local commercial application
may require a license. A cloud free tier still sends data off your machine and
has quotas and terms. An already-paid subscription does not necessarily include
API credits. Confirm whether you mean no additional charge, no paid account, or
no recurring service at all. There is no automatic paid fallback.

Local synthesis keeps inference in the selected local runtime; it does not by
itself keep a cloud chat's script, uploaded reference or logs local. For a wholly
local workflow, the directing agent and storage must also meet that boundary.
Tell the agent what may leave your device before sharing sensitive material.

## From first take to a finished file

Start with a few sentences. Describe identity separately from delivery: “low,
textured, precise speaker” is identity; “reassure someone while holding back
irritation” is acting. Audition whether the chosen engine can express that
direction; elaborate prose is not a guarantee of elaborate acting.

Keep the chosen voice ID or authorized reference, the exact script and the
settings. Try a different passage before committing a long narration. For longer
work, render segments and replace only weak takes. Keep originals, listen through
the ending, and assemble only a complete current sequence.

With helpers, [make and revise local audio](workflow.md) or [use an external
tool and import its takes](external-tools.md). Without helpers, ask the agent
to preserve equivalent voice, script, take and provenance records in the tool's
own supported workflow. Exported audio is not permission to clone a provider's
voice elsewhere.

## Know when it worked, and where to recover

You should receive playable audio, its script, the selected voice/reference,
what controls were submitted, and any remaining review need. A valid non-silent
WAV proves a file exists, not that it says every word correctly. If the agent
cannot hear, it must leave listening to you rather than invent an audition.

For unavailable models or import errors, use [local setup and recovery](setup.md).
For quota, account or exported-audio issues, use [external-tool recovery](external-tools.md).
For pronunciation, missing endings and repair, use [quality checks](QC.md).
Your recordings, old takes and job files should remain recoverable after a failure.

## Updating from 0.1.0 and getting help

Back up the old skill and work folders, then install the complete new skill.
Existing local v1 job JSON files remain supported; no model move is required.
Because take reuse includes implementation identity, an upgrade makes old
manifest takes stale for automatic reuse. Earlier audio is not erased: finish
an old job with the retained 0.1.0 skill, or deliberately rerender under 0.3.1
into a separate output folder. Do not edit fingerprints to force reuse.

For help, share version 0.3.1, operating system, route/model, the failed action
and a short redacted error through the distribution community's support channel.
Never share API keys, private voice references or complete logs by default.
Maintainer: Collaborative Dynamics. These docs track the packaged scripts and
upstream references as checked on 2026-09-12. Recheck provider controls, quotas,
terms and platform setup before changing versions; old guidance is historical
when the interface changes. See [source and rights notes](provenance.md).

## Optional VoiceStudio connection

If VoiceStudio is already running with CosyVoice3, read [the connected local workflow](voicestudio.md) to check profiles, generate a directed line and import its WAV. This route is optional; existing native and manual workflows remain usable.
