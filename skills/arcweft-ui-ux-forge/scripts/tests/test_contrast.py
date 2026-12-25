from __future__ import annotations

import contextlib
import io
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from contrast import ColorError, contrast_ratio, main, parse_hex_color


class ContrastTests(unittest.TestCase):
    def test_black_and_white_are_twenty_one_to_one(self) -> None:
        result = contrast_ratio(parse_hex_color("#000"), parse_hex_color("#fff"))
        self.assertEqual(result["contrast_ratio"], 21.0)
        self.assertIn("ARITHMETIC_ONLY", result["boundary"])

    def test_identical_colors_are_one_to_one(self) -> None:
        result = contrast_ratio(parse_hex_color("336699"), parse_hex_color("#369"))
        self.assertEqual(result["contrast_ratio"], 1.0)

    def test_alpha_foreground_is_composited_over_opaque_background(self) -> None:
        result = contrast_ratio(parse_hex_color("#00000080"), parse_hex_color("#FFFFFF"))
        self.assertEqual(result["composited_foreground"], "#7F7F7F")
        self.assertAlmostEqual(result["contrast_ratio"], 4.004107, places=6)

    def test_alpha_background_is_rejected(self) -> None:
        with self.assertRaisesRegex(ColorError, "background must be opaque"):
            contrast_ratio(parse_hex_color("#000"), parse_hex_color("#ffffff80"))

    def test_invalid_color_is_rejected(self) -> None:
        with self.assertRaises(ColorError):
            parse_hex_color("#12")

    def test_caller_threshold_controls_exit_without_becoming_conformance(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["#777", "#fff", "--minimum", "4.0", "--json"]), 0)
            self.assertEqual(main(["#777", "#fff", "--minimum", "5.0", "--json"]), 1)


if __name__ == "__main__":
    unittest.main()