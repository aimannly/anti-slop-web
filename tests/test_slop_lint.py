import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "slop_lint.py"
FIXTURES = ROOT / "tests" / "fixtures"

spec = importlib.util.spec_from_file_location("slop_lint", SCRIPT)
slop = importlib.util.module_from_spec(spec)
sys.modules["slop_lint"] = slop
spec.loader.exec_module(slop)


def lint_file(
    path: Path,
    *,
    lang: str = "auto",
    disabled: set[str] | None = None,
    mode: str = "auto",
    skip_code: bool = True,
    check_contrast: bool = False,
):
    files = slop.collect_files([str(path)], [])
    findings = []
    suppressed = 0
    for file in files:
        doc = slop.Doc(file, file.name, skip_code=skip_code, mode=mode)
        f_list, sup = slop.analyze_doc(
            doc,
            lang_setting=lang,
            disabled_rules=disabled,
            check_contrast=check_contrast,
        )
        findings.extend(f_list)
        suppressed += sup
    total, grade, breakdown = slop.score(findings)
    return total, grade, findings, suppressed, breakdown


def lint_source(content: str, suffix: str = ".html", **kwargs):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"case{suffix}"
        path.write_text(content, encoding="utf-8")
        return lint_file(path, **kwargs)


class ExamplePages(unittest.TestCase):
    def test_clean_example_en_scores_100_with_contrast(self):
        total, grade, findings, _, _ = lint_file(
            ROOT / "examples" / "clean-landing.html",
            check_contrast=True,
        )
        self.assertEqual(findings, [], [f.as_dict() for f in findings])
        self.assertEqual(total, 100.0)
        self.assertEqual(grade, "A")

    def test_clean_example_id_scores_100_with_contrast(self):
        total, grade, findings, _, _ = lint_file(
            ROOT / "examples" / "clean-landing-id.html",
            check_contrast=True,
        )
        self.assertEqual(findings, [], [f.as_dict() for f in findings])
        self.assertEqual(total, 100.0)
        self.assertEqual(grade, "A")

    def test_clean_example_devtool_scores_100_with_contrast(self):
        total, grade, findings, _, _ = lint_file(
            ROOT / "examples" / "clean-devtool.html",
            check_contrast=True,
        )
        self.assertEqual(findings, [], [f.as_dict() for f in findings])
        self.assertEqual(total, 100.0)
        self.assertEqual(grade, "A")

    def test_slop_example_en_fails(self):
        total, grade, findings, _, _ = lint_file(ROOT / "examples" / "slop-landing.html")
        self.assertLess(total, 40)
        self.assertLessEqual(total, 55)
        self.assertEqual(grade, "F")
        ids = {f.rule for f in findings}
        for expected in {
            "copy.lorem",
            "copy.placeholder-name",
            "copy.supercharge",
            "copy.seamless",
            "copy.game-changer",
            "copy.generic-cta",
            "copy.stranger-testimonial",
            "css.gradient-text",
            "css.purple",
            "css.glass",
            "css.glow",
            "proof.trusted-by",
            "structure.h1",
            "structure.title",
            "structure.dead-links",
        }:
            self.assertIn(expected, ids)

    def test_slop_example_id_fails(self):
        total, grade, findings, _, _ = lint_file(ROOT / "examples" / "slop-landing-id.html")
        self.assertLessEqual(total, 55)
        self.assertEqual(grade, "F")
        ids = {f.rule for f in findings}
        for expected in {
            "copy.id.era-digital",
            "copy.id.solusi-terbaik",
            "copy.id.tingkatkan",
            "copy.id.revolusioner",
            "copy.id.terpercaya",
            "copy.id.mudah-praktis",
            "copy.id.bukan-sekadar",
            "copy.id.generic-cta",
            "copy.id.mixed-register",
            "html.placeholder-img",
        }:
            self.assertIn(expected, ids)

    def test_slop_tailwind_example_fails(self):
        total, grade, findings, _, _ = lint_file(ROOT / "examples" / "slop-tailwind.html")
        self.assertLessEqual(total, 55)
        ids = {f.rule for f in findings}
        for expected in {
            "css.purple",
            "css.gradient-text",
            "css.glass",
            "css.glow",
            "css.radius",
            "css.center",
            "copy.unleash",
            "copy.enterprise-grade",
            "copy.whether-youre",
            "copy.we-believe",
            "copy.game-changer",
            "copy.llm-prose",
            "copy.template-nav",
            "copy.generic-cta",
            "html.placeholder-img",
            "structure.dead-links",
            "structure.broken-anchor",
            "a11y.img-alt",
        }:
            self.assertIn(expected, ids)


class RegressionBugFixes(unittest.TestCase):
    def test_placeholder_img_caught_in_img_src_and_css_url(self):
        html = (
            '<html lang="en"><head><title>Real App</title></head>'
            '<body><h1>Real</h1><img src="https://placehold.co/600x400" alt="demo"></body></html>'
        )
        total, _, findings, _, _ = lint_source(html)
        self.assertIn("html.placeholder-img", {f.rule for f in findings})
        self.assertLessEqual(total, 55.0)

        css = ".hero { background-image: url('https://picsum.photos/1200/600'); }"
        total_css, _, findings_css, _, _ = lint_source(css, suffix=".css")
        self.assertIn("html.placeholder-img", {f.rule for f in findings_css})
        self.assertLessEqual(total_css, 55.0)

    def test_vue_component_not_penalized_as_full_document(self):
        total, grade, findings, _, _ = lint_file(FIXTURES / "clean_card.vue")
        self.assertEqual(findings, [], [f.as_dict() for f in findings])
        self.assertEqual(total, 100.0)
        self.assertEqual(grade, "A")

    def test_tsx_component_detects_tailwind_and_copy_without_doc_false_positives(self):
        total, _, findings, _, _ = lint_file(FIXTURES / "slop_hero.tsx")
        ids = {f.rule for f in findings}
        self.assertIn("css.purple", ids)
        self.assertIn("css.gradient-text", ids)
        self.assertIn("copy.supercharge", ids)
        self.assertIn("copy.seamless", ids)
        self.assertIn("html.placeholder-img", ids)
        self.assertIn("structure.dead-links", ids)
        self.assertIn("copy.generic-cta", ids)
        self.assertNotIn("a11y.lang", ids)
        self.assertNotIn("structure.title", ids)
        self.assertLessEqual(total, 55.0)

    def test_astro_skips_frontmatter_and_code_blocks_by_default(self):
        total, _, findings, _, _ = lint_file(FIXTURES / "docs_page.astro")
        self.assertEqual(findings, [], [f.as_dict() for f in findings])
        self.assertEqual(total, 100.0)

        # Opting in via skip_code=False catches the copy inside <code>
        _, _, code_findings, _, _ = lint_file(FIXTURES / "docs_page.astro", skip_code=False)
        self.assertIn("copy.lorem", {f.rule for f in code_findings})

    def test_css_comments_do_not_trigger_false_positives(self):
        css = "/* old color: #7c3aed; backdrop-filter: blur(20px); */\n.box { color: #1a1916; }"
        total, _, findings, _, _ = lint_source(css, suffix=".css")
        self.assertEqual(findings, [])
        self.assertEqual(total, 100.0)

    def test_html_comments_do_not_trigger_dead_links(self):
        html = (
            '<html lang="en"><head><title>Cafe</title></head>'
            '<body><!-- <a href="#">old link</a> --><h1>Kopi Kecil</h1></body></html>'
        )
        _, _, findings, _, _ = lint_source(html)
        self.assertNotIn("structure.dead-links", {f.rule for f in findings})

    def test_vendor_prefix_gradient_text_deduplicated(self):
        css = "h1 {\n  -webkit-background-clip: text;\n  background-clip: text;\n  color: transparent;\n}"
        _, _, findings, _, _ = lint_source(css, suffix=".css")
        grad_hits = [f for f in findings if f.rule == "css.gradient-text"]
        self.assertEqual(len(grad_hits), 1)
        self.assertEqual(grad_hits[0].line, 2)

    def test_single_glass_nav_is_allowed_but_stack_triggers(self):
        one = "nav { backdrop-filter: blur(8px); }"
        _, _, f1, _, _ = lint_source(one, suffix=".css")
        self.assertNotIn("css.glass", {f.rule for f in f1})

        two = "nav { backdrop-filter: blur(8px); }\n.card { backdrop-filter: blur(16px); }"
        _, _, f2, _, _ = lint_source(two, suffix=".css")
        self.assertIn("css.glass", {f.rule for f in f2})

    def test_count_rules_report_real_first_line(self):
        html = (
            '<html lang="en">\n<head><title>Real</title></head>\n<body>\n'
            '<h1>Title</h1>\n<p>Line 5</p>\n<a href="#">Broken</a>\n</body>\n</html>'
        )
        _, _, findings, _, _ = lint_source(html)
        dead = [f for f in findings if f.rule == "structure.dead-links"]
        self.assertEqual(len(dead), 1)
        self.assertEqual(dead[0].line, 6)

    def test_list_rules_includes_every_rule(self):
        meta = slop.all_rule_metadata()
        for rid in (
            "a11y.lang",
            "copy.question-headline",
            "html.placeholder-img",
            "css.radius",
            "copy.id.mixed-register",
            "structure.broken-anchor",
            "a11y.low-contrast",
        ):
            self.assertIn(rid, meta)
        self.assertEqual(meta["css.radius"][1], "low")


class RulesAndA11y(unittest.TestCase):
    def test_placeholder_copy_and_todo_are_critical(self):
        for snippet in ("Your headline here", "[Insert price]", "TODO: write copy"):
            html = f'<html lang="en"><title>Real title</title><h1>{snippet}</h1></html>'
            _, _, findings, _, _ = lint_source(html)
            self.assertIn("copy.placeholder", {f.rule for f in findings}, snippet)
            self.assertTrue(any(f.severity == "critical" for f in findings))

    def test_clean_minimal_page_has_no_findings(self):
        html = (
            '<html lang="en"><head><title>Kopi Kecil - coffee in Ambon</title></head>'
            "<body><h1>Kopi Kecil</h1><p>Twelve seats, one grinder, open 07:00 to 15:00.</p></body></html>"
        )
        total, _, findings, _, _ = lint_source(html)
        self.assertEqual(findings, [])
        self.assertEqual(total, 100.0)

    def test_h1_count(self):
        _, _, findings, _, _ = lint_source(
            "<html lang='en'><title>Ok title</title><h1>A</h1><h1>B</h1></html>"
        )
        self.assertIn("structure.h1", {f.rule for f in findings})

    def test_missing_lang(self):
        _, _, findings, _, _ = lint_source(
            "<html><head><title>Ok title</title></head><body><h1>A</h1></body></html>"
        )
        self.assertIn("a11y.lang", {f.rule for f in findings})

    def test_empty_control_and_unlabelled_input(self):
        html = (
            '<html lang="en"><head><title>Form</title></head><body>'
            '<h1>Sign in</h1><button></button><input type="email" placeholder="you@clinic.id">'
            "</body></html>"
        )
        _, _, findings, _, _ = lint_source(html)
        ids = {f.rule for f in findings}
        self.assertIn("a11y.empty-control", ids)
        self.assertIn("a11y.unlabelled-input", ids)

    def test_labelled_input_passes(self):
        html = (
            '<html lang="en"><head><title>Form</title></head><body>'
            '<h1>Sign in</h1><label for="em">Email</label><input id="em" type="email">'
            '<button aria-label="Close"></button></body></html>'
        )
        _, _, findings, _, _ = lint_source(html)
        ids = {f.rule for f in findings}
        self.assertNotIn("a11y.empty-control", ids)
        self.assertNotIn("a11y.unlabelled-input", ids)

    def test_broken_inpage_anchor_and_valid_anchor(self):
        html = (
            '<html lang="en"><head><title>Clinic</title></head><body>'
            '<h1>Roster</h1><a href="#pricing">See rates</a><a href="#ghost">Missing</a>'
            '<section id="pricing"><h2>Rates</h2></section></body></html>'
        )
        _, _, findings, _, _ = lint_source(html)
        broken = [f for f in findings if f.rule == "structure.broken-anchor"]
        self.assertEqual(len(broken), 1)
        self.assertIn("#ghost", broken[0].excerpt)

    def test_heading_skip(self):
        html = (
            '<html lang="en"><head><title>Doc</title></head><body>'
            "<h1>Main</h1><h4>Jumped</h4></body></html>"
        )
        _, _, findings, _, _ = lint_source(html)
        self.assertIn("structure.heading-skip", {f.rule for f in findings})

    def test_outline_none_without_focus_visible(self):
        css = "button:focus { outline: none; }"
        _, _, f_has_focus, _, _ = lint_source(css, suffix=".css")
        self.assertNotIn("css.outline-none", {f.rule for f in f_has_focus})

        css_bad = "button { outline: none; }"
        _, _, f_bad, _, _ = lint_source(css_bad, suffix=".css")
        self.assertIn("css.outline-none", {f.rule for f in f_bad})

    def test_motion_without_reduced_motion(self):
        css = "@keyframes spin { to { transform: rotate(360deg); } }"
        _, _, findings, _, _ = lint_source(css, suffix=".css")
        self.assertIn("css.no-reduced-motion", {f.rule for f in findings})

        css_ok = css + "\n@media (prefers-reduced-motion: reduce) { * { animation: none; } }"
        _, _, findings_ok, _, _ = lint_source(css_ok, suffix=".css")
        self.assertNotIn("css.no-reduced-motion", {f.rule for f in findings_ok})

    def test_uptime_with_measured_window_passes(self):
        html = (
            '<html lang="en"><head><title>Status</title></head><body>'
            "<h1>Uptime log</h1><p>99.95% uptime over the last 12 months.</p></body></html>"
        )
        _, _, findings, _, _ = lint_source(html)
        self.assertNotIn("proof.uptime", {f.rule for f in findings})

    def test_radius_band_ignores_pills_and_catches_rem(self):
        cards = "".join(f".c{i}{{border-radius:1.75rem}}" for i in range(4))
        pills = "".join(f".p{i}{{border-radius:999px}}" for i in range(20))
        _, _, findings, _, _ = lint_source(cards + pills, suffix=".css")
        self.assertIn("css.radius", {f.rule for f in findings})

        _, _, f_pills, _, _ = lint_source(pills, suffix=".css")
        self.assertNotIn("css.radius", {f.rule for f in f_pills})

    def test_inline_suppressions(self):
        html = (
            '<html lang="en"><head><title>Locks</title></head><body>\n'
            "<h1>Smart Door Lock</h1>\n"
            "<!-- slop-ignore-next-line: copy.unlock -->\n"
            "<p>Unlock your front door with a four-digit PIN.</p>\n"
            "<!-- slop-disable: css.purple -->\n"
            '<span class="bg-purple-600">Grape finish</span>\n'
            "<!-- slop-enable: css.purple -->\n"
            "</body></html>"
        )
        total, _, findings, suppressed, _ = lint_source(html)
        self.assertEqual(findings, [])
        self.assertEqual(total, 100.0)
        self.assertEqual(suppressed, 2)

    def test_disable_glob_pattern(self):
        _, _, findings, _, _ = lint_file(
            ROOT / "examples" / "slop-landing-id.html",
            disabled={"copy.id.*"},
        )
        self.assertFalse(any(f.rule.startswith("copy.id.") for f in findings))

    def test_contrast_integration_flags_low_contrast(self):
        html = (
            '<html lang="en"><head><title>Low</title>'
            "<style>body{background:#ffffff;color:#111111}.faint{color:#cccccc}</style>"
            "</head><body><h1>Test</h1><p class='faint'>Hard to read</p></body></html>"
        )
        _, _, findings, _, _ = lint_source(html, check_contrast=True)
        self.assertIn("a11y.low-contrast", {f.rule for f in findings})


class Cli(unittest.TestCase):
    def run_cli(self, *args, cwd: Path = ROOT):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=cwd,
            capture_output=True,
            text=True, encoding="utf-8",
        )

    def test_clean_passes_with_default_85_threshold(self):
        proc = self.run_cli("examples/clean-landing.html", "--check-contrast")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("PASS", proc.stdout)

    def test_slop_fails_exit_1(self):
        proc = self.run_cli("examples/slop-landing.html")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("FAIL", proc.stdout)

    def test_json_output_schema(self):
        proc = self.run_cli("examples/slop-landing.html", "--json")
        data = json.loads(proc.stdout)
        self.assertEqual(data["tool"], "slop_lint")
        self.assertEqual(data["version"], "3.0.1")
        self.assertEqual(data["min_score"], 85.0)
        self.assertFalse(data["passed"])
        self.assertIn("file_scores", data)
        self.assertTrue(data["findings"])
        for key in ("rule", "category", "severity", "file", "line", "hint", "points"):
            self.assertIn(key, data["findings"][0])

    def test_markdown_and_sarif_output(self):
        md = self.run_cli("examples/slop-landing.html", "--format", "markdown")
        self.assertEqual(md.returncode, 1)
        self.assertIn("## anti-slop-web 3.0.1 - FAIL", md.stdout)
        self.assertIn("| File | Line | Severity |", md.stdout)

        sarif = self.run_cli("examples/slop-landing.html", "--format", "sarif")
        self.assertEqual(sarif.returncode, 1)
        parsed = json.loads(sarif.stdout)
        self.assertEqual(parsed["version"], "2.1.0")
        self.assertTrue(parsed["runs"][0]["results"])
        self.assertTrue(parsed["runs"][0]["tool"]["driver"]["rules"])

    def test_config_file_loading(self):
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            (tdir / ".sloplint.json").write_text(
                json.dumps({"disable": ["css.purple"], "min_score": 90}),
                encoding="utf-8",
            )
            page = tdir / "brand.html"
            page.write_text(
                '<html lang="en"><head><title>Grape Co</title></head>'
                '<body class="bg-purple-600"><h1>Grape jam</h1><p>Made in Malang.</p></body></html>',
                encoding="utf-8",
            )
            proc = self.run_cli(str(page), "--json")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            data = json.loads(proc.stdout)
            self.assertEqual(data["score"], 100.0)
            self.assertEqual(data["suppressed"], 1)

    def test_list_rules_and_missing_path(self):
        proc = self.run_cli("--list-rules")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("copy.lorem", proc.stdout)
        self.assertIn("a11y.lang", proc.stdout)
        self.assertIn("Total rules:", proc.stdout)

        miss = self.run_cli("does-not-exist.html")
        self.assertEqual(miss.returncode, 2)




class SkillIntegrity(unittest.TestCase):
    def test_skill_md_frontmatter_hygiene_and_links(self):
        import re
        skill_path = ROOT / "SKILL.md"
        text = skill_path.read_text(encoding="utf-8")
        lines = text.splitlines()
        self.assertLessEqual(len(lines), 500)
        self.assertEqual(text.count("—"), 0, "Avoid em-dashes in SKILL.md")
        self.assertEqual(text.count("–"), 0, "Avoid en-dashes in SKILL.md")
        m_name = re.search(r"^name:\s*(.+)$", text, re.M)
        m_desc = re.search(r"^description:\s*(.+)$", text, re.M)
        self.assertIsNotNone(m_name)
        self.assertIsNotNone(m_desc)
        self.assertRegex(m_name.group(1).strip(), r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(m_desc.group(1).strip()), 1024)
        # Blank line before every list
        for i in range(1, len(lines)):
            cur, prev = lines[i], lines[i - 1]
            is_list = bool(re.match(r"^\s*(- |\d+\. )", cur))
            prev_is_list = bool(re.match(r"^\s*(- |\d+\. )", prev))
            if is_list and not prev_is_list and prev.strip() != "" and not prev.startswith("---"):
                self.fail(f"Missing blank line before list at line {i + 1}: {cur}")
        # Every relative markdown link resolves
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            resolved = (skill_path.parent / target.split("#")[0]).resolve()
            self.assertTrue(resolved.exists(), f"Broken SKILL.md link: {target}")

    def test_reference_markdown_relative_links_resolve(self):
        import re
        for md in (ROOT / "references").glob("*.md"):
            txt = md.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)]+)\)", txt):
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                resolved = (md.parent / target.split("#")[0]).resolve()
                self.assertTrue(resolved.exists(), f"Broken link in {md.name}: {target}")





    def test_readme_and_i18n_relative_links_and_images_resolve(self):
        import re
        targets = [ROOT / "README.md", ROOT / "docs" / "before-after.md", *sorted((ROOT / "docs" / "i18n").glob("README.*.md"))]
        self.assertGreaterEqual(len(targets), 6)
        for md in targets:
            txt = md.read_text(encoding="utf-8")
            # Markdown links
            for target in re.findall(r"\]\(([^)]+)\)", txt):
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                resolved = (md.parent / target.split("#")[0]).resolve()
                self.assertTrue(resolved.exists(), f"Broken link in {md.relative_to(ROOT)}: {target}")
            # HTML <img src="...">
            for src in re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', txt):
                if src.startswith(("http://", "https://", "data:")):
                    continue
                resolved = (md.parent / src).resolve()
                self.assertTrue(resolved.exists(), f"Broken img src in {md.relative_to(ROOT)}: {src}")

    def test_github_yaml_files_parse_cleanly(self):
        try:
            import yaml  # type: ignore
        except ImportError:
            self.skipTest("PyYAML not installed in stdlib-only environment")
        ymls = [ROOT / "action.yml", ROOT / "assets" / "github-deploy-vercel.yml", *sorted((ROOT / ".github").rglob("*.yml"))]
        self.assertGreaterEqual(len(ymls), 6)
        for y in ymls:
            with y.open("r", encoding="utf-8") as fh:
                parsed = yaml.safe_load(fh)
            self.assertIsInstance(parsed, dict, f"Invalid YAML object in {y}")



    def test_custom_svg_icons_are_valid_and_anti_slop(self):
        import xml.etree.ElementTree as ET
        icons_root = ROOT / "assets" / "icons"
        families = ("mono-line", "solid-geometric", "hairline-editorial", "duotone-ink")
        banned_tokens = ("#7c3aed", "#8b5cf6", "#a855f7", "#ec4899", "linearGradient", "radialGradient")
        family_count = 0
        for fam in families:
            svgs = sorted((icons_root / fam).glob("*.svg"))
            self.assertEqual(len(svgs), 12, f"{fam} should have 12 icons")
            for p in svgs:
                raw = p.read_text(encoding="utf-8")
                root_el = ET.fromstring(raw)
                self.assertTrue(root_el.tag.endswith("svg"))
                self.assertEqual(root_el.attrib.get("viewBox"), "0 0 24 24", str(p))
                self.assertEqual(root_el.attrib.get("aria-hidden"), "true", str(p))
                self.assertIn("currentColor", raw, str(p))
                for tok in banned_tokens:
                    self.assertNotIn(tok.lower(), raw.lower(), f"Banned token {tok} in {p}")
                family_count += 1
        self.assertEqual(family_count, 48)

        brand_svgs = sorted((icons_root / "brand").glob("*.svg"))
        self.assertEqual(len(brand_svgs), 3)
        for p in brand_svgs:
            ET.fromstring(p.read_text(encoding="utf-8"))

        sprite = icons_root / "sprite-mono-line.svg"
        self.assertTrue(sprite.is_file())
        sp_el = ET.fromstring(sprite.read_text(encoding="utf-8"))
        symbols = [el for el in sp_el if el.tag.endswith("symbol")]
        self.assertEqual(len(symbols), 12)


class RedesignPreservation(unittest.TestCase):
    def run_cli(self, *args, cwd: Path = ROOT):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=cwd,
            capture_output=True,
            text=True, encoding="utf-8",
        )

    def test_before_on_slop_page_writes_snapshot_and_exits_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            snap = Path(tmp) / "before.json"
            proc = self.run_cli("examples/slop-landing.html", "--before", str(snap), "--json")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(snap.is_file())
            data = json.loads(snap.read_text(encoding="utf-8"))
            self.assertEqual(data["kind"], "redesign_snapshot")
            # Dead href="#" links must be excluded from real links inventory
            self.assertEqual(data["inventory"]["links"], [])
            self.assertGreaterEqual(data["counts"]["headings"], 1)
            self.assertTrue(data["inventory"]["file_hashes"])

    def test_kept_passes_when_wiring_preserved_and_copy_rewritten(self):
        old_html = """<!DOCTYPE html>
        <html lang="en"><head><title>React App</title></head><body>
          <main id="main">
            <h1>Supercharge your seamless workflow</h1>
            <a href="#">Dead link to remove</a>
            <a href="/pricing">Pricing</a>
            <a href="mailto:hello@clinic.id">Email</a>
            <form action="/api/roster" method="post" onsubmit="return sendRoster(event)">
              <label for="em">Email</label>
              <input id="em" name="email" type="email">
              <input type="hidden" name="csrf_token" value="abc">
              <button type="submit">Get started</button>
            </form>
          </main>
        </body></html>"""
        new_html = """<!DOCTYPE html>
        <html lang="en"><head><meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Roster - clinic scheduling</title></head><body>
          <main id="main">
            <h1>Build next month's clinic shifts in 20 minutes.</h1>
            <nav><a href="/pricing">Rates</a> <a href="mailto:hello@clinic.id">hello@clinic.id</a></nav>
            <form action="/api/roster" method="post" onsubmit="return sendRoster(event)">
              <label for="em">Clinic email</label>
              <input id="em" name="email" type="email">
              <input type="hidden" name="csrf_token" value="xyz">
              <button type="submit">Send January CSV</button>
            </form>
          </main>
        </body></html>"""
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            page = t / "index.html"
            snap = t / ".slop-before.json"
            page.write_text(old_html, encoding="utf-8")
            b = self.run_cli(str(page), "--before", str(snap))
            self.assertEqual(b.returncode, 0, b.stderr)

            page.write_text(new_html, encoding="utf-8")
            k = self.run_cli(str(page), "--kept", str(snap), "--json")
            self.assertEqual(k.returncode, 0, k.stdout + k.stderr)
            res = json.loads(k.stdout)
            pres = res["preservation"]
            self.assertTrue(pres["passed"])
            self.assertEqual(pres["blocking_count"], 0)
            self.assertGreater(pres["score_delta"], 0)
            # Heading rewrite noted as warning, not failure
            self.assertTrue(any("heading" in w.lower() for w in pres["warnings"]))

    def test_kept_fails_when_real_link_input_form_handler_or_id_dropped(self):
        before_html = """<!DOCTYPE html><html lang="en"><head><title>App</title></head><body>
          <main id="app-root">
            <h1>Clinic roster</h1>
            <section id="pricing"><a href="/checkout">Pay</a></section>
            <form action="/submit" method="post" onsubmit="saveData()">
              <label for="staff">Staff</label>
              <input id="staff" name="staff_count" type="number">
              <button type="button" hx-post="/api/ping">Ping</button>
            </form>
          </main></body></html>"""
        after_html = """<!DOCTYPE html><html lang="en"><head><title>App</title></head><body>
          <main id="app-root">
            <h1>Clinic roster</h1>
            <p>Redesigned page that accidentally deleted everything functional.</p>
          </main></body></html>"""
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            p = t / "page.html"
            snap = t / "snap.json"
            p.write_text(before_html, encoding="utf-8")
            self.run_cli(str(p), "--before", str(snap))

            p.write_text(after_html, encoding="utf-8")
            proc = self.run_cli(str(p), "--kept", str(snap), "--json")
            self.assertEqual(proc.returncode, 1)
            pres = json.loads(proc.stdout)["preservation"]
            self.assertFalse(pres["passed"])
            self.assertEqual([x["href"] for x in pres["missing"]["links"]], ["/checkout"])
            self.assertEqual([x["key"] for x in pres["missing"]["forms"]], ["POST /submit"])
            self.assertEqual([x["key"] for x in pres["missing"]["inputs"]], ["input[staff_count]"])
            h_keys = {x["key"] for x in pres["missing"]["handlers"]}
            self.assertIn("onsubmit=saveData()", h_keys)
            self.assertIn("hx-post=/api/ping", h_keys)
            self.assertEqual([x["id"] for x in pres["missing"]["ids"]], ["pricing"])

    def test_allow_drop_and_ignore_ids(self):
        before_html = """<!DOCTYPE html><html lang="en"><head><title>App</title></head><body>
          <main><section id="old-sec"><h1>App</h1><a href="/legacy-v1">Old</a><a href="/docs">Docs</a></section></main>
        </body></html>"""
        after_html = """<!DOCTYPE html><html lang="en"><head><title>App</title></head><body>
          <main><section id="new-sec"><h1>App</h1><a href="/docs">Docs</a></section></main>
        </body></html>"""
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            p = t / "page.html"
            snap = t / "snap.json"
            p.write_text(before_html, encoding="utf-8")
            self.run_cli(str(p), "--before", str(snap))
            p.write_text(after_html, encoding="utf-8")

            fail = self.run_cli(str(p), "--kept", str(snap))
            self.assertEqual(fail.returncode, 1)

            ok = self.run_cli(
                str(p), "--kept", str(snap), "--allow-drop", "/legacy-*", "--ignore-ids", "--json"
            )
            self.assertEqual(ok.returncode, 0, ok.stdout)
            pres = json.loads(ok.stdout)["preservation"]
            self.assertEqual(len(pres["allowed_drops"]), 1)

    def test_strict_headings_fails_when_heading_text_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            p = t / "page.html"
            snap = t / "snap.json"
            p.write_text('<html lang="en"><head><title>A</title></head><body><h1>Old Heading</h1></body></html>')
            self.run_cli(str(p), "--before", str(snap))
            p.write_text('<html lang="en"><head><title>A</title></head><body><h1>New Heading</h1></body></html>')
            ok = self.run_cli(str(p), "--kept", str(snap))
            self.assertEqual(ok.returncode, 0)
            bad = self.run_cli(str(p), "--kept", str(snap), "--strict-headings")
            self.assertEqual(bad.returncode, 1)

    def test_kept_only_ignores_lint_score(self):
        slop_html = '<html lang="en"><head><title>React App</title></head><body><h1>Lorem ipsum supercharge</h1><a href="/buy">Buy</a></body></html>'
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            p = t / "page.html"
            snap = t / "snap.json"
            p.write_text(slop_html, encoding="utf-8")
            self.run_cli(str(p), "--before", str(snap))
            proc = self.run_cli(str(p), "--kept", str(snap), "--kept-only")
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_jsx_vue_svelte_handlers_tracked(self):
        before_tsx = """export function Form() {
          return (
            <form action="/api/save" onSubmit={handleSave}>
              <input name="clinic" />
              <button onClick={openModal}>Open</button>
            </form>
          );
        }"""
        after_tsx = """export function Form() {
          return (
            <form action="/api/save">
              <input name="clinic" />
              <button>Open</button>
            </form>
          );
        }"""
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            p = t / "Form.tsx"
            snap = t / "snap.json"
            p.write_text(before_tsx, encoding="utf-8")
            self.run_cli(str(p), "--before", str(snap))
            p.write_text(after_tsx, encoding="utf-8")
            proc = self.run_cli(str(p), "--kept", str(snap), "--json")
            self.assertEqual(proc.returncode, 1)
            h_keys = {x["key"] for x in json.loads(proc.stdout)["preservation"]["missing"]["handlers"]}
            self.assertIn("onsubmit=handleSave", h_keys)
            self.assertIn("onclick=openModal", h_keys)

    def test_suppression_delta_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            p = t / "page.html"
            snap = t / "snap.json"
            p.write_text('<html lang="en"><head><title>Locks</title></head><body><h1>Door</h1><p>Unlock fast.</p></body></html>')
            self.run_cli(str(p), "--before", str(snap))
            p.write_text(
                '<html lang="en"><head><title>Locks</title></head><body><h1>Door</h1>\n'
                '<!-- slop-ignore-next-line: copy.unlock -->\n<p>Unlock fast.</p></body></html>',
                encoding="utf-8",
            )
            proc = self.run_cli(str(p), "--kept", str(snap), "--json")
            self.assertEqual(proc.returncode, 0)
            pres = json.loads(proc.stdout)["preservation"]
            self.assertEqual(pres["suppression_delta"], 1)
            self.assertTrue(any("suppression" in w.lower() for w in pres["warnings"]))

    def test_markdown_and_sarif_include_dropped_items(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            p = t / "page.html"
            snap = t / "snap.json"
            p.write_text('<html lang="en"><head><title>App</title></head><body><h1>App</h1><a href="/billing">Billing</a></body></html>')
            self.run_cli(str(p), "--before", str(snap))
            p.write_text('<html lang="en"><head><title>App</title></head><body><h1>App</h1></body></html>')

            md = self.run_cli(str(p), "--kept", str(snap), "--format", "markdown")
            self.assertEqual(md.returncode, 1)
            self.assertIn("Redesign preservation check - FAIL", md.stdout)
            self.assertIn("/billing", md.stdout)

            sarif = self.run_cli(str(p), "--kept", str(snap), "--format", "sarif")
            self.assertEqual(sarif.returncode, 1)
            parsed = json.loads(sarif.stdout)
            self.assertEqual(parsed["version"], "2.1.0")
            r_ids = {r["ruleId"] for r in parsed["runs"][0]["results"]}
            self.assertIn("redesign.dropped-link", r_ids)

    def test_before_and_kept_mutually_exclusive(self):
        proc = self.run_cli("examples/clean-landing.html", "--before", "a.json", "--kept", "b.json")
        self.assertEqual(proc.returncode, 2)
        proc2 = self.run_cli("examples/clean-landing.html", "--kept-only")
        self.assertEqual(proc2.returncode, 2)
        proc3 = self.run_cli("examples/clean-landing.html", "--kept", "nonexistent-snap.json")
        self.assertEqual(proc3.returncode, 2)


if __name__ == "__main__":
    unittest.main()
