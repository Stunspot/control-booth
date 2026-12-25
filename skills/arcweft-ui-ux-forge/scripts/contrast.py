#!/usr/bin/env python3
"""Deterministic sRGB contrast arithmetic for opaque backgrounds.

This utility computes relative luminance and a contrast ratio. A numeric result
alone does not establish WCAG conformance, perceptual adequacy, rendered color,
state coverage, or accessibility of an interface.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass
from typing import Any

BOUNDARY = (
    "ARITHMETIC_ONLY: the sRGB contrast ratio does not establish WCAG "
    "conformance, rendered appearance, state coverage, perceptual adequacy, "
    "or interface accessibility."
)
_HEX_RE = re.compile(r"^#?(?P<hex>[0-9A-Fa-f]{3,4}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$")


class ColorError(ValueError):
    """Raised when a color cannot be interpreted by this bounded calculator."""


@dataclass(frozen=True)
class Color:
    red: int
    green: int
    blue: int
    alpha: int = 255

    @property
    def hex_rgba(self) -> str:
        if self.alpha == 255:
            return f"#{self.red:02X}{self.green:02X}{self.blue:02X}"
        return f"#{self.red:02X}{self.green:02X}{self.blue:02X}{self.alpha:02X}"

    def composite_over(self, background: "Color") -> "Color":
        if background.alpha != 255:
            raise ColorError("background must be opaque")
        if self.alpha == 255:
            return self
        alpha = self.alpha / 255.0
        return Color(
            red=round(self.red * alpha + background.red * (1.0 - alpha)),
            green=round(self.green * alpha + background.green * (1.0 - alpha)),
            blue=round(self.blue * alpha + background.blue * (1.0 - alpha)),
            alpha=255,
        )


def parse_hex_color(raw: str) -> Color:
    match = _HEX_RE.fullmatch(raw.strip())
    if not match:
        raise ColorError("colors must be #RGB, #RGBA, #RRGGBB, or #RRGGBBAA")
    payload = match.group("hex")
    if len(payload) in {3, 4}:
        payload = "".join(character * 2 for character in payload)
    if len(payload) == 6:
        payload += "FF"
    return Color(
        red=int(payload[0:2], 16),
        green=int(payload[2:4], 16),
        blue=int(payload[4:6], 16),
        alpha=int(payload[6:8], 16),
    )


def _linearize(channel: int) -> float:
    normalized = channel / 255.0
    if normalized <= 0.04045:
        return normalized / 12.92
    return ((normalized + 0.055) / 1.055) ** 2.4


def relative_luminance(color: Color) -> float:
    if color.alpha != 255:
        raise ColorError("relative luminance requires an opaque color")
    return (
        0.2126 * _linearize(color.red)
        + 0.7152 * _linearize(color.green)
        + 0.0722 * _linearize(color.blue)
    )


def contrast_ratio(foreground: Color, background: Color) -> dict[str, Any]:
    if background.alpha != 255:
        raise ColorError("background must be opaque; composite it before calculation")
    composite = foreground.composite_over(background)
    foreground_luminance = relative_luminance(composite)
    background_luminance = relative_luminance(background)
    lighter = max(foreground_luminance, background_luminance)
    darker = min(foreground_luminance, background_luminance)
    ratio = (lighter + 0.05) / (darker + 0.05)
    return {
        "format": "cd-srgb-contrast/v1",
        "input_foreground": foreground.hex_rgba,
        "input_background": background.hex_rgba,
        "composited_foreground": composite.hex_rgba,
        "foreground_relative_luminance": round(foreground_luminance, 8),
        "background_relative_luminance": round(background_luminance, 8),
        "contrast_ratio": round(ratio, 6),
        "boundary": BOUNDARY,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Compute bounded sRGB contrast arithmetic.")
    parser.add_argument("foreground", help="#RGB, #RGBA, #RRGGBB, or #RRGGBBAA")
    parser.add_argument("background", help="Opaque #RGB or #RRGGBB")
    parser.add_argument(
        "--minimum",
        type=float,
        help="Optional caller-supplied comparison threshold; not a conformance claim.",
    )
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.minimum is not None and (not math.isfinite(args.minimum) or args.minimum <= 0):
        print("ERROR: --minimum must be finite and greater than zero", file=sys.stderr)
        return 2
    try:
        foreground = parse_hex_color(args.foreground)
        background = parse_hex_color(args.background)
        result = contrast_ratio(foreground, background)
    except ColorError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.minimum is not None:
        result["caller_supplied_minimum"] = args.minimum
        result["minimum_met"] = result["contrast_ratio"] >= args.minimum

    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2, sort_keys=True))
    else:
        print(f"CONTRAST: {result['contrast_ratio']:.6f}:1")
        print(f"FOREGROUND: {result['composited_foreground']}")
        print(f"BACKGROUND: {result['input_background']}")
        if args.minimum is not None:
            print(f"CALLER_MINIMUM_MET: {'yes' if result['minimum_met'] else 'no'}")
        print(f"BOUNDARY: {BOUNDARY}")
    if args.minimum is not None and not result["minimum_met"]:
        return 1
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
