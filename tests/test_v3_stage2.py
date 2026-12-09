"""Unit tests for v3.0.0 Stage 2: deal.py, modular skills, and Evaluator anchors."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEAL_SCRIPT = ROOT / "scripts" / "deal.py"

sys.path.insert(0, str(ROOT / "scripts"))
import deal as deal_mod  # noqa: E402
import token_contrast  # noqa: E402
from slop_lint_pkg.design_check import parse_design  # noqa: E402


class TestStage2V3(unittest.TestCase):
    def test_all_six_business_kinds_and_webgl_policy(self) -> None:
        for kind in deal_mod.BUSINESS_KINDS:
            res = deal_mod.deal(kind, seed=42)
            self.assertEqual(res.kind, kind)
            self.assertIn(res.hero_layout, deal_mod.HERO_LAYOUTS)
            self.assertGreaterEqual(len(res.moments), 1)
            self.assertLessEqual(len(res.moments), 2)
            if kind in ("place", "service", "product"):
                self.assertFalse(res.allow_webgl, f"{kind} must forbid WebGL")
                self.assertEqual(res.webgl_max_contexts, 0)
            else:
                self.assertTrue(res.allow_webgl)
                self.assertEqual(res.webgl_max_contexts, 4)

    def test_all_eleven_hero_layouts_supported(self) -> None:
        self.assertEqual(len(deal_mod.HERO_LAYOUTS), 11)
        for hero in deal_mod.HERO_LAYOUTS:
            res = deal_mod.deal("software", seed=7, hero_override=hero)
            self.assertEqual(res.hero_layout, hero)

    def test_every_dealt_palette_passes_wcag_aa_and_apca(self) -> None:
        for pal in deal_mod.PALETTES:
            toks = pal["tokens"]
            bg = token_contrast.parse_color(toks["--bg"])[:3]
            surf = token_contrast.parse_color(toks["--surface"])[:3]
            ink = token_contrast.parse_color(toks["--ink"])[:3]
            muted = token_contrast.parse_color(toks["--muted"])[:3]
            acc = token_contrast.parse_color(toks["--accent"])[:3]
            acc_ink = token_contrast.parse_color(toks["--accent-ink"])[:3]

            # Primary text on bg & surface: WCAG AA (>=4.5) and APCA (|Lc| >= 75)
            for label, fg_rgb, bg_rgb, min_aa, min_lc in [
                ("ink/bg", ink, bg, 4.5, 75.0),
                ("ink/surface", ink, surf, 4.5, 75.0),
                ("muted/bg", muted, bg, 4.5, 75.0),
                ("muted/surface", muted, surf, 4.5, 75.0),
                ("accent-ink/accent", acc_ink, acc, 4.5, 60.0),
            ]:
                ratio = token_contrast.contrast_ratio(fg_rgb, bg_rgb)
                lc = abs(token_contrast.apca_contrast(fg_rgb, bg_rgb))
                self.assertGreaterEqual(ratio, min_aa, f"{pal['id']} {label} WCAG {ratio:.2f} < {min_aa}")
                self.assertGreaterEqual(lc, min_lc, f"{pal['id']} {label} APCA |Lc| {lc:.1f} < {min_lc}")

    def test_deal_cli_write_design_parses_in_design_check(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "DESIGN.md"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(DEAL_SCRIPT),
                    "--kind",
                    "service",
                    "--seed",
                    "101",
                    "--name",
                    "BengkelCatat",
                    "--write-design",
                    str(out),
                    "--json",
                ],
                capture_output=True,
                text=True, encoding="utf-8",
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertFalse(payload["allow_webgl"])
            self.assertTrue(out.is_file())
            contract = parse_design(out)
            self.assertGreaterEqual(len(contract.allowed_hex), 6)
            self.assertGreaterEqual(len(contract.allowed_fonts), 2)

    def test_five_modular_skills_have_valid_frontmatter(self) -> None:
        expected = [
            "anti-slop-core",
            "anti-slop-ui",
            "anti-slop-copy",
            "anti-slop-eval",
            "vercel-gated-deploy",
        ]
        for skill_name in expected:
            sk = ROOT / "skills" / skill_name / "SKILL.md"
            self.assertTrue(sk.is_file(), f"Missing {sk}")
            txt = sk.read_text(encoding="utf-8")
            self.assertTrue(txt.startswith("---\n"))
            self.assertIn(f"name: {skill_name}\n", txt)
            self.assertIn("description:", txt)
            self.assertIn("compatibility:", txt)

    def test_eval_anchors_exist(self) -> None:
        for fname in (
            "README.md",
            "fail_gen1_neon_slop.md",
            "fail_gen2_warm_paper_sterile.md",
            "pass_grounded_brand.md",
        ):
            p = ROOT / "eval" / "anchors" / fname
            self.assertTrue(p.is_file(), f"Missing anchor {p}")


if __name__ == "__main__":
    unittest.main()
