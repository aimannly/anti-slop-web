import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "token_contrast.py"

spec = importlib.util.spec_from_file_location("token_contrast", SCRIPT)
tc = importlib.util.module_from_spec(spec)
sys.modules["token_contrast"] = tc
spec.loader.exec_module(tc)


class ColorParsingAndMath(unittest.TestCase):
    def test_black_on_white_is_21(self):
        self.assertAlmostEqual(tc.contrast_ratio((0, 0, 0), (255, 255, 255)), 21.0, places=2)

    def test_parse_formats(self):
        self.assertEqual(tc.parse_color("#fff"), (255, 255, 255, 1.0))
        self.assertEqual(tc.parse_color("#1f5c45"), (31, 92, 69, 1.0))
        self.assertEqual(tc.parse_color("rgb(26, 25, 22)"), (26, 25, 22, 1.0))
        rgba = tc.parse_color("rgba(0, 0, 0, 0.5)")
        self.assertIsNotNone(rgba)
        self.assertAlmostEqual(rgba[3], 0.5)
        hsl = tc.parse_color("hsl(0, 0%, 100%)")
        self.assertEqual(hsl, (255, 255, 255, 1.0))

    def test_var_resolution_cycle_safe(self):
        tokens = {"--a": "var(--b)", "--b": "var(--a)", "--ink": "#1a1916", "--fg": "var(--ink)"}
        self.assertEqual(tc.resolve_vars("var(--fg)", tokens), "#1a1916")
        # Must not raise RecursionError on cycle
        res = tc.resolve_vars("var(--a)", tokens)
        self.assertIsInstance(res, str)

    def test_suggest_accessible_fg_reaches_target(self):
        bg = (255, 253, 247)
        weak_fg = (164, 158, 143)  # #a49e8f -> ~2.62:1
        self.assertLess(tc.contrast_ratio(weak_fg, bg), 4.5)
        sug_hex = tc.suggest_accessible_fg(weak_fg, bg, 4.5)
        sug_rgb = tc.parse_color(sug_hex)[:3]
        self.assertGreaterEqual(tc.contrast_ratio(sug_rgb, bg), 4.5)

    def test_clean_examples_pass_wcag_aa(self):
        for name in ("clean-landing.html", "clean-landing-id.html", "clean-devtool.html"):
            results = tc.audit_file(ROOT / "examples" / name, include_suggestions=True)
            self.assertTrue(results)
            fails = [r.as_dict() for r in results if not r.aa_pass]
            self.assertEqual(fails, [], f"{name} contrast failures: {fails}")


class TokenContrastCli(unittest.TestCase):
    def test_pair_cli_pass_and_fail_with_suggestion(self):
        ok = subprocess.run(
            [sys.executable, str(SCRIPT), "--pair", "#1a1916", "#f5f2ea", "--json"],
            capture_output=True,
            text=True, encoding="utf-8",
        )
        self.assertEqual(ok.returncode, 0)
        data_ok = json.loads(ok.stdout)
        self.assertTrue(data_ok["aa_normal"])
        self.assertGreater(data_ok["ratio"], 15.0)

        bad = subprocess.run(
            [sys.executable, str(SCRIPT), "--pair", "#a49e8f", "#fffdf7", "--suggest", "--json"],
            capture_output=True,
            text=True, encoding="utf-8",
        )
        self.assertEqual(bad.returncode, 1)
        data_bad = json.loads(bad.stdout)
        self.assertFalse(data_bad["aa_normal"])
        self.assertIn("suggestion", data_bad)


if __name__ == "__main__":
    unittest.main()
