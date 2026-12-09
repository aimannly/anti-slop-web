"""Offline unit tests for scripts/translate_readme_deepl.py."""

from __future__ import annotations

import ast
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import translate_readme_deepl as deepl_mod  # noqa: E402


class DeepLReadmeHelperTests(unittest.TestCase):
    def test_python311_ast_compatibility(self) -> None:
        src = (ROOT / "scripts" / "translate_readme_deepl.py").read_text(encoding="utf-8")
        ast.parse(src, feature_version=(3, 11))

    def test_endpoint_detection_free_vs_pro(self) -> None:
        self.assertEqual(
            deepl_mod.resolve_api_url("abc-123-def:fx"),
            deepl_mod.FREE_API_URL,
        )
        self.assertEqual(
            deepl_mod.resolve_api_url("abc-123-pro"),
            deepl_mod.PRO_API_URL,
        )
        self.assertEqual(
            deepl_mod.resolve_api_url("abc:fx", "https://proxy.example/v2/translate/"),
            "https://proxy.example/v2/translate",
        )

    def test_mask_and_unmask_protects_code_urls_html_and_entities(self) -> None:
        sample = (
            "Run `python3 scripts/slop_lint.py --min-score 85` on "
            "[**`docs/before-after.md`**](docs/before-after.md#case-2) "
            "with <em>Warm Paper &amp; Moss</em> & <a href=\"LICENSE\">MIT</a>."
        )
        xml_ready, tokens = deepl_mod.mask_inline(sample)
        self.assertNotIn("slop_lint.py", xml_ready)
        self.assertNotIn("docs/before-after.md", xml_ready)
        self.assertNotIn("<em>", xml_ready)
        self.assertIn("&amp;", xml_ready)
        # Ensure strict XML validity when wrapped in a root element.
        import xml.etree.ElementTree as ET

        ET.fromstring(f"<root>{xml_ready}</root>")

        restored, warnings = deepl_mod.unmask_inline(xml_ready, tokens)
        self.assertEqual(warnings, [])
        self.assertEqual(restored, sample)

        comment_in_code = "Wrap it in `<!-- slop-disable: css.purple -->` to skip."
        c_xml, c_toks = deepl_mod.mask_inline(comment_in_code)
        c_out, c_warns = deepl_mod.unmask_inline(c_xml, c_toks)
        self.assertEqual(c_warns, [])
        self.assertEqual(c_out, comment_in_code)

    def test_missing_placeholder_triggers_warning(self) -> None:
        xml_ready, tokens = deepl_mod.mask_inline("See `slop_lint.py` for rules.")
        corrupted = xml_ready.replace("<keep>0</keep>", "")
        _, warnings = deepl_mod.unmask_inline(corrupted, tokens)
        self.assertTrue(any("Missing placeholder" in w for w in warnings))

    def test_fenced_code_and_mermaid_are_skipped(self) -> None:
        md = (
            "## Title\n\n"
            "```mermaid\nflowchart LR\n  A --> B\n```\n\n"
            "```bash\npython3 scripts/slop_lint.py .\n```\n\n"
            "Plain English paragraph.\n"
        )
        _, segments = deepl_mod.extract_segments(md)
        joined = " ".join(s.xml_text for s in segments)
        self.assertIn("Title", joined)
        self.assertIn("Plain English paragraph.", joined)
        self.assertNotIn("flowchart", joined)
        self.assertNotIn("slop_lint", joined)

    def test_rebase_relative_links_for_i18n_subdir(self) -> None:
        src_dir = ROOT
        out_dir = ROOT / "docs" / "i18n"
        md = (
            '<img src="assets/icons/brand/anti-slop-badge-moss.svg">\n'
            "![Banner](docs/before-after-clinic.png)\n"
            "[Case 2](docs/before-after.md#case-2)\n"
            "[License](LICENSE)\n"
            "[External](https://example.com/page)\n"
            "[Anchor](#faq)\n"
        )
        rebased = deepl_mod.rebase_document_links(md, src_dir, out_dir)
        self.assertIn('src="../../assets/icons/brand/anti-slop-badge-moss.svg"', rebased)
        self.assertIn("](../before-after-clinic.png)", rebased)
        self.assertIn("](../before-after.md#case-2)", rebased)
        self.assertIn("](../../LICENSE)", rebased)
        self.assertIn("](https://example.com/page)", rebased)
        self.assertIn("](#faq)", rebased)

    def test_batch_chunking_respects_count_and_byte_limits(self) -> None:
        items = ["x" * 100 for _ in range(95)]
        batches = deepl_mod.chunk_batches(items, max_items=40, max_bytes=90 * 1024)
        self.assertEqual([len(b) for b in batches], [40, 40, 15])

        small_batches = deepl_mod.chunk_batches(["a" * 500 for _ in range(5)], max_items=50, max_bytes=1400)
        self.assertGreater(len(small_batches), 1)

    def test_mocked_translation_writes_rebased_file_and_updates_switcher(self) -> None:
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            src = tmp / "README.md"
            src.write_text(
                "**English** · [Bahasa Indonesia](docs/i18n/README.id.md) · [简体中文](docs/i18n/README.zh-CN.md)\n\n"
                "## Why anti-slop-web\n\n"
                "See [guide](docs/before-after.md) and `slop_lint.py`.\n",
                encoding="utf-8",
            )
            out = tmp / "docs" / "i18n" / "README.zh-CN.md"

            def fake_translator(batch, target_lang):
                self.assertEqual(target_lang, "ZH-HANS")
                return [s.replace("Why", "为什么选择").replace("See", "查看") for s in batch], 42

            res = deepl_mod.translate_readme_for_locale(
                src,
                out,
                "zh-CN",
                "ZH-HANS",
                [("id", "Bahasa Indonesia"), ("zh-CN", "简体中文")],
                translator_fn=fake_translator,
                dry_run=False,
            )
            self.assertEqual(res["billed_characters"], 42)
            self.assertEqual(res["warnings"], [])
            written = out.read_text(encoding="utf-8")
            self.assertIn("[English](../../README.md) · [Bahasa Indonesia](README.id.md) · **简体中文**", written)
            self.assertIn("## 为什么选择 anti-slop-web", written)
            self.assertIn("](../before-after.md)", written)
            self.assertIn("`slop_lint.py`", written)
        finally:
            shutil.rmtree(tmp)

    def test_cli_dry_run_on_real_readme_is_lossless_and_valid_xml(self) -> None:
        import xml.etree.ElementTree as ET

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        _, segments = deepl_mod.extract_segments(readme)
        self.assertGreater(len(segments), 30)
        for seg in segments:
            # Verify every single extracted XML chunk parses strictly with ElementTree.
            ET.fromstring(f"<seg>{seg.xml_text}</seg>")

        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "translate_readme_deepl.py"),
                "--source",
                str(ROOT / "README.md"),
                "--dry-run",
                "--json",
            ],
            capture_output=True,
            text=True, encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
        data = json.loads(proc.stdout)
        self.assertEqual(data["mode"], "dry-run")
        self.assertEqual(len(data["results"]), 5)
        self.assertEqual(data["total_billed_chars"], 0)
        for r in data["results"]:
            self.assertEqual(r["warnings"], [])
            self.assertGreater(r["protected_tokens"], 50)

    def test_missing_api_key_exits_2_without_dry_run(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "translate_readme_deepl.py"),
                "--source",
                str(ROOT / "README.md"),
                "--api-key-env",
                "NONEXISTENT_DEEPL_KEY_VAR_12345",
            ],
            capture_output=True,
            text=True, encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
