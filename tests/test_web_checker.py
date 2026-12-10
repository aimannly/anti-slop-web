import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB_CHECKER = ROOT / "scripts" / "web_checker.py"


class TestWebChecker(unittest.TestCase):
    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(WEB_CHECKER), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_static_detects_missing_and_duplicate_ctas(self) -> None:
        html = """<!doctype html>
        <html lang="id"><head><meta charset="utf-8"><title>Demo</title></head>
        <body>
          <header><a class="btn-primary" href="#daftar">Ajukan</a></header>
          <main><h1>Judul</h1><a class="btn-primary" href="#daftar">Ajukan Lagi</a></main>
          <footer><p>Semester Ganjil 2026/2027</p></footer>
        </body></html>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "index.html"
            p.write_text(html, encoding="utf-8")
            proc = self._run(str(p), "--json")
            self.assertEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            static = data["static"]
            self.assertIn("Keterangan copyright di footer", static["missing"])
            self.assertEqual(len(static["duplicate_ctas"]), 1)

    def test_live_audit_requires_user_permission_without_approved_flag(self) -> None:
        html = """<!doctype html>
        <html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
        <meta name="description" content="desc"><title>OK</title></head>
        <body><a class="skip-link" href="#m">Skip</a><header><nav aria-label="Utama"></nav></header>
        <nav class="breadcrumb" aria-label="Breadcrumb"></nav>
        <main id="m"><h1>Judul</h1><input type="search"><div role="group" aria-label="Filter"></div><form></form><noscript>NoJS</noscript></main>
        <aside></aside><footer>&copy; 2026 Demo</footer></body></html>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "index.html"
            p.write_text(html, encoding="utf-8")
            proc = self._run(str(p), "--live-audit", "--no-prompt", "--json")
            self.assertEqual(proc.returncode, 4)
            data = json.loads(proc.stdout)
            self.assertEqual(data["status"], "permission_required")


    def test_static_warns_on_repeated_spec_copy(self) -> None:
        html = """<!doctype html>
        <html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
        <meta name="description" content="d"><title>T</title></head>
        <body><a class="skip-link" href="#m">Skip</a><header><nav aria-label="Utama"></nav></header>
        <nav class="breadcrumb" aria-label="Breadcrumb"></nav>
        <main id="m"><h1>Judul</h1><p>Denda Rp1.000/hari</p><input type="search"><div role="group" aria-label="Filter"></div><form></form><noscript>NoJS</noscript></main>
        <aside><p>Tarif Rp1.000/hari</p></aside><footer><p>Denda Rp1.000/hari</p>&copy; 2026 Demo</footer></body></html>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "index.html"
            p.write_text(html, encoding="utf-8")
            proc = self._run(str(p), "--json")
            data = json.loads(proc.stdout)
            self.assertTrue(any("Pengulangan informasi" in w for w in data["static"]["warnings"]))

if __name__ == "__main__":
    unittest.main()
