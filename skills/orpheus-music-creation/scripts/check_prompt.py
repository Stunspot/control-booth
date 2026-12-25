"""Count a saved Suno prompt locally. No service calls or text mutation."""
import argparse
import json
import sys
from pathlib import Path


def inspect_prompt(data, profile="compact", style_limit=None, lyrics_limit=None, form="orpheus"):
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object.")
    for key in ("title", "style", "lyrics"):
        if not isinstance(data.get(key), str):
            raise ValueError(f"{key} must be a string.")
    if not data["title"].strip():
        raise ValueError("title must contain text.")
    limits = {
        "style": (199 if profile == "compact" else None) if style_limit is None else style_limit,
        "lyrics": (3000 if profile == "compact" else None) if lyrics_limit is None else lyrics_limit,
    }
    for field, limit in limits.items():
        if limit is not None and limit < 0:
            raise ValueError(f"{field} limit must be nonnegative.")
    counts = {key: len(data[key]) for key in ("title", "style", "lyrics")}
    errors = []
    for key, limit in limits.items():
        if limit is not None and counts[key] > limit:
            errors.append(f"{key}: {counts[key]} characters exceeds selected limit {limit}.")
    if form == "orpheus":
        lyrics = data["lyrics"].lstrip()
        if not lyrics.startswith("<SONG_DETAILS>") or "</SONG_DETAILS>" not in lyrics:
            errors.append("lyrics: expected an opening SONG_DETAILS block.")
        if "<SONG_DETAILS>" not in data["style"]:
            errors.append("style: expected the house SONG_DETAILS reference.")
    return {
        "profile": profile,
        "format": form,
        "count_unit": "Unicode code points; whitespace included",
        "counts": counts,
        "limits": limits,
        "errors": errors,
        "ok": not errors,
        "scope": "House profile or supplied limits only; not Suno availability, audio or musical quality.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", type=Path, help="UTF-8 JSON with title, style, lyrics strings")
    parser.add_argument("--profile", choices=("compact", "expanded"), default="compact")
    parser.add_argument("--format", dest="form", choices=("orpheus", "plain"), default="orpheus")
    parser.add_argument("--style-limit", type=int, help="Explicit limit supplied by user or observed UI")
    parser.add_argument("--lyrics-limit", type=int, help="Explicit limit supplied by user or observed UI")
    args = parser.parse_args()
    try:
        data = json.loads(args.prompt.read_text(encoding="utf-8-sig"))
        result = inspect_prompt(data, args.profile, args.style_limit, args.lyrics_limit, args.form)
    except (OSError, ValueError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=True))
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
