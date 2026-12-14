#!/usr/bin/env python3
"""Offline unit & Headless Chromium tests for scripts/cleanroom_study.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import cleanroom_study  # noqa: E402


def _has_browser_runtime() -> bool:
    try:
        cleanroom_study._resolve_browser_binaries()
        return True
    except cleanroom_study.CleanRoomDependencyError:
        return False


ANIMATED_CLEAN_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>LedgerPulse — Clean-Room Fixture</title>
  <style>
    :root { --bg: #0f1115; --surface: #161920; --ink: #e6ebf5; --accent: #2563eb; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, -apple-system, sans-serif; font-size: 16px; line-height: 1.6; background: var(--bg); color: var(--ink); }
    header { max-width: 1120px; margin: 0 auto; padding: 18px 24px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #2c3442; }
    nav a { color: #cbd5e1; text-decoration: none; margin-left: 16px; transition: color 180ms cubic-bezier(0.2, 0.8, 0.2, 1); }
    nav a:hover { color: #ffffff; }
    main { max-width: 1120px; margin: 0 auto; padding: 48px 24px; }
    .hero { display: grid; grid-template-columns: 1fr 1fr; gap: 32px; padding: 40px 0; animation: fadeRise 420ms ease-out 1; }
    h1 { font-size: 48px; line-height: 1.08; letter-spacing: -0.02em; margin: 0 0 16px; }
    h2 { font-size: 28px; line-height: 1.25; margin: 0 0 12px; }
    .cta { display: inline-block; padding: 12px 20px; border-radius: 6px; background: var(--accent); color: #ffffff; text-decoration: none; font-weight: 600; transition: background-color 180ms cubic-bezier(0.2, 0.8, 0.2, 1), transform 180ms ease-out; }
    .cta:hover { background: #1d4ed8; transform: translateY(-2px); }
    .cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; padding: 32px 0; }
    .card { background: var(--surface); border: 1px solid #2c3442; border-radius: 8px; padding: 20px; }
    footer { max-width: 1120px; margin: 0 auto; padding: 24px; border-top: 1px solid #2c3442; color: #9fb0c7; }
    @keyframes fadeRise { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
    @media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; } }
    @media (max-width: 768px) { .hero, .cards { grid-template-columns: 1fr; } }
  </style>
</head>
<body>
  <header>
    <strong>LedgerPulse</strong>
    <nav><a href="#ledger">Ledger</a><a href="#pricing">Pricing</a></nav>
  </header>
  <main>
    <section class="hero">
      <div>
        <h1>Reconcile payout batches before noon</h1>
        <p>Match settlement files against bank statements with deterministic rules, clear audit trails, and zero manual spreadsheet macros.</p>
        <a class="cta" href="#ledger">Inspect sample ledger</a>
      </div>
      <div class="card">
        <h2>Batch 2026-12-14</h2>
        <p>148 invoices matched in 1.4 seconds with 0 unresolved discrepancies across three clearing accounts.</p>
      </div>
    </section>
    <section id="ledger" class="cards">
      <div class="card"><h2>CSV &amp; MT940 ingest</h2><p>Parse bank feeds directly without manual column renaming or brittle macros.</p></div>
      <div class="card"><h2>Rule ledger</h2><p>Every matching decision records the exact rule ID, timestamp, and tolerance window.</p></div>
      <div class="card"><h2>Export ready</h2><p>Download balanced journal entries ready for monthly closing review.</p></div>
    </section>
  </main>
  <footer><p>LedgerPulse Accounting Tools · Jakarta</p></footer>
</body>
</html>
"""


class TestCleanRoomHelpers(unittest.TestCase):
    def test_rgba_to_hex(self) -> None:
        self.assertEqual(cleanroom_study.rgba_to_hex("rgb(15, 17, 21)"), "#0f1115")
        self.assertEqual(cleanroom_study.rgba_to_hex("rgba(37, 99, 235, 1)"), "#2563eb")
        self.assertIsNone(cleanroom_study.rgba_to_hex("rgba(0, 0, 0, 0)"))

    def test_slugify_target(self) -> None:
        self.assertEqual(cleanroom_study.slugify_target("https://www.stripe.com/payments"), "stripe")
        self.assertEqual(
            cleanroom_study.slugify_target("examples/v3/api-provider-kirimhook/index.html"),
            "api_provider_kirimhook",
        )


@unittest.skipUnless(_has_browser_runtime(), "selenium + Chromium + chromedriver required")
class TestCleanRoomStudyLiveOffline(unittest.TestCase):
    def test_study_extracts_layout_typo_motion_and_keeps_cleanroom_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            fixture = tmp_dir / "index.html"
            fixture.write_text(ANIMATED_CLEAN_HTML, encoding="utf-8")
            out_dir = tmp_dir / "blueprint"

            spec = cleanroom_study.run_cleanroom_study(
                str(fixture),
                out_dir=out_dir,
                is_file=True,
                capture_screenshots=True,
            )

            # 1. Outputs exist: spec JSON, DESIGN_BLUEPRINT.md, and 3 viewport screenshots
            self.assertTrue((out_dir / "cleanroom_spec.json").is_file())
            self.assertTrue((out_dir / "DESIGN_BLUEPRINT.md").is_file())
            self.assertTrue((out_dir / "desktop_1440.png").is_file())
            self.assertTrue((out_dir / "tablet_768.png").is_file())
            self.assertTrue((out_dir / "mobile_390.png").is_file())

            # 2. Strict clean-room isolation: no proprietary brand copy or HTML tags leaked
            bp_text = (out_dir / "DESIGN_BLUEPRINT.md").read_text(encoding="utf-8")
            spec_text = (out_dir / "cleanroom_spec.json").read_text(encoding="utf-8")
            self.assertNotIn("Reconcile payout batches", bp_text)
            self.assertNotIn("Reconcile payout batches", spec_text)
            self.assertNotIn("<section", spec_text)

            # 3. Verified computed typography, palette, transitions, keyframes, hover delta, reduced motion
            self.assertEqual(spec["typography"]["display_h1"]["size_px"], 48.0)
            self.assertEqual(spec["typography"]["body"]["size_px"], 16.0)
            self.assertEqual(spec["typography"]["_scale_ratio_h1_to_body"], 3.0)
            self.assertEqual(spec["palette"]["canvas_bg"], "#0f1115")
            self.assertTrue(spec["motion"]["reduced_motion_rule"])
            self.assertGreaterEqual(len(spec["motion"]["transitions"]), 1)
            self.assertTrue(
                any("cubic-bezier(0.2, 0.8, 0.2, 1)" in t["timing"] for t in spec["motion"]["transitions"]),
                f"Expected intact cubic-bezier timing, got: {spec['motion']['transitions']}",
            )
            self.assertTrue(any(k["name"] == "fadeRise" for k in spec["motion"]["keyframes"]))
            self.assertGreaterEqual(len(spec["motion"]["hover_deltas"]), 1)

            # 4. Stage 3 Check: self-compare passes 100%, slop-landing fails
            pass_rep = cleanroom_study.compare_build_against_spec(fixture, out_dir / "cleanroom_spec.json")
            self.assertTrue(pass_rep["passed"], json.dumps(pass_rep, indent=2))
            self.assertEqual(pass_rep["parity_score"], 100.0)

            slop_file = ROOT / "examples" / "slop-landing.html"
            fail_rep = cleanroom_study.compare_build_against_spec(slop_file, out_dir / "cleanroom_spec.json")
            self.assertFalse(fail_rep["passed"])


if __name__ == "__main__":
    unittest.main()
