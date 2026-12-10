"""Unit tests for v3.0.0 Stage 3: data-sample guard, code_hygiene (--check-code), and real Chromium browser_gate."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLOP_LINT = ROOT / "scripts" / "slop_lint.py"
BROWSER_GATE = ROOT / "scripts" / "browser_gate.py"

sys.path.insert(0, str(ROOT / "scripts"))
from slop_lint_pkg.code_hygiene import check_python_error_masking, check_supply_chain  # noqa: E402


def _run_lint(*args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(SLOP_LINT), "--json", *args],
        capture_output=True,
        text=True, encoding="utf-8",
        check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


class TestStage3V3(unittest.TestCase):
    def test_data_sample_exempts_preview_metrics_but_never_forbidden_claims(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            facts = Path(td) / "FACTS.md"
            facts.write_text(
                "# FACTS.md\n"
                "## Verified Metrics & Pricing\n"
                "- Paket Tunggal: Rp149.000/bulan\n"
                "## Forbidden Claims (DO NOT SAY)\n"
                '- "nomor 1 di Indonesia"\n',
                encoding="utf-8",
            )
            ok_page = Path(td) / "ok.html"
            ok_page.write_text(
                "<!doctype html><html lang='id'><head><title>BengkelCatat</title></head><body><main>"
                "<h1>BengkelCatat</h1><p>Paket Tunggal Rp149.000/bulan.</p>"
                '<div data-sample="true"><table><tr><td>Rp185.000</td></tr></table></div>'
                "</main></body></html>",
                encoding="utf-8",
            )
            rc, data = _run_lint("--facts", str(facts), str(ok_page))
            self.assertEqual(rc, 0)
            self.assertEqual([f for f in data["findings"] if f["rule"].startswith("facts.")], [])

            abuse_page = Path(td) / "abuse.html"
            abuse_page.write_text(
                "<!doctype html><html lang='id'><head><title>BengkelCatat</title></head><body><main>"
                "<h1>BengkelCatat</h1>"
                '<div data-sample="true"><p>Aplikasi nomor 1 di Indonesia</p></div>'
                "</main></body></html>",
                encoding="utf-8",
            )
            rc2, data2 = _run_lint("--facts", str(facts), str(abuse_page))
            self.assertEqual(rc2, 1)
            self.assertIn("facts.forbidden-claim", {f["rule"] for f in data2["findings"]})

    def test_code_hygiene_js_python_error_masking_and_supply_chain(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            html = d / "app.html"
            html.write_text(
                "<!doctype html><html lang='en'><head><title>App</title></head><body><main>"
                "<h1>QueueTrace</h1><p>Webhook replay tool.</p></main>"
                "<script>try { fetch('/api'); } catch (e) {}</script></body></html>",
                encoding="utf-8",
            )
            (d / "package.json").write_text('{"name":"app","dependencies":{"left-pad":"^1.0.0"}}', encoding="utf-8")
            (d / "requirements.txt").write_text("requests>=2.0\n", encoding="utf-8")
            py_bad = d / "helper.py"
            py_bad.write_text("def f():\n    try:\n        return 1/0\n    except Exception:\n        pass\n", encoding="utf-8")

            _, data = _run_lint("--check-code", str(html))
            rules = {f["rule"] for f in data["findings"]}
            self.assertIn("code.js-empty-catch", rules)
            self.assertIn("supply.missing-lockfile", rules)
            self.assertIn("supply.unpinned-requirement", rules)

            py_findings = check_python_error_masking(py_bad)
            self.assertEqual([f.rule for f in py_findings], ["code.py-error-masking"])

            # Clean supply chain with lockfile + pinned requirement
            (d / "package-lock.json").write_text("{}", encoding="utf-8")
            (d / "requirements.txt").write_text("requests==2.32.3\n", encoding="utf-8")
            self.assertEqual(check_supply_chain(d), [])

    @unittest.skipUnless(importlib.util.find_spec("selenium") is not None and Path("/usr/bin/chromium").is_file() and Path("/usr/bin/chromedriver").is_file(), "selenium or Chromium/chromedriver unavailable")
    def test_browser_gate_catches_real_slop_landing_failures(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(BROWSER_GATE), str(ROOT / "examples" / "slop-landing.html"), "--json"],
            capture_output=True,
            text=True, encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 1)
        data = json.loads(proc.stdout)
        self.assertFalse(data["passed"])
        self.assertTrue(any(v["overflow"] for v in data["viewports"]))
        self.assertGreater(data["computed_contrast"]["apca_failures"], 0)


    def test_all_three_v3_reference_examples_pass_full_layer0_gate(self) -> None:
        v3_root = ROOT / "examples" / "v3"
        expected = ("api-provider-kirimhook", "service-bengkelcatat", "tech-meterlab")
        for slug in expected:
            ex_dir = v3_root / slug
            html = ex_dir / "index.html"
            design = ex_dir / "DESIGN.md"
            facts = ex_dir / "FACTS.md"
            self.assertTrue(html.is_file(), f"Missing {html}")
            self.assertTrue(design.is_file(), f"Missing {design}")
            self.assertTrue(facts.is_file(), f"Missing {facts}")
            rc, data = _run_lint(
                "--design", str(design),
                "--facts", str(facts),
                "--check-contrast",
                "--check-agent-read",
                "--check-code",
                str(html),
            )
            self.assertEqual(rc, 0, f"{slug} failed Layer 0: {data['findings']}")
            self.assertEqual(data["score"], 100.0, f"{slug} score != 100.0: {data['findings']}")
            self.assertEqual(data["findings"], [])


    def test_realworld_fp_guards(self):
        """Real-world FP guards: aria-hidden honeypot, labelled-link icon, interactive trigger, FAQ h2, <=2 exclamations."""
        html = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Acme Docs</title></head>
<body>
  <header>
    <nav>
      <a href="#" role="button" aria-expanded="false" aria-controls="menu">Products</a>
      <a href="javascript:void(0)" onclick="toggleMenu()">Menu</a>
      <a href="https://example.com" aria-label="GitHub profile"><img src="/gh.svg"></a>
    </nav>
  </header>
  <main>
    <h1>Fast SQLite migrations</h1>
    <p>Run schema diffs in 12 ms! Tested on 400 tables!</p>
    <h2>Why SQLite?</h2>
    <p>Zero network hops and single-file backups.</p>
    <img src="/sprite.png" class="hidden">
    <form>
      <div aria-hidden="true"><input type="text" name="honeypot" tabindex="-1"></div>
      <label for="email">Work email</label>
      <input id="email" type="email">
      <button type="submit">Request key</button>
    </form>
  </main>
</body>
</html>"""
        with tempfile.TemporaryDirectory() as tmp:
            fp = Path(tmp) / "index.html"
            fp.write_text(html, encoding="utf-8")
            import slop_lint
            doc = slop_lint.Doc(fp, "index.html", skip_code=True, mode="auto")
            findings, _ = slop_lint.analyze_doc(doc, lang_setting="auto", check_contrast=False)
            rules = {f.rule for f in findings}
            for forbidden in (
                "a11y.unlabelled-input",
                "a11y.img-alt",
                "structure.dead-links",
                "copy.question-headline",
                "copy.exclamation",
            ):
                self.assertNotIn(forbidden, rules, f"Unexpected FP rule {forbidden}: {findings}")

    def test_vue_template_copy_is_scanned(self):
        """Vue SFC <template> body text must be scanned for slop copy, not skipped as inert HTML <template>."""
        import slop_lint
        vue_slop = """<template>
  <section>
    <h1>Unleash the Power of AI-Powered Workflows!</h1>
    <p>Revolutionize your cutting-edge enterprise-grade operations seamlessly.</p>
  </section>
</template>"""
        with tempfile.TemporaryDirectory() as tmp:
            fp = Path(tmp) / "SlopHero.vue"
            fp.write_text(vue_slop, encoding="utf-8")
            doc = slop_lint.Doc(fp, "SlopHero.vue", skip_code=True, mode="auto")
            self.assertGreater(doc.word_count, 5)
            findings, _ = slop_lint.analyze_doc(doc, lang_setting="auto", check_contrast=False)
            rules = {f.rule for f in findings}
            self.assertIn("copy.unleash", rules)
            self.assertIn("copy.seamless", rules)

    def test_stealth_token_drift_and_gen2_id_copy_blocked(self):
        """Stealth token drift against DESIGN.md and Gen-2 Indonesian stealth copy must both FAIL."""
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            design = t / "DESIGN.md"
            design.write_text("# DESIGN\n```css\n:root { --bg: #f7f4ee; --ink: #1b1a17; --accent: #1e5a44; }\n```\n", encoding="utf-8")
            drift_html = t / "drift.html"
            drift_html.write_text(
                '<!doctype html><html lang="id"><head><title>App</title><style>body{background:#f7f4ee;color:#1b1a17}a{color:#e11d48}</style></head><body><main><h1>App</h1><p>Teks singkat.</p></main></body></html>',
                encoding="utf-8",
            )
            p1 = subprocess.run([sys.executable, str(ROOT / "scripts/slop_lint.py"), str(drift_html), "--design", str(design), "--quiet"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(p1.returncode, 1, f"Expected token drift to FAIL: {p1.stdout}")

            gen2_id = t / "gen2_id.html"
            gen2_id.write_text(
                '<!doctype html><html lang="id"><head><title>KertasNota</title></head><body><main><h1>KertasNota</h1>'
                '<p>Bukan sekadar aplikasi kasir. Ini adalah sistem kendali toko kamu. Di sinilah semuanya berubah.</p>'
                '<p>Anda bisa pantau stok, sementara tim kamu menerima laporan. Anda buka browser dan kamu siap jualan.</p>'
                '</main></body></html>',
                encoding="utf-8",
            )
            p2 = subprocess.run([sys.executable, str(ROOT / "scripts/slop_lint.py"), str(gen2_id), "--quiet"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(p2.returncode, 1, f"Expected Gen-2 ID stealth copy to FAIL: {p2.stdout}")


    @unittest.skipUnless(importlib.util.find_spec("selenium") is not None and Path("/usr/bin/chromium").is_file() and Path("/usr/bin/chromedriver").is_file(), "selenium or Chromium/chromedriver unavailable")
    def test_browser_gate_catches_mobile_edge_clip(self):
        import browser_gate
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "clipped_mobile.html"
            bad.write_text(
                '''<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Clipped Test</title>
<style>
  body { margin: 0; font-family: system-ui, sans-serif; background: #fff; color: #111; }
  header { padding: 8px 0; border-bottom: 1px solid #ccc; }
  main { padding: 16px; }
</style></head><body>
<header><a href="#top">NusaKas</a></header>
<main><h1>Kasir Offline</h1><p>Teks contoh untuk pengujian mobile.</p></main>
</body></html>''',
                encoding="utf-8",
            )
            res = browser_gate.run_browser_gate(bad)
            self.assertFalse(res["passed"])
            self.assertTrue(
                any("mobile edge-clipped" in r for r in res["fail_reasons"]),
                f"Expected mobile edge-clipped failure, got: {res['fail_reasons']}",
            )

    def test_v3_examples_all_have_og_image_and_meta_tags(self):
        v3_root = ROOT / "examples" / "v3"
        for name in ("api-provider-kirimhook", "service-bengkelcatat", "tech-meterlab"):
            d = v3_root / name
            self.assertTrue((d / "og-image.png").is_file(), f"Missing og-image.png in {name}")
            html = (d / "index.html").read_text(encoding="utf-8")
            for tag in ('property="og:title"', 'property="og:description"', 'property="og:type"', 'property="og:url"', 'property="og:image"', 'name="twitter:card"'):
                self.assertIn(tag, html, f"Missing {tag} in {name}/index.html")

    def test_browser_gate_graceful_exit_without_selenium(self):
        """Running browser_gate.py without selenium must exit 3 with a clear hint and no traceback."""
        runner = (
            "import sys; "
            "sys.meta_path.insert(0, type('BlockSelenium', (), {"
            "'find_spec': staticmethod(lambda name, *a, **kw: (_ for _ in ()).throw(ImportError('blocked selenium')) if name == 'selenium' or name.startswith('selenium.') else None)"
            "})()); "
            "import runpy; "
            f"sys.argv = ['browser_gate.py', r'{(ROOT / 'examples' / 'clean-landing.html').resolve()}']; "
            f"runpy.run_path(r'{(ROOT / 'scripts' / 'browser_gate.py').resolve()}', run_name='__main__')"
        )
        proc = subprocess.run([sys.executable, "-c", runner], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 3, f"Expected exit 3, got {proc.returncode}: {proc.stderr}")
        self.assertNotIn("Traceback", proc.stderr)
        self.assertNotIn("Traceback", proc.stdout)
        self.assertIn("anti-slop-web[browser]", proc.stderr)
        self.assertIn("selenium", proc.stderr.lower())

    @unittest.skipUnless(importlib.util.find_spec("selenium") is not None and Path("/usr/bin/chromium").is_file() and Path("/usr/bin/chromedriver").is_file(), "selenium or Chromium/chromedriver unavailable")
    def test_browser_gate_catches_wrapped_nav_and_badge_button_collision(self):
        import browser_gate
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad_ui.html"
            bad.write_text(
                """<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>UI Bug</title>
<style>
  body { margin: 0; font-family: system-ui, sans-serif; background: #fff; color: #111; }
  header { display: flex; justify-content: space-between; flex-wrap: wrap; padding: 8px 16px; }
  nav { display: flex; flex-wrap: wrap; gap: 16px; }
  nav a { padding: 8px 12px; color: #111; }
  main { padding: 16px; }
  .badge, .act-btn { border: 1px solid #1d4ed8; background: #ffffff; color: #1d4ed8; padding: 6px 10px; border-radius: 6px; }
</style></head><body>
<header><a href="#top">Pustaka</a><nav><a href="#a">Daftar Pinjaman Panjang</a><a href="#b">Aturan &amp; Denda</a><a href="#c">Meja Layanan</a></nav></header>
<main><h1>Daftar</h1><table><tr><td><span class="badge">Dipinjam</span></td><td><button class="act-btn" type="button">Perpanjang</button></td></tr></table></main>
</body></html>""",
                encoding="utf-8",
            )
            res = browser_gate.run_browser_gate(bad)
            self.assertFalse(res["passed"])
            reasons = " | ".join(res["fail_reasons"])
            self.assertIn("wrapped", reasons)
            self.assertIn("mimics adjacent <button>", reasons)

if __name__ == "__main__":
    unittest.main()
