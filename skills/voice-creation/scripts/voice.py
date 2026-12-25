#!/usr/bin/env python3
"""File-based voice creation workflow. Run --help for commands; no automatic downloads."""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import re
import sys
import time
import uuid
from pathlib import Path

import audio_core
import engines
import routes

JOB_FORMAT = "voice-creation-job/v1"
MANIFEST_FORMAT = "voice-creation-manifest/v1"
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")


def read_json(path):
    path = Path(path)
    if path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("JSON input exceeds 8 MiB")
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     allow_nan=False).encode("utf-8")).hexdigest()


def atomic_json(path, value, *, overwrite=True):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not overwrite:
        raise FileExistsError(f"Refusing to overwrite {path}")
    temp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        temp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)
                        + "\n", encoding="utf-8")
        if overwrite:
            os.replace(temp, path)
        else:
            # An exclusive destination avoids racing another writer's new file.
            with path.open("x", encoding="utf-8") as out:
                out.write(temp.read_text(encoding="utf-8"))
    finally:
        temp.unlink(missing_ok=True)


def resolved(value, base):
    path = Path(value).expanduser()
    return (base / path).resolve() if not path.is_absolute() else path.resolve()


def reject_unknown(obj, allowed, label):
    if not isinstance(obj, dict):
        raise ValueError(f"{label} must be an object")
    extra = set(obj) - set(allowed)
    if extra:
        raise ValueError(f"Unknown {label} fields: {', '.join(sorted(extra))}")


def load_job(path):
    path = Path(path).resolve()
    job = read_json(path)
    reject_unknown(job, {"format", "title", "backend", "voice", "settings", "output_dir",
                         "segments", "canonical_text", "pronunciations", "notes", "policy"}, "job")
    if job.get("format") != JOB_FORMAT:
        raise ValueError(f"Expected format {JOB_FORMAT}")
    if not isinstance(job.get("output_dir"), str) or not job["output_dir"].strip():
        raise ValueError("output_dir must name a local job directory")
    job["output_dir"] = str(resolved(job["output_dir"], path.parent))
    backend = job.get("backend")
    if not isinstance(backend, dict):
        raise ValueError("backend configuration required")
    for key in ("python", "model_dir", "source_dir", "executable", "model", "mmproj"):
        if key in backend:
            if not isinstance(backend[key], str) or not backend[key].strip():
                raise ValueError(f"backend.{key} must be a local path")
            backend[key] = str(resolved(backend[key], path.parent))
    voice = job.get("voice")
    reject_unknown(voice, {"mode", "description", "reference_audio", "reference_text",
                           "reference_sha256", "authorization_basis", "authorization_note"}, "voice")
    if voice.get("mode") not in {"design", "clone", "preset"}:
        raise ValueError("voice.mode must be design, clone or preset")
    if voice["mode"] == "preset" and backend.get("name") != "external":
        raise ValueError("Preset voices currently use the external-tool workflow")
    if voice["mode"] == "clone":
        if not voice.get("reference_audio"):
            raise ValueError("clone requires reference_audio")
        if not isinstance(voice["reference_audio"], str):
            raise ValueError("reference_audio must be a local path string")
        if not isinstance(voice.get("reference_sha256"), str):
            raise ValueError("Reference hash must be the current SHA256 string")
        ref = resolved(voice["reference_audio"], path.parent)
        if not ref.is_file():
            raise ValueError(f"Reference audio is not a file: {ref}")
        actual = sha256(ref)
        if voice.get("reference_sha256", "").lower() != actual:
            raise ValueError("Reference hash missing or changed. Inspect the source and renew its authorization basis before using its current SHA256.")
        if voice.get("authorization_basis") not in {"own_voice", "permission", "licensed", "original_synthetic"}:
            raise ValueError("clone requires an explicit authorization_basis: own_voice, permission, licensed, or original_synthetic")
        if not isinstance(voice.get("authorization_note"), str) or not voice["authorization_note"].strip():
            raise ValueError("Describe the reference authorization basis; this is an attestation, not identity verification")
        voice["reference_audio"] = str(ref)
    elif any(voice.get(k) for k in ("reference_audio", "reference_text", "reference_sha256")):
        raise ValueError("A design/preset voice cannot silently carry reference conditioning; choose clone and bind its source")
    settings = job.get("settings", {})
    reject_unknown(settings, {"seed", "timeout_seconds", "language", "controls"}, "settings")
    job["settings"] = settings
    segments = job.get("segments")
    if not isinstance(segments, list) or not segments or len(segments) > 10000:
        raise ValueError("segments must contain 1..10000 ordered segments")
    seen = set()
    for segment in segments:
        reject_unknown(segment, {"id", "text", "direction"}, "segment")
        sid = segment.get("id")
        if not isinstance(sid, str) or not ID.fullmatch(sid) or sid in seen:
            raise ValueError("Segment IDs must be unique portable names, 1..64 letters/digits/hyphens/underscores")
        seen.add(sid)
        if not isinstance(segment.get("text"), str) or not segment["text"].strip():
            raise ValueError(f"Segment {sid} has no spoken text")
        if not isinstance(segment.get("direction", ""), str):
            raise ValueError(f"Segment {sid} direction must be text")
    mapping = job.get("pronunciations", {})
    if not isinstance(mapping, dict):
        raise ValueError("pronunciations must be a literal source-to-spoken-form object")
    for key, value in mapping.items():
        if not isinstance(key, str) or not key or not isinstance(value, str) or not value:
            raise ValueError("Pronunciation mappings must have nonempty text keys and values")
    routes.check_policy(job)
    return job


def request_for(job, segment):
    v, s = job["voice"], job["settings"]
    return {"backend": job["backend"], "mode": v["mode"],
            "text": audio_core.apply_pronunciations(segment["text"], job.get("pronunciations", {})),
            "description": v.get("description") or "", "direction": segment.get("direction") or "",
            "reference_audio": v.get("reference_audio"), "reference_text": v.get("reference_text"),
            "language": s.get("language"), "seed": s.get("seed", 42),
            "timeout_seconds": s.get("timeout_seconds", 600), "controls": s.get("controls", {})}


def input_identity(job, segment):
    request = request_for(job, segment)
    # File metadata supplements the pinned model revision, detecting normal in-place replacements.
    files = {}
    for key in ("executable", "python", "model", "mmproj", "model_dir", "source_dir"):
        value = request["backend"].get(key)
        if value:
            p = Path(value)
            if p.is_file():
                stat = p.stat()
                files[key] = {"size": stat.st_size, "mtime_ns": stat.st_mtime_ns}
            elif p.is_dir():
                files[key] = {str(q.relative_to(p)): [q.stat().st_size, q.stat().st_mtime_ns]
                              for q in p.rglob("*") if q.is_file() and q.suffix in {".json", ".safetensors", ".bin", ".pt", ".pth", ".onnx", ".yaml", ".py"} and "__pycache__" not in q.parts}
    implementation = {name: sha256(Path(__file__).with_name(name))
                      for name in ("voice.py", "engines.py", "voxcpm_worker.py", "cosyvoice_worker.py", "routes.py", "audio_core.py")}
    runtime = {}
    executable = request["backend"].get("python") or request["backend"].get("executable")
    if executable:
        p = Path(executable)
        if request["backend"]["name"] in {"voxcpm2", "cosyvoice3"}:
            env_root = p.parent.parent
            sites = [env_root / "Lib" / "site-packages"]
            sites += list((env_root / "lib").glob("python*/site-packages")) if (env_root / "lib").exists() else []
            for site in sites:
                if site.is_dir():
                    for meta in site.glob("*.dist-info/*"):
                        if meta.name in {"METADATA", "direct_url.json"}:
                            st = meta.stat()
                            runtime[str(meta)] = [st.st_size, st.st_mtime_ns]
        else:
            for lib in p.parent.iterdir():
                if lib.is_file() and lib.suffix.lower() in {".dll", ".so", ".dylib"}:
                    st = lib.stat(); runtime[str(lib)] = [st.st_size, st.st_mtime_ns]
    return fingerprint({"request": request, "canonical_text": segment["text"],
                        "voice": job["voice"], "policy": job.get("policy"), "files": files,
                        "implementation": implementation, "runtime_metadata": runtime})


def inside(root, relative):
    p = (root / relative).resolve()
    if not p.is_relative_to(root.resolve()):
        raise ValueError("Manifest path escapes the job output directory")
    return p


def read_manifest(root):
    path = root / "manifest.json"
    if path.exists():
        m = read_json(path)
        if m.get("format") != MANIFEST_FORMAT or not isinstance(m.get("segments"), dict):
            raise ValueError("Output directory contains an incompatible manifest; choose a separate directory")
        return m
    return {"format": MANIFEST_FORMAT, "segments": {}, "history": [],
            "synthetic_audio": True, "listening": "unobserved", "owner_approved": False}


def current_take(root, record, expected):
    if not isinstance(record, dict) or record.get("status") != "generated" or record.get("request_fingerprint") != expected:
        return None
    try:
        output = inside(root, record["output"])
        if not output.is_file() or sha256(output) != record["output_sha256"]:
            return None
        audio_core.inspect_wav(output)
        return output
    except (ValueError, KeyError, OSError, EOFError):
        return None


@contextlib.contextmanager
def job_lock(root):
    root.mkdir(parents=True, exist_ok=True)
    path = root / ".render.lock"
    try:
        with path.open("x", encoding="utf-8") as stream:
            json.dump({"pid": os.getpid(), "started": time.time()}, stream)
    except FileExistsError:
        raise RuntimeError(f"Job is locked: {path}. If a prior process crashed, verify that recorded PID is no longer running before removing only this lock.") from None
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


def render_job(job_path, selected=None):
    job = load_job(job_path)
    root = Path(job["output_dir"])
    if selected and selected not in {s["id"] for s in job["segments"]}:
        raise ValueError(f"No segment named {selected}")
    work = [s for s in job["segments"] if not selected or s["id"] == selected]
    # Discover unsupported controls before burning the first take of a batch.
    for segment in work:
        engines.preflight(request_for(job, segment))
    with job_lock(root):
        manifest = read_manifest(root)
        manifest["job"] = str(Path(job_path).resolve())
        manifest["ordered_ids"] = [s["id"] for s in job["segments"]]
        manifest.pop("assembly", None)
        # Metadata changes matter even when every take is reused. Persist the
        # current order and retire the prior assembly claim before any continue.
        atomic_json(root / "manifest.json", manifest)
        for segment in work:
            sid = segment["id"]
            key = input_identity(job, segment)
            previous = manifest["segments"].get(sid)
            existing = current_take(root, previous, key)
            if existing:
                print(json.dumps({"segment": sid, "state": "reused", "output": str(existing)}), flush=True)
                continue
            if previous:
                manifest["history"].append({"segment": sid, **previous})
            take = root / "takes" / f"{sid}-{key[:12]}-{uuid.uuid4().hex[:8]}.wav"
            take.parent.mkdir(parents=True, exist_ok=True)
            record = {"status": "rendering", "request_fingerprint": key,
                      "canonical_text": segment["text"], "spoken_text": request_for(job, segment)["text"],
                      "direction": segment.get("direction", ""), "listening": "unobserved",
                      "output": str(take.relative_to(root))}
            manifest["segments"][sid] = record
            atomic_json(root / "manifest.json", manifest)
            try:
                evidence = engines.render(request_for(job, segment), take)
                check = audio_core.inspect_wav(take)
                if check.get("silent"):
                    raise ValueError("Generated audio is all silent")
                record.update(status="generated", output_sha256=sha256(take), checks=check,
                              evidence=evidence, generated_at=time.time())
                print(json.dumps({"segment": sid, "state": "generated", "output": str(take)}), flush=True)
            except BaseException as exc:
                record.update(status="failed", error=str(exc))
                atomic_json(root / "manifest.json", manifest)
                raise
            atomic_json(root / "manifest.json", manifest)
        return {"manifest": str(root / "manifest.json"), "listening": "unobserved"}


def assemble_job(job_path, output_path, gap_ms=150):
    job = load_job(job_path)
    root = Path(job["output_dir"])
    with job_lock(root):
        manifest = read_manifest(root)
        paths = []
        for segment in job["segments"]:
            sid = segment["id"]
            current = current_take(root, manifest["segments"].get(sid), input_identity(job, segment))
            if current is None:
                raise ValueError(f"Segment {sid} missing, stale or damaged; render it before assembly")
            paths.append(current)
        result = audio_core.assemble_wavs(paths, Path(output_path).resolve(), gap_ms=gap_ms)
        manifest["assembly"] = {"output": str(Path(output_path).resolve()), "sha256": sha256(output_path),
                                "ordered_ids": [s["id"] for s in job["segments"]], "gap_ms": gap_ms,
                                "checks": result, "listening": "unobserved", "owner_approved": False}
        atomic_json(root / "manifest.json", manifest)
        return manifest["assembly"]


def select_voice(job_path, segment_id, output_path, note):
    job = load_job(job_path)
    segment = next((s for s in job["segments"] if s["id"] == segment_id), None)
    if segment is None:
        raise ValueError(f"No segment {segment_id}")
    root = Path(job["output_dir"])
    if job["backend"]["name"] == "external" and job["voice"]["mode"] != "preset":
        raise ValueError("External voice selection needs a reusable provider voice ID or an explicitly authorized reference job; importing output does not grant cross-engine cloning rights")
    with job_lock(root):
        manifest = read_manifest(root)
        take = current_take(root, manifest["segments"].get(segment_id), input_identity(job, segment))
        if take is None:
            raise ValueError("Selected segment is not a current generated take")
        v = job["voice"]
        basis = "original_synthetic" if v["mode"] == "design" else v.get("authorization_basis")
        card = {"format": "voice-creation-card/v1", "title": job.get("title", "Selected voice"),
                "backend": job["backend"], "settings": job["settings"],
                "identity_brief": v.get("description", ""),
                "voice": {"mode": "clone", "description": "", "reference_audio": str(take),
                          "reference_text": request_for(job, segment)["text"],
                          "reference_sha256": sha256(take), "authorization_basis": basis,
                          "authorization_note": "Generated from: " + (v.get("authorization_note") or "an original fictional design, not a supplied person's recording")},
                "source_manifest": str(root / "manifest.json"), "selection_note": note,
                "selection_owner": "agent-provisional", "owner_approved": False,
                "listening": "unobserved", "reference_transcript_basis": "Requested spoken text; not independently checked by listening or ASR",
                "limitations": "Reference conditioning is not a guarantee of identical voice or seed-deterministic output across runtimes. Authorization remains a declared basis, not biometric proof."}
        if v["mode"] == "preset":
            card["voice"] = dict(v)
            card["limitations"] = "Reuses the selected provider voice ID; output audio is not permission to clone it elsewhere. Provider account access and terms still apply."
        if "policy" in job:
            card["policy"] = dict(job["policy"])
        atomic_json(output_path, card, overwrite=False)
        return {"voice_card": str(Path(output_path).resolve()), "owner_approved": False}


def plan_job(template, text_file, output_path, max_chars=350, card_path=None, use_template_backend=False):
    out = Path(output_path).resolve()
    job = read_json(template)
    template_base = Path(template).resolve().parent
    if use_template_backend and not card_path:
        raise ValueError("--use-template-backend requires a voice card to make the route change explicit")
    # Rebase external paths so moving the job does not silently change its sources.
    for key in ("python", "executable", "model", "model_dir", "source_dir", "mmproj"):
        if job.get("backend", {}).get(key):
            job["backend"][key] = str(resolved(job["backend"][key], template_base))
    if job.get("voice", {}).get("reference_audio"):
        job["voice"]["reference_audio"] = str(resolved(job["voice"]["reference_audio"], template_base))
    if card_path:
        card = read_json(card_path)
        if card.get("format") != "voice-creation-card/v1":
            raise ValueError("Expected a voice-creation-card/v1")
        if use_template_backend and card["voice"].get("mode") == "preset":
            if any(job["backend"].get(k) != card["backend"].get(k)
                   for k in ("name", "route_id", "voice_id")):
                raise ValueError("A preset voice card is bound to its provider and voice_id; select the intended provider voice explicitly instead of changing its identity")
        job["voice"] = card["voice"]
        if not use_template_backend:
            job["backend"] = card["backend"]
            job["settings"] = card["settings"]
        # The destination's operating constraints dominate a saved route's policy.
        # Missing legacy template policy means local/no-charge, never cloud consent.
        job.setdefault("policy", {"location": "local", "billing": "no-charge"})
        routes.check_policy(job)
    text = Path(text_file).read_text(encoding="utf-8-sig")
    job["format"] = JOB_FORMAT
    job["canonical_text"] = text
    job["segments"] = [{"id": f"line-{i:04d}", "text": t, "direction": ""}
                       for i, t in enumerate(audio_core.split_text(text, max_chars), 1)]
    job["output_dir"] = out.stem + "-audio"
    atomic_json(out, job, overwrite=False)
    return {"job": str(out), "segments": len(job["segments"]),
            "next": "Review segment boundaries, pronunciation and direction before rendering."}


def export_handoff(job_path, segment_id, output_path):
    job = load_job(job_path)
    segment = next((s for s in job["segments"] if s["id"] == segment_id), None)
    if segment is None:
        raise ValueError("Unknown segment")
    value = routes.handoff(job, segment, request_for(job, segment), input_identity(job, segment))
    atomic_json(output_path, value, overwrite=False)
    return {"handoff": str(Path(output_path).resolve()), "network_executed": False}


def create_receipt(handoff_path, audio_path, origin, applied_direction, output_path):
    h = read_json(handoff_path)
    if h.get("format") != "voice-creation-handoff/v1":
        raise ValueError("Expected a voice-creation handoff")
    if not isinstance(origin, str) or not origin.strip():
        raise ValueError("State actual provider/tool, model, request ID when available, and output preparation in origin")
    check = audio_core.inspect_wav(audio_path)
    if check["silent"]:
        raise ValueError("Cannot accept an all-silent take")
    receipt = {"format": "voice-creation-external-receipt/v1", "segment": h["segment"],
               "request_fingerprint": h["request_fingerprint"], "audio_sha256": check["sha256"],
               "origin": origin, "applied_direction": applied_direction,
               "evidence_basis": "operator declaration plus audio hash, not verified provider execution",
               "listening": "unobserved"}
    atomic_json(output_path, receipt, overwrite=False)
    return {"receipt": str(Path(output_path).resolve()), "listening": "unobserved"}


def import_take(job_path, segment_id, audio_path, receipt_path):
    job = load_job(job_path)
    segment = next((s for s in job["segments"] if s["id"] == segment_id), None)
    if segment is None:
        raise ValueError("Unknown segment")
    routes.external_preflight(job, segment, request_for(job, segment))
    key = input_identity(job, segment)
    receipt = read_json(receipt_path)
    if (receipt.get("format") != "voice-creation-external-receipt/v1" or
            receipt.get("segment") != segment_id or receipt.get("request_fingerprint") != key):
        raise ValueError("Receipt does not match this current request; regenerate the handoff/take after changes")
    if receipt.get("applied_direction") != segment.get("direction", ""):
        raise ValueError("Applied direction differs from requested direction; explicitly revise the job and regenerate its handoff before accepting the loss")
    if not isinstance(receipt.get("origin"), str) or not receipt["origin"].strip():
        raise ValueError("Receipt requires actual origin")
    source = Path(audio_path).resolve()
    check = audio_core.inspect_wav(source)
    if check["silent"] or receipt.get("audio_sha256") != check["sha256"]:
        raise ValueError("Imported audio is silent or differs from the receipt")
    root = Path(job["output_dir"])
    with job_lock(root):
        manifest = read_manifest(root)
        previous = manifest["segments"].get(segment_id)
        manifest.update(job=str(Path(job_path).resolve()), ordered_ids=[s["id"] for s in job["segments"]])
        manifest.pop("assembly", None)
        atomic_json(root / "manifest.json", manifest)
        existing = current_take(root, previous, key)
        if existing and sha256(existing) == check["sha256"]:
            if previous.get("evidence") != receipt:
                manifest["history"].append({"segment": segment_id, **previous})
                previous.update(evidence=receipt, imported_at=time.time())
                atomic_json(root / "manifest.json", manifest)
                return {"state": "receipt-updated", "output": str(existing), "listening": "unobserved"}
            return {"state": "reused", "output": str(existing)}
        take = root / "takes" / f"{segment_id}-{key[:12]}-{uuid.uuid4().hex[:8]}.wav"
        take.parent.mkdir(parents=True, exist_ok=True)
        # Copy to a private staging file first: publishing a hardlink directly
        # from the external source would let later edits mutate a retained take.
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory(prefix=".voice-import-", dir=root) as temporary:
            staged = Path(temporary) / "take.wav"
            shutil.copyfile(source, staged)
            if sha256(staged) != check["sha256"]:
                raise ValueError("Source changed during import; inspect it and recreate the receipt")
            audio_core._publish_new(staged, take)
        if previous:
            manifest["history"].append({"segment": segment_id, **previous})
        manifest.update(job=str(Path(job_path).resolve()), ordered_ids=[s["id"] for s in job["segments"]])
        manifest.pop("assembly", None)
        manifest["segments"][segment_id] = {"status": "generated", "request_fingerprint": key,
            "canonical_text": segment["text"], "spoken_text": request_for(job, segment)["text"],
            "direction": segment.get("direction", ""), "listening": "unobserved",
            "output": str(take.relative_to(root)), "output_sha256": check["sha256"],
            "checks": check, "evidence": receipt, "imported_at": time.time()}
        atomic_json(root / "manifest.json", manifest)
        return {"state": "imported", "output": str(take), "listening": "unobserved"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("capabilities"); p.add_argument("backend", choices=["cosyvoice3", "voxcpm2-native", "voxcpm2", "qwen3-llama", "external"])
    p = sub.add_parser("handoff"); p.add_argument("job"); p.add_argument("segment"); p.add_argument("--out", required=True)
    p = sub.add_parser("receipt"); p.add_argument("handoff"); p.add_argument("--audio", required=True); p.add_argument("--origin", required=True); p.add_argument("--applied-direction", required=True); p.add_argument("--out", required=True)
    p = sub.add_parser("import-take"); p.add_argument("job"); p.add_argument("segment"); p.add_argument("--audio", required=True); p.add_argument("--receipt", required=True)
    p = sub.add_parser("preflight"); p.add_argument("job")
    p = sub.add_parser("plan"); p.add_argument("--template", required=True); p.add_argument("--text-file", required=True); p.add_argument("--out", required=True); p.add_argument("--max-chars", type=int, default=350); p.add_argument("--voice-card"); p.add_argument("--use-template-backend", action="store_true", help="Explicitly use template backend/settings with the card's bound reference voice")
    p = sub.add_parser("render"); p.add_argument("job"); p.add_argument("--segment")
    p = sub.add_parser("assemble"); p.add_argument("job"); p.add_argument("output"); p.add_argument("--gap-ms", type=float, default=150)
    p = sub.add_parser("select"); p.add_argument("job"); p.add_argument("segment"); p.add_argument("--out", required=True); p.add_argument("--note", required=True)
    p = sub.add_parser("inspect"); p.add_argument("audio")
    p = sub.add_parser("prepare"); p.add_argument("audio"); p.add_argument("output"); p.add_argument("--sample-rate", type=int, default=24000); p.add_argument("--channels", type=int, default=1); p.add_argument("--start", type=float); p.add_argument("--end", type=float); p.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args(argv)
    try:
        if args.command == "capabilities":
            result = engines.capabilities(args.backend)
        elif args.command == "preflight":
            job = load_job(args.job)
            result = {"segments": [{"id": s["id"], "preflight": routes.external_preflight(job, s, request_for(job, s)) if job["backend"]["name"] == "external" else engines.preflight(request_for(job, s))} for s in job["segments"]], "inference_executed": False}
        elif args.command == "handoff":
            result = export_handoff(args.job, args.segment, args.out)
        elif args.command == "receipt":
            result = create_receipt(args.handoff, args.audio, args.origin, args.applied_direction, args.out)
        elif args.command == "import-take":
            result = import_take(args.job, args.segment, args.audio, args.receipt)
        elif args.command == "plan":
            result = plan_job(args.template, args.text_file, args.out, args.max_chars, args.voice_card, args.use_template_backend)
        elif args.command == "render":
            result = render_job(args.job, args.segment)
        elif args.command == "assemble":
            result = assemble_job(args.job, args.output, args.gap_ms)
        elif args.command == "select":
            result = select_voice(args.job, args.segment, args.out, args.note)
        elif args.command == "inspect":
            result = audio_core.inspect_wav(args.audio)
        else:
            result = audio_core.prepare_audio(args.audio, args.output, sample_rate=args.sample_rate, channels=args.channels,
                                             start_seconds=args.start, end_seconds=args.end, ffmpeg=args.ffmpeg)
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc), "completed": False}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
