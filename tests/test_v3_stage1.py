"""Unit tests for v3.0.0 Stage 1: APCA, --facts, --design, --check-agent-read, new copy rules, and <label> guard."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLOP_LINT = ROOT / "scripts" / "slop_lint.py"
TOKEN_CONTRAST = ROOT / "scripts" / "token_contrast.py"

sys.path.insert(0, str(ROOT / "scripts"))
import token_contrast  # noqa: E402


def _run_lint(*args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(SLOP_LINT), "--json", *args],
        capture_output=True,
        text=True, encoding="utf-8",
        check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


class TestStage1V3(unittest.TestCase):
    def test_apca_contrast_polarity_and_thresholds(self) -> None:
        # Black on white -> high positive Lc (~106)
        lc_light = token_contrast.apca_contrast((0, 0, 0), (255, 255, 255))
        self.assertGreater(lc_light, 100.0)
        # White on near-black -> high negative Lc (~ -106)
        lc_dark = token_contrast.apca_contrast((255, 255, 255), (17, 19, 21))
        self.assertLess(lc_dark, -100.0)
        # Low-contrast grey on dark grey fails body threshold (|Lc| < 75)
        lc_bad = token_contrast.apca_contrast((115, 115, 120), (30, 32, 36))
        self.assertLess(abs(lc_bad), 45.0)

        # CLI JSON includes apca_lc, apca_target, apca_pass
        proc = subprocess.run(
            [sys.executable, str(TOKEN_CONTRAST), "--json", str(ROOT / "examples" / "clean-landing.html")],
            capture_output=True,
            text=True, encoding="utf-8",
            check=False,
        )
        data = json.loads(proc.stdout)
        self.assertTrue(data["results"])
        self.assertIn("apca_lc", data["results"][0])
        self.assertIn("apca_pass", data["results"][0])

    def test_facts_grounding_positive_and_clean(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            facts = Path(td) / "FACTS.md"
            facts.write_text(
                "# FACTS.md\n"
                "## Verified Metrics & Pricing\n"
                "- Paket Tunggal: Rp149.000/bulan\n"
                "- 184 bengkel aktif\n"
                "## Explicitly Absent (NOT YET AVAILABLE)\n"
                "- certifications: none\n"
                "- uptime_sla: none\n"
                "- client_logos: none\n"
                "## Forbidden Claims (DO NOT SAY)\n"
                '- "nomor 1 di Indonesia"\n',
                encoding="utf-8",
            )
            bad_html = Path(td) / "bad.html"
            bad_html.write_text(
                "<!doctype html><html lang='id'><head><title>BengkelCatat</title></head><body>"
                "<main><h1>BengkelCatat</h1>"
                "<p>Aplikasi nomor 1 di Indonesia dengan 99.9% uptime dan sertifikasi SOC 2 Type II.</p>"
                "<p>Paket mulai Rp99.000/bulan untuk 5,000+ bengkel.</p>"
                "<div class='client-logos'>Logo</div></main></body></html>",
                encoding="utf-8",
            )
            rc, data = _run_lint("--facts", str(facts), str(bad_html))
            rules = {f["rule"] for f in data["findings"]}
            self.assertEqual(rc, 1)
            self.assertIn("facts.forbidden-claim", rules)
            self.assertIn("facts.absent-certification", rules)
            self.assertIn("facts.absent-uptime", rules)
            self.assertIn("facts.absent-client-logos", rules)
            self.assertIn("facts.ungrounded-metric", rules)

            good_html = Path(td) / "good.html"
            good_html.write_text(
                "<!doctype html><html lang='id'><head><title>BengkelCatat</title></head><body>"
                "<main><h1>BengkelCatat</h1>"
                "<p>Paket Tunggal Rp149.000/bulan untuk 184 bengkel aktif.</p>"
                "</main></body></html>",
                encoding="utf-8",
            )
            rc2, data2 = _run_lint("--facts", str(facts), str(good_html))
            fact_rules = {f["rule"] for f in data2["findings"] if f["rule"].startswith("facts.")}
            self.assertEqual(fact_rules, set())
            self.assertEqual(rc2, 0)

    def test_design_token_drift_positive_and_clean(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            design = Path(td) / "DESIGN.md"
            design.write_text(
                "# DESIGN.md\n```css\n:root {\n"
                "  --bg: #f3f4f6;\n"
                "  --ink: #111315;\n"
                "  --accent: #1d4ed8;\n"
                '  --font-sans: "Plus Jakarta Sans", system-ui, sans-serif;\n'
                "}\n```\n",
                encoding="utf-8",
            )
            drift_html = Path(td) / "drift.html"
            drift_html.write_text(
                "<!doctype html><html lang='en'><head><title>Drift</title><style>"
                "body{background:#f3f4f6;color:#111315;font-family:'Poppins',sans-serif;}"
                ".btn{background:#ff00aa;color:#ffffff;}"
                "</style></head><body><main><h1>Product</h1><p>Real sentence.</p></main></body></html>",
                encoding="utf-8",
            )
            _, data = _run_lint("--design", str(design), str(drift_html))
            rules = {f["rule"] for f in data["findings"]}
            self.assertIn("design.token-drift-color", rules)
            self.assertIn("design.token-drift-font", rules)

            clean_html = Path(td) / "clean.html"
            clean_html.write_text(
                "<!doctype html><html lang='en'><head><title>Clean</title><style>"
                ":root{--bg:#f3f4f6;--ink:#111315;--accent:#1d4ed8;}"
                "body{background:var(--bg);color:var(--ink);font-family:'Plus Jakarta Sans',system-ui,sans-serif;}"
                "</style></head><body><main><h1>Product</h1><p>Real sentence.</p></main></body></html>",
                encoding="utf-8",
            )
            _, data2 = _run_lint("--design", str(design), str(clean_html))
            design_rules = {f["rule"] for f in data2["findings"] if f["rule"].startswith("design.")}
            self.assertEqual(design_rules, set())

    def test_agent_read_spa_shell_and_jsonld_parity(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            spa = Path(td) / "spa.html"
            spa.write_text(
                "<!doctype html><html lang='en'><head><title>App</title></head>"
                "<body><div id='root'></div><script src='/bundle.js'></script></body></html>",
                encoding="utf-8",
            )
            rc, data = _run_lint("--check-agent-read", str(spa))
            self.assertEqual(rc, 1)
            self.assertIn("agent.js-only-shell", {f["rule"] for f in data["findings"]})

            mismatch = Path(td) / "mismatch.html"
            mismatch.write_text(
                "<!doctype html><html lang='en'><head><title>QueueTrace</title>"
                '<script type="application/ld+json">'
                '{"@context":"https://schema.org","@type":"Product","name":"QueueTrace","offers":{"@type":"Offer","price":"99","priceCurrency":"USD"}}'
                "</script></head><body><main><h1>QueueTrace</h1><p>Starter plan is $19/month for webhook replay.</p></main></body></html>",
                encoding="utf-8",
            )
            _, data2 = _run_lint("--check-agent-read", str(mismatch))
            self.assertIn("agent.jsonld-mismatch", {f["rule"] for f in data2["findings"]})

            matched = Path(td) / "matched.html"
            matched.write_text(
                "<!doctype html><html lang='en'><head><title>QueueTrace</title>"
                '<script type="application/ld+json">'
                '{"@context":"https://schema.org","@type":"Product","name":"QueueTrace","offers":{"@type":"Offer","price":"19","priceCurrency":"USD"}}'
                "</script></head><body><main><h1>QueueTrace</h1><p>Starter plan is $19/month for webhook replay.</p></main></body></html>",
                encoding="utf-8",
            )
            _, data3 = _run_lint("--check-agent-read", str(matched))
            agent_rules = {f["rule"] for f in data3["findings"] if f["rule"].startswith("agent.")}
            self.assertEqual(agent_rules, set())

    def test_negative_parallelism_and_manufactured_hooks_en_id(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            en_page = Path(td) / "en.html"
            en_page.write_text(
                "<!doctype html><html lang='en'><head><title>Test</title></head><body><main>"
                "<h1>QueueTrace</h1>"
                "<p>In today's rapidly evolving landscape, it's not just a tool, it's a growth engine.</p>"
                "</main></body></html>",
                encoding="utf-8",
            )
            _, d_en = _run_lint(str(en_page))
            r_en = {f["rule"] for f in d_en["findings"]}
            self.assertIn("copy.negative-parallelism", r_en)
            self.assertIn("copy.manufactured-hook", r_en)

            id_page = Path(td) / "id.html"
            id_page.write_text(
                "<!doctype html><html lang='id'><head><title>Uji</title></head><body><main>"
                "<h1>BengkelCatat</h1>"
                "<p>Di era digital yang terus berkembang, bukan sekadar kasir biasa, melainkan ekosistem bisnis.</p>"
                "</main></body></html>",
                encoding="utf-8",
            )
            _, d_id = _run_lint("--lang", "id", str(id_page))
            r_id = {f["rule"] for f in d_id["findings"]}
            self.assertIn("copy.id.paralelisme-negatif", r_id)
            self.assertIn("copy.id.pembuka-klise", r_id)

    def test_label_company_name_false_positive_fixed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            form_ok = Path(td) / "form.html"
            form_ok.write_text(
                "<!doctype html><html lang='en'><head><title>Port Pass</title></head><body><main>"
                "<h1>Ambon Port Pass</h1>"
                "<form action='/submit'><label for='c'>Registered transport company name</label>"
                "<input id='c' name='c' type='text'><button type='submit'>Continue</button></form>"
                "</main></body></html>",
                encoding="utf-8",
            )
            rc, data = _run_lint(str(form_ok))
            self.assertNotIn("copy.placeholder", {f["rule"] for f in data["findings"]})
            self.assertEqual(rc, 0)

            still_bad = Path(td) / "placeholder.html"
            still_bad.write_text(
                "<!doctype html><html lang='en'><head><title>Draft</title></head><body><main>"
                "<h1>Company Name</h1><p>Welcome to our site.</p></main></body></html>",
                encoding="utf-8",
            )
            rc2, data2 = _run_lint(str(still_bad))
            self.assertIn("copy.placeholder", {f["rule"] for f in data2["findings"]})
            self.assertEqual(rc2, 1)


if __name__ == "__main__":
    unittest.main()
