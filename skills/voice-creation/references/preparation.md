# Prepare text and reference audio

Preserve original material. Work on a copy or named derivative and keep the exact transcript for the selected reference excerpt. Record the source basis before conditioning on a real voice. The hash binding detects changed audio; it does not establish who spoke or whether consent is genuine.

Choose a reference with one intended speaker, intelligible speech, little competing sound and a performance compatible with the target. Listen for room echo, clipping, music, other speakers and exaggerated acting that may contaminate identity. Follow the selected model's guidance rather than treating a universal duration as law. Heavy denoising can remove useful texture; use it only to address a heard problem, with an A/B comparison. This package's preparation helper converts/resamples/crops; it does not denoise by stealth.

For supported PCM WAV, `voice.py inspect reference.wav` reports format, duration, signal level, clipping and SHA256. Other inputs can be converted using FFmpeg through `voice.py prepare input.mp3 prepared.wav --sample-rate 24000 --channels 1`. Add `--start` and `--end` only for the desired excerpt. Both times are in seconds on the original source. The original is retained; a pre-existing output is refused. Review the prepared clip and update its transcript before cloning. Conversion is not quality certification.

Maintain canonical text and a spoken view. Resolve ambiguous dates and numbers in context; do not silently reinterpret them. Job `pronunciations` is a case-sensitive literal source-to-spoken-form map, applied once longest-first without cascading. Word-character edges are respected, so `cat` does not alter `catalog`. This is not a phoneme API; choose sufficiently specific mappings and inspect the spoken view. The manifest keeps canonical and spoken text side by side.

The planner segments canonical text while preserving non-whitespace characters and order. It prefers boundaries but may split a very long token; inspect the plan, especially abbreviations, decimal numbers, quotes and dense-script languages. Apply meaning-changing edits only with appropriate authorial authority. If word substitutions make a segment exceed the engine's limit, replan or edit the segment before rendering.

Keep private references, transcripts and logs in a user-selected local directory. Model logs can include script text; do not bundle a whole job when only the final WAV was requested.
