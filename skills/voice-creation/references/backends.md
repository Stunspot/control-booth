# Choose location and cost first, then voice capability

These are useful starting routes, not required models. First identify where the
user permits synthesis and whether any additional charge is allowed. Then inspect
their actual tools and match the needed controls. Read [start here](start-here.md)
for the practical distinction between local, cloud, free allowance and paid use.

| Operating boundary | Useful starting points | Decision that still matters |
|---|---|---|
| Local, no provider usage fee | CosyVoice3 for directed references; native VoxCPM2 for original design; Qwen Base for reference-only work | Hardware, setup effort, model/runtime license and control fit |
| Local, paid tool allowed | An already-selected licensed local application through the external-tool workflow | License/account terms and whether processing really remains local |
| Cloud, no additional charge | A user's verified free allowance or included subscription entitlement | Enough quota for the chosen takes; overage disabled; data-transfer permission |
| Cloud, paid allowance | Hume Octave 1 for prose acting, ElevenLabs v3 for tags, or another suitable authorized service | Per-task budget, account access, voice rights and actual endpoint capabilities |

Do not treat a provider's advertised free plan as proof this user's API call is
free. A cloud-only user is not asking to install several local models. A local-only
user is not asking for a cloud fallback when setup is inconvenient.

## Packaged local adapters

| Helper backend | Identity route | Direction and controls | Evidence boundary |
|---|---|---|---|
| `cosyvoice3` | Authorized reference plus script | `inference_instruct2` applies instruction with reference; without direction, zero-shot uses transcript. Speed 0.5–2 and threads 1–64. Reference <=30s, >=16kHz. | See [setup and qualification](cosyvoice-setup.md); nuanced acting and identity similarity require audition. |
| `voxcpm2-native` | Original description; optional reference clone | Parenthetical identity/direction prefix; threads, guidance, inference steps and token cap. CPU-only adapter. | Original design observed; native clone unqualified after allocation failure. |
| `voxcpm2` | Original description or reference plus transcript | Description/direction prefix; guidance and inference steps | Python adapter retained but unqualified on the Windows release host after native crash. |
| `qwen3-llama` | Authorized reference | No description/direction; language, threads, context and token cap | Actual reference speech observed; cannot satisfy an acting-instruction requirement. |

Use `voice.py capabilities BACKEND` for exact adapter bounds. They are operational
limits, not theoretical model limits. Seed does not promise reproducibility
across environments. A valid WAV can have a missing ending; inspect and audition.

[CosyVoice3](https://github.com/QwenAudio/CosyVoice) documents finite examples of
emotion, speed, loudness and dialect instructions. Its reference-plus-instruction
interface is useful, but arbitrary nuanced acting is not established by that
interface. Natural-language instructions and supported control vocabulary are
not the same as unrestricted compliance. [VoxCPM2](https://github.com/OpenBMB/VoxCPM)
can originate an audible identity. [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)
has distinct Base, VoiceDesign and CustomVoice variants; don't borrow a flag from
one for another.

## Named external scaffolds

The `external` backend exports a request for a chosen tool and imports its audio;
it does not call a network API or run that tool. Direct agent connectors can be
used without these helpers. [External workflow](external-tools.md) provides
ready job examples, request payloads, receipt creation and segment repair.

**Hume Octave 1:** selected voice ID plus per-utterance `description` for prose
acting. Without a selected voice, description designs identity instead. The
scaffold pins version `1`; Octave 2 does not currently expose this same acting
control. Account/API or supported connector access is separate. See [acting
instructions](https://dev.hume.ai/docs/text-to-speech-tts/acting-instructions)
and [file synthesis](https://dev.hume.ai/reference/text-to-speech-tts/synthesize-file).

**ElevenLabs v3:** selected voice ID and audio tags such as `[whispers]` in the
submitted text. The scaffold keeps canonical script separate and requires an
explicit tag translation; it does not pretend there is a generic prose-direction
field. Generic endpoint options may not be supported by v3. See [v3 product
guidance](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech)
and [create speech](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).

## Other useful options: precise guidance, not installed adapters

**IndexTTS2.5:** separate speaker and emotion references, emotion strength, eight
emotion axes, and text-to-emotion controls. `emo_text` maps into that bounded
emotion representation, not unlimited acting. `duration_factor` changes speed,
not an exact final timestamp. The model has a custom use license and extra
dependencies. Use its [current source](https://github.com/index-tts/index-tts)
and [model instructions](https://huggingface.co/IndexTeam/IndexTTS-2.5), then the
generic external job if selected. No IndexTTS weights are included or required.

**Qwen official 1.7B CustomVoice:** useful instruction control with its fixed
speakers. It is not arbitrary reference cloning plus instruction simply because
its name contains “Custom.” VoiceDesign and Base are separate routes. The 0.6B
variant must not inherit 1.7B instruction claims from a shared Python wrapper.

**Chatterbox Turbo/Nano:** reference speech and supported paralinguistic tags are
useful. Their shared implementation ignores legacy `exaggeration`/`cfg_weight`
controls; don't offer those as working knobs. Use the selected variant's actual
[source contract](https://github.com/resemble-ai/chatterbox) and audition it.

For any other local model, hosted model, application or connector, inspect its
real interface and terms. Preserve script, identity and direction; explain
unapplied controls; take audio back through the external workflow if useful.
No universal model download or provider adoption is needed.

Maintainer: Collaborative Dynamics; version 0.3.1. Upstream interfaces checked
2026-09-12. Recheck on model/provider changes. [Source and rights notes](provenance.md)
separate product code, runtime code, weights, input rights and service terms.

## Optional VoiceStudio connection

If VoiceStudio is already running with CosyVoice3, read [the connected local workflow](voicestudio.md) to check profiles, generate a directed line and import its WAV. This route is optional; existing native and manual workflows remain usable.
