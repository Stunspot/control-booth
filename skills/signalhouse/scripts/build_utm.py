#!/usr/bin/env python3
"""Build a transparent UTM URL without network access."""

from __future__ import annotations

import argparse
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def build(url: str, source: str, medium: str, campaign: str, content: str | None = None) -> str:
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ValueError("URL must be an absolute http or https URL")
    params = dict(parse_qsl(parts.query, keep_blank_values=True))
    params.update({"utm_source": source, "utm_medium": medium, "utm_campaign": campaign})
    if content:
        params["utm_content"] = content
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(params), parts.fragment))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--source", required=True)
    parser.add_argument("--medium", required=True)
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--content")
    args = parser.parse_args()
    for value in (args.source, args.medium, args.campaign):
        if not value.strip():
            print("FAIL: UTM values must not be blank")
            return 2
    try:
        print(build(args.url, args.source, args.medium, args.campaign, args.content))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
