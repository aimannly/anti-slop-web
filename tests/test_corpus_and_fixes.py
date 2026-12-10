"""Regression tests for v2.4.0 fixes: linter loopholes, corpus eval, init_repo, skill hygiene."""

from __future__ import annotations

import ast
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import eval_corpus  # noqa: E402
import init_repo  # noqa: E402
import slop_lint  # noqa: E402


class V24LinterLoopholeFixes(unittest.TestCase):
    def _lint_text(self, content: str, suffix: str = ".html"):
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            p = tmp / f"sample{suffix}"
            p.write_text(content, encoding="utf-8")
            doc = slop_lint.Doc(p, p.name, skip_code=True, mode="auto")
            findings, _ = slop_lint.analyze_doc(doc, lang_setting="auto", check_contrast=False)
            return findings
        finally:
            shutil.rmtree(tmp)

    def test_filter_drop_shadow_glow_is_detected(self) -> None:
        css = ".badge { filter: drop-shadow(0 0 30px rgba(236, 72, 153, 0.8)); }\n"
        findings = self._lint_text(css, suffix=".css")
        self.assertTrue(any(f.rule == "css.glow" for f in findings), findings)

    def test_tailwind_arbitrary_drop_shadow_glow_is_detected(self) -> None:
        tsx = '<div className="drop-shadow-[0_0_30px_rgba(236,72,153,0.7)]">Hi</div>\n'
        findings = self._lint_text(tsx, suffix=".tsx")
        self.assertTrue(any(f.rule == "css.glow" for f in findings), findings)

    def test_purple_to_pink_and_fuchsia_gradient_reports_all_distinct_stops(self) -> None:
        css = ".hero { background: linear-gradient(135deg, #7c3aed, #ec4899, #d946ef); }\n"
        findings = self._lint_text(css, suffix=".css")
        purple_snippets = {f.excerpt.lower() for f in findings if f.rule == "css.purple"}
        self.assertIn("#7c3aed", purple_snippets)
        self.assertIn("#ec4899", purple_snippets)
        self.assertIn("#d946ef", purple_snippets)

    def test_synergy_and_reimagined_buzzwords_detected(self) -> None:
        html = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Test Product</title></head><body><main>"
            "<h1>Team synergy, reimagined for modern ops</h1>"
            "</main></body></html>"
        )
        findings = self._lint_text(html)
        rules = {f.rule for f in findings}
        self.assertIn("copy.synergy", rules)
        self.assertIn("copy.reimagined", rules)

    def test_list_rules_documents_count_thresholds_explicitly(self) -> None:
        listing = slop_lint.list_rules()
        self.assertIn("css.glass", listing)
        self.assertIn("[threshold: >1]", listing)
        self.assertIn("[threshold: >3]", listing)
        self.assertIn("[threshold: >5]", listing)

    def test_mission_to_transform_positive_and_false_positive_guard(self) -> None:
        bad = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>About</title></head><body><main><h1>We are on a mission to transform logistics</h1></main></body></html>"
        )
        good = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>About</title></head><body><main><h1>Our mission is to answer support tickets under 2 hours</h1></main></body></html>"
        )
        bad_f = self._lint_text(bad)
        good_f = self._lint_text(good)
        hit = [f for f in bad_f if f.rule == "copy.mission-transform"]
        self.assertTrue(hit, bad_f)
        self.assertTrue(hit[0].hint)
        self.assertFalse(any(f.rule == "copy.mission-transform" for f in good_f), good_f)

    def test_future_of_work_positive_and_false_positive_guard(self) -> None:
        bad = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Workspace</title></head><body><main><h1>Built for the future of work</h1></main></body></html>"
        )
        good = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Payroll</title></head><body><main><h1>Export future work schedules to CSV for payroll</h1></main></body></html>"
        )
        bad_f = self._lint_text(bad)
        good_f = self._lint_text(good)
        hit = [f for f in bad_f if f.rule == "copy.future-of-work"]
        self.assertTrue(hit, bad_f)
        self.assertTrue(hit[0].hint)
        self.assertFalse(any(f.rule == "copy.future-of-work" for f in good_f), good_f)

    def test_anonymous_five_star_rows_and_first_name_testimonial_positive_and_fp_guard(self) -> None:
        single_row_spaced = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Reviews</title></head><body><main><h1>Customer reviews</h1>"
            '<p><span>★</span> <span>★</span> <span>★</span> <span>★</span> <span>★</span> "Best tool ever!" — Sarah</p>'
            "</main></body></html>"
        )
        named_quote = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Reviews</title></head><body><main><h1>Customer reviews</h1>"
            '<p>"Cut Friday roster prep from 4 hours to 35 minutes." — Dr. Maya Santoso, Klinik Harapan</p>'
            "</main></body></html>"
        )
        bad_f = self._lint_text(single_row_spaced)
        good_f = self._lint_text(named_quote)
        bad_rules = {f.rule for f in bad_f}
        self.assertIn("proof.stars", bad_rules)
        self.assertIn("proof.first-name-testimonial", bad_rules)
        for rid in ("proof.stars", "proof.first-name-testimonial"):
            self.assertTrue(next(f.hint for f in bad_f if f.rule == rid))
        good_rules = {f.rule for f in good_f}
        self.assertNotIn("proof.stars", good_rules)
        self.assertNotIn("proof.first-name-testimonial", good_rules)

    def test_unsourced_scale_claims_and_sourced_guard(self) -> None:
        bad = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Growth</title></head><body><main><h1>Platform</h1>"
            "<p>Join 50,000+ happy customers worldwide.</p>\n"
            "<p>Built for 10,000+ teams and millions of users across thousands of companies.</p>"
            "</main></body></html>"
        )
        good = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Growth</title></head><body><main><h1>Platform</h1>"
            "<p>Used by 12,400 teams as of Q3 2026 according to our 2026 annual report.</p>"
            "</main></body></html>"
        )
        bad_f = self._lint_text(bad)
        good_f = self._lint_text(good)
        hits = [f for f in bad_f if f.rule == "proof.trusted-by"]
        self.assertGreaterEqual(len(hits), 2, bad_f)
        self.assertTrue(hits[0].hint)
        self.assertFalse(any(f.rule == "proof.trusted-by" for f in good_f), good_f)

    def test_streamline_bank_level_lightning_fast_and_all_in_one_with_guards(self) -> None:
        bad = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>App</title></head><body><main><h1>All-in-one solution</h1>"
            "<p>Streamline your workflow with lightning fast performance and bank-level security.</p>"
            "</main></body></html>"
        )
        good = (
            '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width">'
            "<title>Hardware</title></head><body><main><h1>All-in-one desktop PC</h1>"
            "<p>Lightning fast 12 ms p95 query latency and bank-level security audited to SOC 2 Type II with AES-256.</p>"
            "</main></body></html>"
        )
        bad_f = self._lint_text(bad)
        good_f = self._lint_text(good)
        bad_rules = {f.rule for f in bad_f}
        for rid in ("copy.streamline", "copy.bank-level", "copy.lightning-fast", "copy.one-stop"):
            self.assertIn(rid, bad_rules, bad_f)
            self.assertTrue(next(f.hint for f in bad_f if f.rule == rid))
        good_rules = {f.rule for f in good_f}
        for rid in ("copy.streamline", "copy.bank-level", "copy.lightning-fast", "copy.one-stop"):
            self.assertNotIn(rid, good_rules, good_f)

    def test_indonesian_v26_rules_positive_and_false_positive_guard(self) -> None:
        bad = (
            '<!doctype html><html lang="id"><head><meta name="viewport" content="width=device-width">'
            "<title>Produk</title></head><body><main>"
            "<h1>Misi kami adalah mentransformasi masa depan kerja di Indonesia</h1>"
            '<p>5/5 bintang "Cepat sekali dipakai!" — Budi, Pemilik</p>'
            "</main></body></html>"
        )
        good = (
            '<!doctype html><html lang="id"><head><meta name="viewport" content="width=device-width">'
            "<title>Klinik</title></head><body><main>"
            "<h1>Jadwal kerja perawat dan laporan harian klinik Anda</h1>"
            '<p>"Memangkas waktu rekap sif dari 4 jam menjadi 25 menit." — drg. Maya Santoso, Klinik Melati Makassar</p>'
            "</main></body></html>"
        )
        bad_f = self._lint_text(bad)
        good_f = self._lint_text(good)
        bad_rules = {f.rule for f in bad_f}
        for rid in ("copy.id.misi-transformasi", "copy.id.masa-depan-kerja", "proof.first-name-testimonial"):
            self.assertIn(rid, bad_rules, bad_f)
            self.assertTrue(next(f.hint for f in bad_f if f.rule == rid))
        good_rules = {f.rule for f in good_f}
        for rid in ("copy.id.misi-transformasi", "copy.id.masa-depan-kerja", "proof.first-name-testimonial"):
            self.assertNotIn(rid, good_rules, good_f)

    def test_all_python_files_in_repo_parse_on_python_311(self) -> None:
        py_files = sorted(
            p for p in ROOT.rglob("*.py") if "__pycache__" not in p.parts
        )
        self.assertGreaterEqual(len(py_files), 15)
        for py in py_files:
            ast.parse(py.read_text(encoding="utf-8"), filename=str(py), feature_version=(3, 11))


class CorpusEvaluationTests(unittest.TestCase):
    def test_benchmark_corpus_has_zero_fp_and_zero_fn(self) -> None:
        report = eval_corpus.evaluate_corpus(ROOT / "tests" / "corpus", min_score=85.0, check_contrast=True)
        self.assertGreaterEqual(report["counts"]["clean"], 20)
        self.assertGreaterEqual(report["counts"]["slop"], 20)
        self.assertEqual(report["counts"]["fp"], 0, report["files"])
        self.assertGreaterEqual(report["metrics"]["precision"], 0.85, report["files"])
        self.assertGreaterEqual(report["metrics"]["recall"], 0.85, report["files"])


    def test_corpus_has_no_duplicates_or_holdout_files(self) -> None:
        import hashlib
        corpus = ROOT / "tests" / "corpus"
        clean_files = sorted(p for p in (corpus / "clean").iterdir() if p.is_file())
        slop_files = sorted(p for p in (corpus / "slop").iterdir() if p.is_file())
        self.assertEqual(len(clean_files), 20)
        self.assertEqual(len(slop_files), 20)
        hashes: dict[str, str] = {}
        for fp in clean_files + slop_files:
            self.assertFalse(fp.name.startswith("holdout_"), f"Leftover duplicate file: {fp}")
            digest = hashlib.md5(fp.read_bytes()).hexdigest()
            self.assertNotIn(digest, hashes, f"Duplicate corpus content: {fp} == {hashes.get(digest)}")
            hashes[digest] = str(fp)



class RepoAndSkillHygieneTests(unittest.TestCase):
    def test_github_references_has_exact_17_unique_github_urls(self) -> None:
        txt = (ROOT / "references" / "github-references.md").read_text(encoding="utf-8")
        urls = re.findall(r"https://github\.com/[^\s|)>]+", txt)
        lower_unique = {u.lower().rstrip("/") for u in urls}
        self.assertEqual(len(urls), 17)
        self.assertEqual(len(lower_unique), 17)

    def test_skill_frontmatters_have_tight_descriptions_and_compatibility(self) -> None:
        for rel in ("SKILL.md", "skills/vercel-gated-deploy/SKILL.md"):
            txt = (ROOT / rel).read_text(encoding="utf-8")
            m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
            self.assertIsNotNone(m, f"Missing YAML frontmatter in {rel}")
            fm = m.group(1)
            self.assertIn("name:", fm)
            self.assertIn("description:", fm)
            self.assertIn("compatibility:", fm)
            desc_match = re.search(r"^description:\s*(.+)$", fm, re.M)
            self.assertIsNotNone(desc_match)
            self.assertLessEqual(len(desc_match.group(1)), 340, f"Description too long in {rel}")

    def test_modular_package_ast_python311_compatible(self) -> None:
        pkg_files = list((ROOT / "scripts" / "slop_lint_pkg").glob("*.py"))
        self.assertGreaterEqual(len(pkg_files), 8)
        for py in pkg_files + [
            ROOT / "scripts" / "slop_lint.py",
            ROOT / "scripts" / "eval_corpus.py",
            ROOT / "scripts" / "init_repo.py",
        ]:
            ast.parse(py.read_text(encoding="utf-8"), filename=str(py), feature_version=(3, 11))

    def test_init_repo_replaces_owner_cleanly_in_temp_copy(self) -> None:
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            (tmp / "README.md").write_text(
                "git clone https://github.com/OWNER/anti-slop-web.git\n"
                "- uses: OWNER/anti-slop-web@v2.4.0\n",
                encoding="utf-8",
            )
            self.assertEqual(len(init_repo.find_owner_placeholders(tmp)), 2)
            counts = init_repo.apply_owner(tmp, "octocat", dry_run=False)
            self.assertEqual(counts["README.md"], 2)
            self.assertEqual(init_repo.find_owner_placeholders(tmp), [])
            updated = (tmp / "README.md").read_text(encoding="utf-8")
            self.assertIn("https://github.com/octocat/anti-slop-web.git", updated)
            self.assertIn("uses: octocat/anti-slop-web@v2.4.0", updated)
        finally:
            shutil.rmtree(tmp)

    def test_init_repo_cli_rejects_invalid_owner(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "init_repo.py"), "--owner", "bad handle!"],
            capture_output=True,
            text=True, encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
