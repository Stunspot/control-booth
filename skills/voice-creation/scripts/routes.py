"""Deployment/cost gates and external-tool handoffs. No networking or credentials."""
import copy
import re

LOCAL_BACKENDS = {"cosyvoice3", "voxcpm2", "voxcpm2-native", "qwen3-llama"}
EXTERNAL_FIELDS = {"name", "route_id", "model_revision", "location", "billing",
                   "tool", "voice_id", "direction_support", "allowance_note", "overage_disabled"}


def _text(value, label, limit=2000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or "\x00" in value:
        raise ValueError(f"{label} must be nonempty text of at most {limit} characters")
    return value


def check_policy(job):
    b = job["backend"]
    external = b.get("name") == "external"
    if b.get("name") not in LOCAL_BACKENDS | {"external"}:
        raise ValueError("Unknown backend; use external for an independently operated tool")
    if external and "policy" not in job:
        raise ValueError("External jobs require an explicit local/cloud and spending policy")
    policy = job.get("policy", {"location": "local", "billing": "no-charge"})
    if not isinstance(policy, dict) or set(policy) - {"location", "billing"}:
        raise ValueError("policy accepts location and billing only")
    if policy.get("location") not in {"local", "cloud", "either"}:
        raise ValueError("policy.location must be local, cloud or either")
    if policy.get("billing") not in {"no-charge", "paid-ok"}:
        raise ValueError("policy.billing must be no-charge or paid-ok")
    location, billing = "local", "no-charge"
    if external:
        if set(b) - EXTERNAL_FIELDS:
            raise ValueError("Unknown external backend field; keep credentials out of job files")
        for key in ("route_id", "model_revision", "tool"):
            _text(b.get(key), "backend." + key, 256)
        location, billing = b.get("location"), b.get("billing")
        if location not in {"local", "cloud"} or billing not in {"no-charge", "metered", "unknown"}:
            raise ValueError("Declare external location local/cloud and billing no-charge/metered/unknown")
        if b.get("direction_support") not in {"prose", "tags", "none"}:
            raise ValueError("Declare external direction_support as prose, tags or none")
        if b.get("route_id") in {"hume-octave1", "elevenlabs-v3"} and location != "cloud":
            raise ValueError("This named provider route is cloud, not local")
        if location == "cloud" and billing == "no-charge":
            _text(b.get("allowance_note"), "Verified free allowance and scope note")
            if b.get("overage_disabled") is not True:
                raise ValueError("Cloud no-charge use requires verified allowance and overage_disabled=true")
    if policy["location"] != "either" and policy["location"] != location:
        raise ValueError(f"Route is {location}; policy permits {policy['location']} only. No automatic fallback.")
    if policy["billing"] == "no-charge" and billing != "no-charge":
        raise ValueError("No-charge policy excludes metered or unknown billing; verify a free allowance or choose another route")
    if billing == "unknown":
        raise ValueError("Resolve unknown billing before generation; paid-ok is not an unbounded spending authorization")
    return {"location": location, "billing": billing, "policy": policy,
            "note": "Declared route properties, not quota, license or network-isolation verification"}


def external_preflight(job, segment, request=None):
    state = check_policy(job)
    b, v, s = job["backend"], job["voice"], job["settings"]
    if b.get("name") != "external":
        raise ValueError("External handoff requires backend.name=external")
    _text(segment["text"], "segment.text", 2000)
    if request is not None:
        _text(request["text"], "pronunciation-expanded request.text", 2000)
    direction = segment.get("direction", "")
    if len(direction) > 1000:
        raise ValueError("Direction exceeds 1000 characters")
    if direction and b["direction_support"] == "none":
        raise ValueError("This tool cannot apply direction; explicitly revise the request or choose a capable route")
    # No generic controls are silently translated into a provider's incompatible knobs.
    if s.get("controls") or s.get("language"):
        raise ValueError("External scaffold supports text/direction/voice only; keep extra settings in the chosen tool and record them in origin")
    route = b["route_id"]
    if v["mode"] == "preset":
        _text(b.get("voice_id"), "backend.voice_id", 256)
        _text(v.get("authorization_note"), "voice.authorization_note")
        if v.get("description"):
            raise ValueError("Preset identity is voice_id; use segment.direction for acting")
    if v["mode"] == "design":
        _text(v.get("description"), "voice.description", 1500)
    if route in {"hume-octave1", "elevenlabs-v3"} and v["mode"] == "clone":
        raise ValueError("Create/select an authorized provider voice first, then use preset plus voice_id; this TTS scaffold does not upload cloning references")
    if route == "hume-octave1" and (b["direction_support"] != "prose" or b["model_revision"] != "1"):
        raise ValueError("Hume acting scaffold requires model_revision=1 and direction_support=prose")
    if route == "hume-octave1" and v["mode"] == "design" and direction:
        raise ValueError("Hume design uses description for identity. Save/select that voice before adding separate acting direction.")
    if route == "elevenlabs-v3":
        if v["mode"] != "preset" or b["model_revision"] != "eleven_v3" or b["direction_support"] != "tags":
            raise ValueError("ElevenLabs scaffold requires preset, model_revision=eleven_v3 and direction_support=tags")
        if direction and not re.fullmatch(r"(?:\[[^\[\]\r\n]+\]\s*)+", direction):
            raise ValueError("Translate ElevenLabs direction into supported [audio tags] explicitly; prose is not an API instruction field")
    return {**state, "inference_executed": False, "network_executed": False,
            "mode": v["mode"], "route": route,
            "limitation": "Valid file handoff, not a connected account or functioning inference tool"}


def handoff(job, segment, request, key):
    preflight = external_preflight(job, segment, request)
    b, v = job["backend"], job["voice"]
    result = {"format": "voice-creation-handoff/v1", "segment": segment["id"],
              "request_fingerprint": key, "request": copy.deepcopy(request),
              "policy": preflight, "network_executed": False,
              "instructions": "Use only the chosen authorized tool. Verify account allowance or approved spend before sending. Save the full output as PCM WAV; retain its origin and actually submitted direction. Then create a receipt and import-take.",
              "not_applied_by_scaffold": ["seed", "timeout_seconds"],
              "credential_handling": "Use the chosen tool's secret store or environment; never put keys in this file"}
    if b["route_id"] == "hume-octave1":
        utterance = {"text": request["text"]}
        if v["mode"] == "preset":
            utterance["voice"] = {"id": b["voice_id"]}
            if request["direction"]:
                utterance["description"] = request["direction"]
        else:
            utterance["description"] = v["description"]
        result["http_request"] = {"method": "POST", "url": "https://api.hume.ai/v0/tts/file",
            "authentication_header": "X-Hume-Api-Key", "suggested_secret_env": "HUME_API_KEY",
            "json": {"version": "1", "utterances": [utterance], "format": {"type": "wav"}, "num_generations": 1}}
    elif b["route_id"] == "elevenlabs-v3":
        from urllib.parse import quote
        result["http_request"] = {"method": "POST", "url": "https://api.elevenlabs.io/v1/text-to-speech/" + quote(b["voice_id"], safe="") + "?output_format=mp3_44100_128",
            "authentication_header": "xi-api-key", "suggested_secret_env": "ELEVENLABS_API_KEY",
            "json": {"model_id": "eleven_v3", "text": ((request["direction"] + " ") if request["direction"] else "") + request["text"]}}
        result["output_preparation"] = "Provider output is MP3. Convert to a new PCM WAV with voice.py prepare; retain the MP3 and actual provider origin. No silent conversion or paid format assumption."
    else:
        result["tool_request"] = {"tool": b["tool"], "inputs": copy.deepcopy(request),
            "instruction": "Map these inputs to the actual tool contract; this is not a universal executable API payload. Record losses before accepting a take."}
    return result
