# Changelog

All notable changes to `anti-slop-web` are documented in this file.

## [3.0.1] - 2026-12-09

### Integrity, Reproducibility & Packaging Fixes
- **Corpus deduplication guard (`tests/corpus/`):** Verified `tests/corpus/{clean,slop}/` contains exactly `20` clean and `20` slop unique files (`40` total, `0` `holdout_*` files, `0` duplicate MD5 hashes) and added a regression unit test (`test_corpus_has_no_duplicates_or_holdout_files`) so duplicate fixtures cannot re-enter.
- **Reproducible 40-site real-world holdout & Known limitations (`scripts/fetch_realworld.py`, `tests/corpus_realworld/`, `README.md`):** Added `scripts/fetch_realworld.py` and committed 40 sanitized real external HTML snapshots (`28` English: 15 clean, 13 slop; `12` Indonesian: 6 clean, 6 slop) with full URLs, capture date (`2026-12-09`), scores, and per-rule logs in `tests/corpus_realworld/SOURCES.md` and `tests/corpus_realworld/EVAL_LOG.json`. Updated `README.md` with exact reproducible `make eval-realworld` metrics (`Combined F1 63.41%`, `EN F1 66.67%`, `ID F1 58.82%`) and a `## Known limitations` section detailing every false positive (`9/21` clean sites) and false negative (`6/19` JS-heavy slop sites).
- **v3 reference build parity (`examples/v3/`):** Added `1200x630` `og-image.png` social cards and full Open Graph / Twitter metadata (`og:title`, `og:description`, `og:type`, `og:url`, `og:image`, `twitter:card`) to both `service-bengkelcatat` and `tech-meterlab` (matching `api-provider-kirimhook`), verified by `test_v3_examples_all_have_og_image_and_meta_tags`. All 3 examples pass `slop_lint.py --facts --design --check-agent-read --check-contrast` at `100.0/100 (A)`.
- **Graceful optional browser gate (`scripts/browser_gate.py`, `pyproject.toml`):** Wrapped `selenium` imports in `try/except ImportError` and added binary discovery so missing `selenium`/Chromium/chromedriver exits cleanly with exit code `3` and an actionable install hint (`pip install "anti-slop-web[browser]"`) instead of a raw Python traceback (`test_browser_gate_graceful_exit_without_selenium`). Declared `[project.optional-dependencies] browser = ["selenium>=4.18"]` in `pyproject.toml`.
- **Windows & CI portability:** Fixed cross-drive `os.path.relpath` (`C:` vs `E:`) `ValueError` in `cli.py` and `translate_readme_deepl.py`, configured UTF-8 stdio across CLI scripts and `tests/test_*.py` subprocesses to prevent Windows `cp1252` `UnicodeEncodeError`, and guarded both Chromium unit tests with `@unittest.skipUnless` so CI runners without `selenium` pass cleanly.
- **Python 3.11 verification:** Verified green locally on **Python 3.11.2** (`118/118` unit tests OK with Chromium; `116 passed, 2 skipped, 0 failed` in no-selenium CI simulation). GitHub Actions CI matrix runs on Python `3.11`–`3.14` upon push (only Python `3.11` has been executed and verified green in this local release environment).

## [3.0.0] - 2026-12-09

### Architecture & Contracts (3-Layer Harness)
- **Approved Architecture (`docs/ARCHITECTURE_V3.md`):** Evolved from single-skill regex linting into a 3-layer fail-fast harness separating Filter, Visual Direction (`DESIGN.md`), and Factual Truth (`FACTS.md`).
- **Contract Templates (`contracts/`):** Added `FACTS.template.md` (6 factual blocks + `NOT YET AVAILABLE` + `DO NOT SAY`), `DESIGN.template.md` (binding `:root` CSS tokens + Brand Test + Dials `ENERGY/RHYTHM/MOTION`), and `SPRINT_CONTRACT.template.md` (pre-coding 4-dimension grading weights).
- **5 Modular Skills (`skills/`):** Split into `anti-slop-core`, `anti-slop-ui`, `anti-slop-copy`, `anti-slop-eval`, and `vercel-gated-deploy`, paired with human-curated Fail/Pass calibration anchors in `eval/anchors/` (including Gen-1 neon slop and Gen-2 sterile warm-paper Fail Anchors).

- **Verified Multi-Vertical Reference Builds (`examples/v3/`):** Bundled 3 Chromium-verified reference sites (`api-provider-kirimhook`, `service-bengkelcatat`, `tech-meterlab`) with `FACTS.md`, `DESIGN.md`, `index.html`, and `og-image.png`, and codified mobile code-scroll, tab fade hints, `>=44px` nav targets, `<=600px` stacked ARIA tables, font honesty, dark scrollbars, `<noscript>` fallbacks, and OG/Twitter metadata directly into `skills/anti-slop-{core,ui,copy,eval}/SKILL.md`.

### Programmatic Dealing & Layer 0–1 Deterministic Gates
- **Programmatic Dealer (`scripts/deal.py`):** Classifies 6 business kinds (`software`, `tech`, `gaming`, `product`, `service`, `place`), enforces 0 WebGL contexts for `place`/`service`/`product`, deals 1 of 11 tested hero layouts, 1–2 interactive moments, and 6 WCAG AA + APCA (`|Lc| >= 75` body) verified non-slop palettes.
- **Factual Grounding (`--facts FACTS.md`):** Added `scripts/slop_lint_pkg/facts_check.py` catching ungrounded metrics/prices, forbidden `DO NOT SAY` claims, and `NOT YET AVAILABLE: none` violations, with nested-safe `HTMLParser` support for explicitly labeled `data-sample="true"` preview blocks.
- **Token-Drift Guard (`--design DESIGN.md`):** Added `scripts/slop_lint_pkg/design_check.py` flagging CSS hex colors and primary fonts outside `:root` tokens declared in `DESIGN.md`.
- **Agent-Read & JSON-LD Parity (`--check-agent-read`):** Added `scripts/slop_lint_pkg/agent_read.py` catching empty JS-only SPA shells and JSON-LD `Product`/`Offer` price mismatches against initial static HTML.
- **Code Hygiene & Anti-Slopsquatting (`--check-code`):** Added `scripts/slop_lint_pkg/code_hygiene.py` detecting silent JS `catch {}` and Python AST `except: pass` error masking, missing `package.json` lockfiles, and unpinned `requirements.txt` entries.
- **APCA Perceptual Contrast (`scripts/token_contrast.py`):** Added pure-Python APCA 0.0.98G-4g (`apca_lc`, `apca_target`, `apca_pass`) alongside WCAG AA/AAA.
- **Real Headless Chromium Gate (`scripts/browser_gate.py`):** 5-viewport (`1440`, `1024`, `820`, `768`, `390`) overflow/console/a11y/live computed-style WCAG+APCA audit and temporal Before/During/After interaction verification with automatic CDP fallback in restricted sandboxes.
- **Copywriting & False-Positive Fixes:** Added EN/ID negative-parallelism and manufactured-hook rules (`copy.negative-parallelism`, `copy.manufactured-hook`, `copy.id.paralelisme-negatif`, `copy.id.pembuka-klise`) and fixed the `<label>` `"company name"` false positive in `copy.placeholder`.

### Real-World Calibration, Hardening & Critic-and-Fix Upgrades
- **Real-World Calibration (28 EN + 12 ID Live Sites):** Fixed production false positives in `parser.py`, `checks.py`, `rules_visual.py`, and `rules_copy.py` (`aria-hidden` honeypot inputs, labelled-link icons, interactive JS triggers, informational FAQ `<h2>?`, `animation: none`), achieving **PASS** on the strict 28-site English benchmark (`--min-score 85 --min-f1 0.85`: `F1 86.67%`, `100%` slop recall, `0` FN) and `100%` slop recall (`6/6`) on live Indonesian slop sites.
- **Vue SFC `<template>` Fix:** Fixed `_MarkupParser` skipping `<template>` copy on `.vue` single-file components (`test_vue_template_copy_is_scanned`).
- **Stealth-Slop Gate Closures:** Upgraded `design.token-drift-color`/`design.token-drift-font`, `code.js-empty-catch`, and `code.py-error-masking` to `critical`, and expanded/upgraded Gen-2 Indonesian `copy.id.paralelisme-negatif`, `copy.id.pembuka-klise`, and `copy.id.mixed-register` to `high` (`5/5` adversarial stealth-slop cases blocked).
- **Real User Critique & Mobile Geometry Gate (`scripts/browser_gate.py`, `SKILL.md`, `skills/anti-slop-eval/SKILL.md`):** Added `scrollIntoView({block: 'center', behavior: 'instant'})` before interaction clicks, plus mobile (`<=480px`) DOM geometry checks catching `<4px` edge-clipped elements, horizontally clipped tables/containers, and bloated sticky headers (`>14%` vh), paired with the 5-step Real User Critique & Non-Regression Fix Protocol (`test_browser_gate_catches_mobile_edge_clip`).
- **8 Three-Tier Typographic Pairings (`scripts/deal.py`, `skills/anti-slop-ui/SKILL.md`):** Expanded `FONT_PAIRINGS` to 8 distinct `--font-display` + `--font-sans` + `--font-mono` combinations with character-matched local fallbacks so generated sites avoid monotonous single-sans rendering even offline.
- **Verification Suite:** **115/115 unit tests OK** (`make check-all`), `40/40` synthetic corpus (`F1 100%`), `74/74` WCAG AA pairs PASS, Python 3.11 AST compatible.

## [2.6.0] - 2026-12-08

### Linter Rules (`77` lint rules + `6` redesign rules)
- **Expanded `proof.trusted-by`:** Now catches unsourced scale claims beyond `"trusted by"` — including `"Join 50,000+ happy customers worldwide"`, `"10,000+ teams"`, `"millions of users"`, and `"thousands of companies"` — with a sentence-level guard that skips claims anchored by a date/year, report/audit, named customer, or source URL.
- **New English copy buzzword rules:**
  - `copy.streamline` (`low`): catches `"streamline your workflow / process / operations"`.
  - `copy.bank-level` (`medium`): catches `"bank-level / bank-grade security"` unless a concrete standard (`SOC 2`, `ISO 27001`, `AES-256`, `TLS 1.3`, etc.) is cited in the same sentence.
  - `copy.lightning-fast` (`low`): catches `"lightning fast"` / `"blazing fast"` unless a measured latency or throughput figure (`18 ms`, `p95`, `GB/s`, etc.) is cited in the same sentence.
  - Extended `copy.one-stop` (`medium`) to catch `"all-in-one solution/tool/workspace/suite/app/hub"` in addition to `"all-in-one platform"` while sparing literal hardware phrases (e.g. `"all-in-one desktop PC"`).
- **Indonesian equivalents for v2.5.0 rules:**
  - `copy.id.misi-transformasi` (`medium`): catches `"misi kami mentransformasi ..."` / `"misi mengubah dunia"`.
  - `copy.id.masa-depan-kerja` (`medium`): catches `"masa depan kerja / produktivitas / kolaborasi"`.
  - Extended `proof.first-name-testimonial` to recognize Indonesian `"5/5 bintang"` / `"5 dari 5 bintang"` and generic Indonesian role labels (`Pemilik`, `Pendiri`, `Pengguna`, `Pelanggan`, `Manajer`, `Direktur`, `Karyawan`).

### Corpus Separation & Honest Evaluation
- **Renamed synthetic fixtures:** Renamed `tests/corpus/{clean,slop}/holdout_*` to `regression_*` and updated documentation so the 40-file `tests/corpus/` suite is accurately labeled as a **synthetic regression corpus** rather than a holdout set.
- **Real-world holdout scaffold (`tests/corpus_realworld/`):** Added `tests/corpus_realworld/{clean,slop}/`, an empty `tests/corpus_realworld/SOURCES.md` template, and `make eval-realworld`. **Note:** Real-world saved websites are **not yet populated** in this snapshot because it was built in an offline environment without network access; no synthetic pages were placed in `tests/corpus_realworld/`.

### CI, Documentation & Repo Metadata
- **Python 3.11 verification:** Added an explicit `python --version` log step in `.github/workflows/ci.yml` across the `["3.11", "3.12", "3.13", "3.14"]` matrix and a repository-wide `ast.parse(..., feature_version=(3, 11))` unit test covering every `.py` file. Verified locally on **Python 3.11.2**; GitHub Actions matrix (`3.11`–`3.14`) awaits push to GitHub.
- **Updated `docs/before-after.md` & `README.md`:** Bumped to `v2.6.0` and refreshed all example scores and finding counts from live linter output (`slop-landing.html`: `0.0/100`, 50 findings; `slop-landing-id.html`: `9.0/100`, 23 findings; `slop-tailwind.html`: `11.0/100`, 26 findings).
- **Repository settings guide:** Updated `pyproject.toml` description/keywords and added [`docs/REPO_SETTINGS.md`](docs/REPO_SETTINGS.md) with manual and `gh` CLI steps for GitHub About description, topics, and PR review.

## [2.5.0] - 2026-12-08

### CI, Compatibility & Packaging
- **Python 3.11–3.14 support:** Lowered `requires-python` to `>=3.11` (avoiding EOL 3.10) and removed Python 3.15 from `.github/workflows/ci.yml` so `actions/setup-python@v5` runs green without prerelease flags. Updated `pyproject.toml`, badges, `README.md`, `SKILL.md`, and `skills/vercel-gated-deploy/SKILL.md`.
- **Portable `vercel-gated-deploy` paths:** Replaced hardcoded `../../scripts/deploy_vercel.py` references with `${ANTI_SLOP_ROOT:-.}/scripts/deploy_vercel.py` and documented the expected repository layout in `compatibility`.
- **Adaptive dark/light README icons & native GitHub CI badge:** Switched to `<picture>` dark/light brand badges and GitHub's native workflow status badge.

### Linter Rules & Regression Corpus
- **New & upgraded rules (`72` lint rules + `6` redesign rules):**
  - Added `copy.mission-transform` (*"mission to transform / revolutionize / disrupt"*).
  - Added `copy.future-of-work` (*"future of work / productivity / collaboration"*).
  - Fixed `proof.stars` so even a single contiguous or spaced five-star glyph row (`★★★★★`, `★ ★ ★ ★ ★`, `<span>★</span> ...`) triggers (`count_over=0`).
  - Added `proof.first-name-testimonial` catching five-star testimonials attributed only to a first name or generic role (*"— Sarah"*, *"— Alex, CEO"*) while sparing full named customer + organization attributions.
- **Expanded synthetic regression corpus:** Added 24 synthetic regression pages (`12` clean + `12` slop) to `tests/corpus/` (40 files total) and added `--min-f1` / `--strict` flags to `scripts/eval_corpus.py`.

## [2.4.0] - 2026-12-08

### Architecture & Skill Hygiene
- **Modularized `scripts/slop_lint.py`:** Refactored the 3,044-line monolith into `scripts/slop_lint_pkg/` (`models.py`, `rules_copy.py`, `rules_visual.py`, `parser.py`, `checks.py`, `redesign.py`, `reporters.py`, `cli.py`) behind a 53-line backwards-compatible CLI facade (`scripts/slop_lint.py`).
- **Decoupled Vercel deployment:** Moved deployment instructions into a dedicated optional companion skill (`skills/vercel-gated-deploy/SKILL.md`) so routine UI/design prompts do not trigger deployment context.
- **Tightened `SKILL.md` frontmatter:** Replaced the feature-heavy description with a concise trigger-focused description and added explicit `compatibility` metadata.
- **One-command `OWNER` setup:** Added `scripts/init_repo.py` (`--owner`, `--dry-run`, `--check`) so template placeholders are replaced cleanly before publishing.

### Linter & Benchmark Upgrades
- **Closed 4 reported linter loopholes:**
  - `css.glow` now detects `filter: drop-shadow(0 0 Npx ...)` and Tailwind arbitrary `drop-shadow-[0_0_Npx_...]` / `shadow-[0_0_Npx_...]` in addition to `box-shadow`.
  - `css.purple` now detects `pink-(400|500|600|700)`, fuchsia/pink `rgb()`/`rgba()` values, and reports all distinct offending color stops on the same gradient line (e.g., `#7c3aed`, `#ec4899`, `#d946ef`).
  - Added `copy.synergy` and `copy.reimagined` rules (`69` lint rules + `6` redesign preservation rules total).
  - Documented intentional count thresholds (`css.glass > 1`, `css.radius > 3`, `css.center > 5`) directly in rule messages, `--list-rules` (`[threshold: >N]`), and `README.md`.
- **Synthetic regression benchmark:** Added 16 labeled fixtures in `tests/corpus/{clean,slop}/` plus `scripts/eval_corpus.py` (`make eval-corpus`) to measure Precision, Recall, F1, FPR, and FNR.
- **Verified reference accuracy:** Removed duplicate VoltAgent URL in `references/github-references.md` (exact 17 unique GitHub URLs enforced by unit test) and reframed `references/reference-sites.md` honestly as directional case studies without unverifiable DOM pixel/gradient counts.

## [2.3.0] - 2026-12-08

### Added
- **Automated lint-gated Vercel deployment (`scripts/deploy_vercel.py` + `references/vercel-deploy.md`):**
  - Enforces `slop_lint.py --min-score 85 --check-contrast` (and optional `--kept` snapshot) before touching Vercel.
  - Auto-detects framework (`Next.js`, `Vite`, `Astro`, `SvelteKit`, `Nuxt`, `Create React App`, `Static HTML`).
  - Automatically infers a clean kebab-case project slug (`https://<slug>.vercel.app`) from `<title>`, `<h1>`, `package.json`, or directory name when `--name` and `--domain` are omitted.
  - Supports optional `--domain <hostname>` (+ `--with-www`) running `vercel domains add` + `vercel domains verify` and printing accurate project-specific DNS instructions (`A` / `CNAME` / `TXT`, preserving email `MX` records).
  - Includes `--doctor` readiness check, offline `--dry-run`, `--write-config` (static security headers + `cleanUrls`), sensitive-file warning (`.env`, `*.pem`, `*.key`), and strict `VERCEL_TOKEN` masking.
- **Starter deploy templates:** `assets/vercel.static.json` and `assets/github-deploy-vercel.yml`.
- **Unit tests (`tests/test_deploy_vercel.py`):** 9 offline tests covering auto-slugging, domain validation, framework detection, DNS guidance, secret masking, slop blocking, and CLI usage errors.
- **Optional DeepL README translator (`scripts/translate_readme_deepl.py`):** zero-dependency helper with XML tag protection (`tag_handling="xml"`, `ignore_tags=["keep"]`) and 10 offline unit tests.

### Updated
- **`README.md`:** redesigned English-only root README with 5 translations under `docs/i18n/`, inline Before/After comparison images, SVG specimen showcase, and collapsible reference sections.

## [2.2.0] - 2026-12-08

### Added
- **Redesign preservation snapshots (`--before` / `--kept`):** records and verifies real `<a href>` links, `<form>` actions/IDs, `<input>`/`<textarea>`/`<select>` fields, event handlers (HTML `on*`, React, Vue, Svelte, HTMX), structural/referenced `#id` anchors, `h1`–`h3` headings, and `suppression_delta` across `text`, `json`, `markdown`, and `sarif`.
- **Expanded JSX/TSX handler parsing:** `_preprocess_jsx()` preserves `onClick`, `onSubmit`, `onChange`, and `onInput` handler expressions before stripping JS braces.
- **GitHub-ready repository pack & multi-language README:** added 5 translations under `docs/i18n/` (`id`, `zh-CN`, `ja`, `es`, `ko`), reusable composite `action.yml`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `AGENTS.md`, `.editorconfig`, PR template, YAML Issue Forms, `.github/dependabot.yml`, and `.github/workflows/release.yml`.
- **Visual Before & After showcase (`docs/before-after.md`):** 3 side-by-side comparison banners, full desktop renders, and `examples/clean-devtool.html` (Kit C Cool Chalk & Cobalt, 100.0/100).
- **Custom SVG icon system (`assets/icons/` + `references/icon-system.md`):** 48 bespoke 24×24 SVG icons across 4 styles, 3 brand marks, `sprite-mono-line.svg`, `docs/icon-specimen.png`, and automated SVG validation tests.

## [2.1.0] - 2026-12-08

### Added
- **`references/inspiration-sources.md`:** curated directory of 22 inspiration galleries, public design systems, and typography/layout resources with the 4-step **Study -> Extract -> Adapt** protocol.
- **`references/github-references.md`:** 17 open-source anti-slop web GitHub repositories and companion scanners.
- **`assets/design-md-template.md`:** 9-section `DESIGN.md` extraction template.
- **Link-integrity unit tests:** verifies relative Markdown links and frontmatter hygiene in `SKILL.md`.

## [2.0.0] - 2026-12-08

### Critical bug fixes
- Fixed `html.placeholder-img` never firing (`_check_markup()` now scans `src`, `srcset`, `poster`, `data-src`, `data-bg`, and CSS `url(...)`).
- Fixed Vue/Svelte/JSX/TSX partial component false positives (`--mode auto|document|component`).
- Fixed CI exit-code assertion bug, vendor-prefix double counting, CSS comment false positives, `--list-rules` drift, hardcoded `line=1` in count rules, HTML comment dead-link false positives, threshold contradictions (`--min-score 85.0`), and `examples/clean-landing.html` contrast/a11y/roster defects.

### Major new features
- Added Tailwind CSS utility detection, JSX/TSX/Astro support, Indonesian (`copy.id.*`) rule pack with mixed `Anda`/`kamu` detection, standalone WCAG 2.1 contrast auditor (`scripts/token_contrast.py`), `.sloplint.json` config, inline suppressions, `--format markdown` / `--format sarif`, and docs-safe `<code>`/`<pre>` skipping.

## [1.1.0] - unknown

- Initial public release with `SKILL.md`, four reference guides, two example pages, `scripts/slop_lint.py`, and 15 unit tests.

[3.0.0]: https://github.com/aimannly/anti-slop-web/compare/v2.6.0...v3.0.0
[2.6.0]: https://github.com/aimannly/anti-slop-web/compare/v2.5.0...v2.6.0
[2.5.0]: https://github.com/aimannly/anti-slop-web/compare/v2.4.0...v2.5.0
[2.4.0]: https://github.com/aimannly/anti-slop-web/compare/v2.3.0...v2.4.0
[2.3.0]: https://github.com/aimannly/anti-slop-web/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/aimannly/anti-slop-web/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/aimannly/anti-slop-web/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/aimannly/anti-slop-web/compare/v1.1.0...v2.0.0
[1.1.0]: https://github.com/aimannly/anti-slop-web/releases/tag/v1.1.0
