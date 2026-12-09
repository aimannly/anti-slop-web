import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "deploy_vercel.py"

spec = importlib.util.spec_from_file_location("deploy_vercel", SCRIPT)
dv = importlib.util.module_from_spec(spec)
sys.modules["deploy_vercel"] = dv
spec.loader.exec_module(dv)


class SlugAndDomainHelpers(unittest.TestCase):
    def test_slugify_extracts_brand_before_separator(self):
        self.assertEqual(dv.slugify_project_name("Roster - staff scheduling for clinics"), "roster")
        self.assertEqual(dv.slugify_project_name("NotaBengkel | Kasir Bengkel"), "notabengkel")
        self.assertEqual(dv.slugify_project_name("247 Clinic"), "site-247-clinic")

    def test_validate_and_classify_domains(self):
        self.assertEqual(dv.validate_domain("https://Roster.ID/"), "roster.id")
        self.assertTrue(dv.is_apex_domain("roster.id"))
        self.assertTrue(dv.is_apex_domain("klinik.co.id"))
        self.assertFalse(dv.is_apex_domain("www.roster.id"))
        self.assertFalse(dv.is_apex_domain("app.klinik.co.id"))
        with self.assertRaises(ValueError):
            dv.validate_domain("not a domain")
        with self.assertRaises(ValueError):
            dv.validate_domain("example.com/path")

    def test_infer_slug_from_title_when_omitted(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "site"
            d.mkdir()
            (d / "index.html").write_text(
                '<html lang="en"><head><title>Kopi Kecil - coffee in Ambon</title></head>'
                "<body><h1>Kopi Kecil</h1></body></html>",
                encoding="utf-8",
            )
            meta = dv.detect_framework(d)
            slug, reason = dv.infer_project_slug(d, meta)
            self.assertEqual(slug, "kopi-kecil")
            self.assertIn("title", reason)

    def test_detect_framework_variants(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "package.json").write_text(
                json.dumps({"name": "@acme/hooklog-web", "dependencies": {"next": "15.0.0"}}),
                encoding="utf-8",
            )
            meta = dv.detect_framework(d)
            self.assertEqual(meta["framework"], "nextjs")
            slug, _ = dv.infer_project_slug(d, meta)
            self.assertEqual(slug, "hooklog-web")

    def test_dns_instructions_apex_with_www_and_subdomain(self):
        recs = dv.build_dns_instructions("roster.id", with_www=True)
        self.assertEqual([(r["type"], r["name"]) for r in recs], [("A", "@"), ("CNAME", "www")])

        sub = dv.build_dns_instructions("app.roster.id", with_www=True)
        self.assertEqual([(r["type"], r["name"]) for r in sub], [("CNAME", "app")])


class DeployVercelCli(unittest.TestCase):
    def run_cli(self, *args, env_extra: dict | None = None):
        env = dict(os.environ)
        env.pop("VERCEL_TOKEN", None)
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True, encoding="utf-8",
        )

    def test_dry_run_passes_clean_site_and_masks_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "my-clean-site"
            d.mkdir()
            clean_html = (ROOT / "examples" / "clean-landing.html").read_text(encoding="utf-8")
            (d / "index.html").write_text(clean_html, encoding="utf-8")
            secret = "super_secret_token_xyz_123"
            proc = self.run_cli(
                str(d),
                "--dry-run",
                "--prod",
                "--domain",
                "roster.id",
                "--with-www",
                "--json",
                env_extra={"VERCEL_TOKEN": secret},
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertNotIn(secret, proc.stdout)
            self.assertNotIn(secret, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertEqual(data["status"], "dry_run_ok")
            self.assertEqual(data["project_slug"], "roster")
            self.assertTrue(data["quality_gate"]["passed"])
            self.assertEqual(data["quality_gate"]["score"], 100.0)
            flat_cmds = [" ".join(c) for c in data["plan"]]
            self.assertTrue(any("deploy --yes --prod" in c for c in flat_cmds))
            self.assertTrue(any("domains add roster.id roster" in c for c in flat_cmds))
            self.assertTrue(any("domains add www.roster.id roster" in c for c in flat_cmds))

    def test_dry_run_blocks_slop_site(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "slop-site"
            d.mkdir()
            slop_html = (ROOT / "examples" / "slop-landing.html").read_text(encoding="utf-8")
            (d / "index.html").write_text(slop_html, encoding="utf-8")
            proc = self.run_cli(str(d), "--dry-run", "--json")
            self.assertEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            self.assertEqual(data["status"], "blocked")
            self.assertFalse(data["quality_gate"]["passed"])

    def test_doctor_warns_on_sensitive_env_and_missing_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "empty-site"
            d.mkdir()
            (d / ".env").write_text("SECRET=1\n", encoding="utf-8")
            proc = self.run_cli(str(d), "--doctor", "--json")
            self.assertEqual(proc.returncode, 0)
            data = json.loads(proc.stdout)
            self.assertIn(".env", data["sensitive_files"])
            self.assertIsNotNone(data["single_html_warning"])

    def test_single_file_or_invalid_domain_exits_2(self):
        p1 = self.run_cli("examples/clean-landing.html", "--doctor")
        self.assertEqual(p1.returncode, 2)
        p2 = self.run_cli("examples", "--domain", "http://bad host/", "--doctor")
        self.assertEqual(p2.returncode, 2)


if __name__ == "__main__":
    unittest.main()
