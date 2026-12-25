"""Original, bounded file craft for voice creation. No model or DSP dependencies.

Signal statistics describe integer PCM samples, not intelligibility, consent,
speaker identity, perceptual quality or destination loudness compliance.
"""
from __future__ import annotations

import array
import hashlib
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

_BLOCK_BYTES = 256 * 1024
_PCM_GUID = bytes.fromhex("0100000000001000800000aa00389b71")


def _input(path):
    result = Path(path).expanduser().resolve(strict=True)
    if not result.is_file():
        raise ValueError(f"Audio input is not a regular file: {result}")
    return result


def _output(path, sources=()):
    result = Path(path).expanduser().resolve(strict=False)
    if result.exists() or result.is_symlink():
        raise FileExistsError(f"Refusing to overwrite: {result}")
    if result in sources:
        raise ValueError("Output must differ from every source")
    result.parent.mkdir(parents=True, exist_ok=True)
    return result


def _integer(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in {low}..{high}")
    return value


def _number(value, name, low=0.0, high=86400.0):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be finite numeric seconds")
    value = float(value)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{name} must be finite and in {low}..{high}")
    return value


def _sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(_BLOCK_BYTES), b""):
            digest.update(block)
    return digest.hexdigest()


def _wav_layout(path):
    """Inspect RIFF boundaries without loading payload, including PCM extensible.

    RF64, compressed/float WAV and multiple data chunks are rejected explicitly.
    RIFF unknown chunks are skipped, never allocated at their declared size.
    """
    size = path.stat().st_size
    with path.open("rb") as stream:
        header = stream.read(12)
        if len(header) != 12 or header[:4] != b"RIFF" or header[8:] != b"WAVE":
            raise ValueError("Expected a little-endian RIFF integer-PCM WAV")
        end = struct.unpack_from("<I", header, 4)[0] + 8
        if end > size or end < 12:
            raise ValueError("Truncated or invalid RIFF size")
        fmt = None
        data = None
        while stream.tell() < end:
            raw = stream.read(8)
            if len(raw) != 8:
                raise ValueError("Truncated WAV chunk header")
            kind, length = struct.unpack("<4sI", raw)
            start = stream.tell()
            if start + length > end:
                raise ValueError("WAV chunk exceeds declared file bytes")
            if kind == b"fmt ":
                if fmt is not None or length < 16:
                    raise ValueError("Invalid or duplicate WAV format chunk")
                body = stream.read(min(length, 40))
                code, channels, rate, byte_rate, align, bits = struct.unpack_from("<HHIIHH", body)
                if code == 65534:
                    if length < 40 or struct.unpack_from("<H", body, 16)[0] < 22 or body[24:40] != _PCM_GUID:
                        raise ValueError("Only integer PCM WAVE_FORMAT_EXTENSIBLE is supported")
                    valid_bits = struct.unpack_from("<H", body, 18)[0]
                    if valid_bits not in (0, bits):
                        raise ValueError("PCM valid-bit width must equal the sample container width")
                elif code != 1:
                    raise ValueError("Only uncompressed integer PCM WAV is supported")
                _integer(channels, "channels", 1, 32)
                _integer(rate, "sample_rate", 1, 768000)
                if bits not in (8, 16, 24, 32):
                    raise ValueError("PCM width must be 8, 16, 24 or 32 bits")
                width = bits // 8
                if align != channels * width or byte_rate != rate * align:
                    raise ValueError("Inconsistent PCM block alignment or byte rate")
                fmt = {"sample_rate": rate, "channels": channels, "sample_width": width}
            elif kind == b"data":
                if data is not None:
                    raise ValueError("Multiple WAV data chunks are not supported")
                data = (start, length)
            # Some writers omit the optional final odd-byte RIFF pad.
            next_pos = start + length + (length & 1)
            if next_pos > end and start + length != end:
                raise ValueError("Invalid WAV chunk padding")
            stream.seek(min(next_pos, end))
        if fmt is None or data is None:
            raise ValueError("WAV needs format and data chunks")
        align = fmt["channels"] * fmt["sample_width"]
        if data[1] % align:
            raise ValueError("WAV data contains a partial PCM frame")
        if data[1] == 0:
            raise ValueError("WAV contains no audio frames")
        return fmt, data


def _sample_values(block, width):
    if width == 1:
        return (value - 128 for value in block)
    if width in (2, 4):
        values = array.array("h" if width == 2 else "i")
        values.frombytes(block)
        if sys.byteorder != "little":
            values.byteswap()
        return values
    return (int.from_bytes(block[i:i + 3], "little", signed=True) for i in range(0, len(block), 3))


def _data_blocks(stream, offset, length, align):
    stream.seek(offset)
    block_size = max(align, (_BLOCK_BYTES // align) * align)
    remaining = length
    while remaining:
        block = stream.read(min(block_size, remaining))
        if not block or len(block) % align:
            raise ValueError("Truncated PCM audio data")
        remaining -= len(block)
        yield block


def inspect_wav(path):
    """Stream-check integer PCM and return normalized sample statistics.

    silent means all samples equal digital zero. Quiet speech is not rejected
    by an invented amplitude threshold. clipped_samples counts sample values
    at either representable rail; this warns, not proves audible distortion.
    """
    source = _input(path)
    before = source.stat()
    fmt, (offset, length) = _wav_layout(source)
    width, channels = fmt["sample_width"], fmt["channels"]
    fullscale = 1 << (width * 8 - 1)
    peak_int = energy = count = clipped = 0
    with source.open("rb") as stream:
        for block in _data_blocks(stream, offset, length, width * channels):
            for sample in _sample_values(block, width):
                peak_int = max(peak_int, abs(sample))
                energy += sample * sample
                count += 1
                if sample in (-fullscale, fullscale - 1):
                    clipped += 1
    frames = length // (width * channels)
    duration = frames / fmt["sample_rate"]
    digest = _sha256(source)
    after = source.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ValueError("WAV changed during inspection; retry the stable file")
    if count != frames * channels or not math.isfinite(duration):
        raise ValueError("Invalid WAV frame count or duration")
    return {**fmt, "frames": frames, "duration_seconds": duration,
            "peak": peak_int / fullscale,
            "rms": math.sqrt(energy / count) / fullscale,
            "clipped_samples": clipped, "silent": peak_int == 0,
            "sha256": digest}


def split_text(text, max_chars=350):
    """Preserve every non-whitespace character in order within a hard ceiling."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    _integer(max_chars, "max_chars", 1, 100000)
    remaining = text.strip()
    chunks = []
    while len(remaining) > max_chars:
        cut = 0
        for index, char in enumerate(remaining[:max_chars]):
            if char in ".!?;:。！？；：" and (index + 1 == len(remaining) or remaining[index + 1].isspace() or char in "。！？；："):
                cut = index + 1
            elif char in "\r\n":
                cut = index + 1
        if not cut:
            for index, char in enumerate(remaining[:max_chars]):
                if char.isspace():
                    cut = index + 1
        if not cut:
            cut = max_chars
        piece = remaining[:cut].strip()
        if piece:
            chunks.append(piece)
        remaining = remaining[cut:].lstrip()
    if remaining:
        chunks.append(remaining)
    return chunks


def apply_pronunciations(text, mapping):
    """One case-sensitive literal pass, longest key first; no regex/cascade.

    A key with a word-character edge respects that edge, so 'cat' does not
    rewrite 'category'. Explicit empty replacements are permitted. The caller
    retains canonical text and discloses the changed spoken-text view.
    """
    if not isinstance(text, str) or not isinstance(mapping, dict):
        raise TypeError("Expected text string and pronunciation mapping object")
    if any(not isinstance(key, str) or not key or not isinstance(value, str) for key, value in mapping.items()):
        raise ValueError("Pronunciation keys must be nonempty strings and values must be strings")
    keys = sorted(mapping, key=lambda key: (-len(key), key))
    def word(char):
        return char.isalnum() or char == "_"
    parts = []
    index = 0
    while index < len(text):
        found = None
        for key in keys:
            end = index + len(key)
            if not text.startswith(key, index):
                continue
            if word(key[0]) and index and word(text[index - 1]):
                continue
            if word(key[-1]) and end < len(text) and word(text[end]):
                continue
            found = key
            break
        if found is None:
            parts.append(text[index])
            index += 1
        else:
            parts.append(mapping[found])
            index += len(found)
    return "".join(parts)


def _publish_new(temp_path, destination):
    """No-clobber publication, including filesystems without hard-link support."""
    try:
        os.link(temp_path, destination)
        return
    except FileExistsError:
        raise
    except OSError:
        pass
    created = False
    try:
        with destination.open("xb") as target:
            created = True
            with temp_path.open("rb") as source:
                shutil.copyfileobj(source, target, _BLOCK_BYTES)
            target.flush()
            os.fsync(target.fileno())
    except BaseException:
        if created:
            destination.unlink(missing_ok=True)
        raise


def assemble_wavs(paths, output_path, gap_ms=150):
    """Concatenate complete compatible PCM inputs in supplied order, streaming."""
    sources = [_input(path) for path in paths]
    if not sources:
        raise ValueError("Assembly requires at least one input WAV")
    gap_ms = _number(gap_ms, "gap_ms", 0, 60000)
    destination = _output(output_path, sources)
    stats = [inspect_wav(path) for path in sources]
    signature = tuple(stats[0][key] for key in ("sample_rate", "channels", "sample_width"))
    for item in stats:
        if tuple(item[key] for key in ("sample_rate", "channels", "sample_width")) != signature:
            raise ValueError("All assembly inputs must have the same PCM format")
    rate, channels, width = signature
    gap_frames = round(rate * gap_ms / 1000)
    frame_count = sum(item["frames"] for item in stats) + gap_frames * (len(sources) - 1)
    if frame_count * width * channels > 0xFFFFFFFF - 36:
        raise ValueError("Assembly exceeds classic RIFF WAV capacity; split the production")
    with tempfile.TemporaryDirectory(prefix="voice-assemble-", dir=destination.parent) as temporary:
        staged = Path(temporary) / "assembled.wav"
        with wave.open(str(staged), "wb") as target:
            target.setparams((channels, width, rate, frame_count, "NONE", "not compressed"))
            for index, (source, expected) in enumerate(zip(sources, stats)):
                fmt, (offset, length) = _wav_layout(source)
                with source.open("rb") as stream:
                    for block in _data_blocks(stream, offset, length, width * channels):
                        target.writeframesraw(block)
                if _sha256(source) != expected["sha256"]:
                    raise ValueError("Assembly source changed; no final file published")
                if index + 1 < len(sources):
                    remaining = gap_frames
                    max_frames = max(1, _BLOCK_BYTES // (width * channels))
                    zero_frame = (b"\x80" if width == 1 else b"\0" * width) * channels
                    while remaining:
                        amount = min(remaining, max_frames)
                        target.writeframesraw(zero_frame * amount)
                        remaining -= amount
        result = inspect_wav(staged)
        if result["frames"] != frame_count:
            raise ValueError("Assembled PCM frame count mismatch")
        _publish_new(staged, destination)
    return {**result, "output_path": str(destination), "gap_ms": gap_ms,
            "gap_frames": gap_frames, "inputs": [{"path": str(path), "sha256": item["sha256"], "frames": item["frames"]} for path, item in zip(sources, stats)]}


def prepare_audio(input_path, output_path, sample_rate=24000, channels=1,
                  start_seconds=None, end_seconds=None, ffmpeg="ffmpeg"):
    """Explicit trim/resample/channel conversion to PCM16; no hidden enhancement."""
    source = _input(input_path)
    destination = _output(output_path, (source,))
    _integer(sample_rate, "sample_rate", 1000, 384000)
    _integer(channels, "channels", 1, 8)
    start = 0.0 if start_seconds is None else _number(start_seconds, "start_seconds")
    end = None if end_seconds is None else _number(end_seconds, "end_seconds")
    if end is not None and end <= start:
        raise ValueError("end_seconds must be greater than start_seconds")
    executable = shutil.which(str(ffmpeg))
    if not executable:
        raise FileNotFoundError("FFmpeg was not found. Configure an existing trusted executable.")
    source_hash = _sha256(source)
    with tempfile.TemporaryDirectory(prefix="voice-prepare-", dir=destination.parent) as temporary:
        staged = Path(temporary) / "prepared.wav"
        log = Path(temporary) / "ffmpeg.log"
        args = [executable, "-nostdin", "-hide_banner", "-loglevel", "error", "-n",
                "-protocol_whitelist", "file,pipe", "-i", str(source)]
        if start_seconds is not None:
            args += ["-ss", format(start, ".9g")]
        if end is not None:
            args += ["-t", format(end - start, ".9g")]
        args += ["-vn", "-ar", str(sample_rate), "-ac", str(channels), "-c:a", "pcm_s16le", "-f", "wav", str(staged)]
        try:
            with log.open("wb") as stderr:
                result = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                        stderr=stderr, timeout=600, check=False, shell=False)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("Audio preparation timed out; no output published") from exc
        if result.returncode:
            raise RuntimeError(f"FFmpeg preparation failed (exit {result.returncode}); source preserved")
        info = inspect_wav(staged)
        if info["sample_rate"] != sample_rate or info["channels"] != channels or info["sample_width"] != 2:
            raise ValueError("FFmpeg produced a different PCM format than requested")
        if _sha256(source) != source_hash:
            raise ValueError("Preparation source changed; no final file published")
        _publish_new(staged, destination)
    return {**info, "output_path": str(destination), "source_path": str(source),
            "source_sha256": source_hash, "transform": {"sample_rate": sample_rate,
            "channels": channels, "sample_width": 2, "start_seconds": start_seconds,
            "end_seconds": end_seconds, "denoising": False, "normalization": False},
            "ffmpeg": executable}
