#!/usr/bin/env python3
"""Unit tests for modular snapshot pipeline (`fetch_realworld.py`) and TUI (`slop_tui.py`).

All tests run 100% offline (using a local ephemeral HTTP server where needed) and
degrade gracefully when optional extras (`beautifulsoup4`, `textual`) are not installed,
keeping core `make test` zero-dependency.
"""

from __future__ import annotations

import asyncio
import http.server
import json
import socketserver
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import fetch_realworld  # noqa: E402
import slop_tui  # noqa: E402

_HAS_BS4 = fetch_realworld.BeautifulSoup is not None
try:
    import textual  # noqa: F401

    _HAS_TEXTUAL = True
except ImportError:
    _HAS_TEXTUAL = False


def _sample_html(*, lang: str = "en", title: str = "KirimHook API", extra_css_link: bool = False) -> str:
    words = " ".join(
        [
            "Deterministic webhook delivery for payment teams processing invoices every minute."
            " Inspect payload signatures, retry schedules, and delivery latency directly in your workspace."
            " Built with standard HTTP endpoints, signed headers, and clear audit logs for compliance reviews."
        ]
        * 4
    )
    css_link = '<link rel="stylesheet" href="/assets/app.css">' if extra_css_link else ""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  {css_link}
  <style>
    body {{ font-family: 'Plus Jakarta Sans', sans-serif; background: #0f1115; color: #e6ebf5; }}
    .card {{ background: #161920; border-radius: 8px; border: 1px solid #2c3442; }}
    .cta {{ background: #3b82f6; color: #ffffff; border-radius: 6px; }}
  </style>
  <script type="application/ld+json">{{"@context": "https://schema.org", "@type": "SoftwareApplication"}}</script>
  <script src="/runtime-hydration.js"></script>
</head>
<body>
  <header><nav><a href="/docs">Docs</a><a href="/pricing">Pricing</a></nav></header>
  <main>
    <section class="card">
      <h1>Webhook delivery with deterministic retries</h1>
      <p>{words}</p>
      <img src="/img/diagram.png" alt="Delivery pipeline diagram">
      <a class="cta" href="/start">Inspect sample webhook</a>
    </section>
  </main>
  <footer><p>KirimHook Systems</p></footer>
</body>
</html>
"""


class TestFetchRealworldHelpers(unittest.TestCase):
    def test_normalize_url(self) -> None:
        self.assertEqual(fetch_realworld.normalize_url("example.com/docs"), "https://example.com/docs")
        self.assertEqual(fetch_realworld.normalize_url("  http://localhost:8000/a "), "http://localhost:8000/a")
        self.assertEqual(fetch_realworld.normalize_url("   "), "")

    def test_detect_html_lang(self) -> None:
        self.assertEqual(fetch_realworld.detect_html_lang('<html lang="id-ID"><body>Halo</body></html>'), "id")
        self.assertEqual(fetch_realworld.detect_html_lang('<html lang="en-US"><body>Hello</body></html>'), "en")
        self.assertEqual(
            fetch_realworld.detect_html_lang("<html><body>Beranda Layanan Hubungi Kami</body></html>"),
            "id",
        )

    def test_suggest_slug_and_dedup(self) -> None:
        self.assertEqual(fetch_realworld.suggest_slug("https://www.postgresql.org/", lang="en"), "en_postgresql")
        self.assertEqual(
            fetch_realworld.suggest_slug("https://v0-legalix-pro.vercel.app/", lang="id"),
            "id_v0_legalix_pro",
        )
        taken = {"en_htmx", "en_htmx_2"}
        self.assertEqual(
            fetch_realworld.suggest_slug("https://htmx.org/", lang="en", existing_slugs=taken),
            "en_htmx_3",
        )

    def test_strip_large_data_uris(self) -> None:
        small = "background: url(data:image/svg+xml;base64,PHN2Zz48L3N2Zz4=);"
        huge = "src: url(data:font/woff2;base64," + ("A" * 9000) + ");"
        out, count = fetch_realworld.strip_large_data_uris(small + "\n" + huge, max_len=8192)
        self.assertEqual(count, 1)
        self.assertIn("PHN2Zz48L3N2Zz4=", out)
        self.assertIn("stripped-large-data-uri", out)

    def test_validate_html_rejects_bad_pages(self) -> None:
        ok, _, words = fetch_realworld.validate_html(_sample_html())
        self.assertTrue(ok)
        self.assertGreaterEqual(words, 80)

        ok_trunc, reason_trunc, _ = fetch_realworld.validate_html("<!doctype html><html><body>hi")
        self.assertFalse(ok_trunc)
        self.assertIn("</html>", reason_trunc)

        ok_cf, reason_cf, _ = fetch_realworld.validate_html(
            "<!doctype html><html><body>Just a moment... cf-browser-verification</body></html>"
        )
        self.assertFalse(ok_cf)
        self.assertIn("Cloudflare", reason_cf)

        ok_spa, reason_spa, _ = fetch_realworld.validate_html(
            '<!doctype html><html><body><div id="root"></div></body></html>'
        )
        self.assertFalse(ok_spa)
        self.assertIn("SPA", reason_spa)

    def test_manifest_load_and_save(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            default_items = fetch_realworld.load_manifest(out_dir)
            self.assertEqual(len(default_items), len(fetch_realworld.DEFAULT_MANIFEST))

            custom = [{"slug": "en_demo", "lang": "en", "label": "clean", "url": "https://demo.test/", "origin": "Test"}]
            mpath = fetch_realworld.save_manifest(out_dir, custom)
            self.assertTrue(mpath.is_file())
            reloaded = fetch_realworld.load_manifest(out_dir)
            self.assertEqual(reloaded, custom)


@unittest.skipUnless(_HAS_BS4, "beautifulsoup4 not installed")
class TestSnapshotPipelineOffline(unittest.TestCase):
    def setUp(self) -> None:
        sample_page = _sample_html(extra_css_link=True).encode("utf-8")
        sample_css = b"main { max-width: 1120px; background-image: url('../img/grid.png'); }\n"

        class _Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                if self.path == "/":
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(sample_page)))
                    self.end_headers()
                    self.wfile.write(sample_page)
                elif self.path == "/assets/app.css":
                    self.send_response(200)
                    self.send_header("Content-Type", "text/css; charset=utf-8")
                    self.send_header("Content-Length", str(len(sample_css)))
                    self.end_headers()
                    self.wfile.write(sample_css)
                else:
                    self.send_response(404)
                    self.end_headers()

            def log_message(self, format: str, *args) -> None:  # noqa: A002
                return

        self.server = socketserver.TCPServer(("127.0.0.1", 0), _Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def test_capture_commit_duplicate_and_reference_card(self) -> None:
        url = f"http://127.0.0.1:{self.port}/"
        stages: list[str] = []

        rec, standalone = fetch_realworld.capture_single_site(
            url,
            slug="en_kirimhook_demo",
            label="triage",
            lang="auto",
            origin="Local test server",
            progress_cb=lambda stage, _detail: stages.append(stage),
        )

        # Verify pipeline stages, CSS inlining, script stripping, and JSON-LD preservation
        self.assertEqual(stages, ["fetching", "inlining", "linting", "ready"])
        self.assertEqual(rec["inlined_sheets"], 1)
        self.assertIn("application/ld+json", standalone)
        self.assertNotIn("runtime-hydration.js", standalone)
        self.assertIn(f"http://127.0.0.1:{self.port}/img/diagram.png", standalone)
        self.assertIn(f"http://127.0.0.1:{self.port}/img/grid.png", standalone)

        with tempfile.TemporaryDirectory() as tmp:
            corpus_dir = Path(tmp)
            fetch_realworld.save_manifest(corpus_dir, [])

            # Commit to clean/
            saved_path, saved_rec = fetch_realworld.commit_snapshot(
                corpus_dir, rec, standalone, label="clean"
            )
            self.assertTrue(saved_path.is_file())
            self.assertEqual(saved_rec["path"], "clean/en_kirimhook_demo.html")

            # Duplicate check matches both URL and sha256
            dup_url = fetch_realworld.find_duplicate(corpus_dir, url=url)
            self.assertIsNotNone(dup_url)
            self.assertEqual(dup_url["reason"], "url")

            dup_sha = fetch_realworld.find_duplicate(corpus_dir, sha256=saved_rec["sha256"])
            self.assertIsNotNone(dup_sha)
            self.assertEqual(dup_sha["reason"], "sha256")

            # Re-committing same slug to slop/ moves file out of clean/
            moved_path, moved_rec = fetch_realworld.commit_snapshot(
                corpus_dir, saved_rec, standalone, label="slop"
            )
            self.assertTrue(moved_path.is_file())
            self.assertFalse(saved_path.exists())
            self.assertEqual(moved_rec["path"], "slop/en_kirimhook_demo.html")

            # Verify manifest.json, EVAL_LOG.json, and SOURCES.md stayed in sync
            mf = json.loads((corpus_dir / "manifest.json").read_text(encoding="utf-8"))
            ev = json.loads((corpus_dir / "EVAL_LOG.json").read_text(encoding="utf-8"))
            md = (corpus_dir / "SOURCES.md").read_text(encoding="utf-8")
            self.assertEqual(mf["total_entries"], 1)
            self.assertEqual(ev["total_captured"], 1)
            self.assertIn("en_kirimhook_demo.html", md)

            # Verify Reference Card distillation
            card = fetch_realworld.extract_reference_card(moved_rec, standalone)
            self.assertIn("### KirimHook API", card)
            self.assertIn("Plus Jakarta Sans", card)
            self.assertIn("#0f1115", card)
            self.assertIn("`<main>`", card)
            self.assertIn("**Take:**", card)
            self.assertIn("**Don't take:**", card)


class TestSlopTuiHelpers(unittest.TestCase):
    def test_parse_bulk_url_lines(self) -> None:
        raw = "\n".join(
            [
                "# comment line",
                "",
                "https://htmx.org/",
                "clean,https://git-scm.com/",
                "id,slop,https://example-id.vercel.app/",
            ]
        )
        parsed = slop_tui._parse_bulk_url_lines(raw, default_label="triage", default_lang="auto")
        self.assertEqual(len(parsed), 3)
        self.assertEqual(parsed[0], {"url": "https://htmx.org/", "label": "triage", "lang": "auto"})
        self.assertEqual(parsed[1], {"url": "https://git-scm.com/", "label": "clean", "lang": "auto"})
        self.assertEqual(parsed[2], {"url": "https://example-id.vercel.app/", "label": "slop", "lang": "id"})

    def test_format_bytes(self) -> None:
        self.assertEqual(slop_tui._format_bytes(0), "—")
        self.assertEqual(slop_tui._format_bytes(512), "512B")
        self.assertEqual(slop_tui._format_bytes(42_400), "42KB")
        self.assertEqual(slop_tui._format_bytes(1_550_000), "1.55MB")

    def test_cli_version_flag(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "slop_tui.py"), "--version"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("slop_tui", proc.stdout)

    @unittest.skipUnless(_HAS_TEXTUAL and _HAS_BS4, "textual or beautifulsoup4 not installed")
    def test_tui_snapshot_tab_enqueue_and_export_ref_card(self) -> None:
        async def _run() -> None:
            app = slop_tui.create_app(ROOT, initial_tab="tab-snapshot")
            async with app.run_test(size=(126, 38)) as pilot:
                await pilot.pause(0.3)
                added = app._enqueue_snapshot_items(
                    [{"url": "https://example.test/", "label": "clean", "lang": "en"}]
                )
                self.assertEqual(added, 1)
                # Populate synthetic fetched state and verify Ref Card export
                html = _sample_html()
                app.snap_queue[0]["html"] = html
                app.snap_queue[0]["record"] = {
                    "slug": "en_unit_ref_demo",
                    "url": "https://example.test/",
                    "label": "clean",
                    "lang": "en",
                    "score": 94.0,
                    "grade": "A",
                    "bytes": len(html.encode("utf-8")),
                    "css_bytes": 120,
                    "inlined_sheets": 0,
                    "visible_words": 120,
                    "sha256": "abc12345",
                    "findings_count": 0,
                    "critical": False,
                    "rules": [],
                }
                app.snap_queue[0]["slug"] = "en_unit_ref_demo"
                app.snap_queue[0]["status"] = "ready"
                app.snap_selected_row = 0
                out_path = app._export_selected_reference_card()
                try:
                    self.assertIsNotNone(out_path)
                    assert out_path is not None
                    self.assertTrue(out_path.is_file())
                    content = out_path.read_text(encoding="utf-8")
                    self.assertIn("### KirimHook API", content)
                finally:
                    if out_path and out_path.is_file():
                        out_path.unlink()
                    drafts = ROOT / "references" / "drafts"
                    if drafts.is_dir() and not any(drafts.iterdir()):
                        drafts.rmdir()

        asyncio.run(_run())


if __name__ == "__main__":
    unittest.main()
