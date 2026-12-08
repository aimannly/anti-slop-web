## [2.5.0] - 2026-12-08

### CI, Compatibility & Packaging
- **Python 3.11–3.14 support:** Lowered `requires-python` to `>=3.11` (avoiding EOL 3.10) and removed Python 3.15 from `.github/workflows/ci.yml` so `actions/setup-python@v5` runs green without prerelease flags. Updated `pyproject.toml`, badges, `README.md`, `SKILL.md`, and `skills/vercel-gated-deploy/SKILL.md`.
- **Portable `vercel-gated-deploy` paths:** Replaced hardcoded `../../scripts/deploy_vercel.py` references with `${ANTI_SLOP_ROOT:-.}/scripts/deploy_vercel.py` and documented the expected repository layout in `compatibility`.
- **Adaptive dark/light README icons & native GitHub CI badge:** Switched to `<picture>` dark/light brand badges and GitHub's native workflow status badge.

### Linter Rules & Holdout Corpus
- **New & upgraded rules (`72` lint rules + `6` redesign rules):**
  - Added `copy.mission-transform` (*"mission to transform / revolutionize / disrupt"*).
  - Added `copy.future-of-work` (*"future of work / productivity / collaboration"*).
  - Fixed `proof.stars` so even a single contiguous or spaced five-star glyph row (`★★★★★`, `★ ★ ★ ★ ★`, `<span>★</span> ...`) triggers (`count_over=0`).
  - Added `proof.first-name-testimonial` catching five-star testimonials attributed only to a first name or generic role (*"— Sarah"*, *"— Alex, CEO"*) while sparing full named customer + organization attributions.
- **Expanded benchmark corpus:** Added 24 unseen holdout pages (`12` clean + `12` slop) to `tests/corpus/` (40 files total) and added `--min-f1` / `--strict` flags to `scripts/eval_corpus.py`.

## [2.4.0] - 2026-12-08

### Architecture & Skill Hygiene
- **Modularized `scripts/slop_lint.py`:** Refactored the 3,044-line monolith into `scripts/slop_lint_pkg/` (`models.py`, `rules_copy.py`, `rules_visual.py`, `parser.py`, `checks.py`, `redesign.py`, `reporters.py`, `cli.py`) behind a 53-line backwards-compatible CLI facade (`scripts/slop_lint.py`).
- **Decoupled Vercel deployment:** Moved deployment instructions into a dedicated optional companion skill (`skills/vercel-gated-deploy/SKILL.md`) so routine UI/design prompts do not trigger deployment context.
- **Tightened `SKILL.md` frontmatter:** Replaced the feature-heavy description with a concise trigger-focused description and added explicit `compatibility` metadata (Python 3.12+ offline stdlib; Node.js 18+ / Vercel CLI only for the separate deploy skill).
- **One-command `OWNER` setup:** Added `scripts/init_repo.py` (`--owner`, `--dry-run`, `--check`) so template placeholders are replaced cleanly before publishing.

### Linter & Benchmark Upgrades
- **Closed 4 reported linter loopholes:**
  - `css.glow` now detects `filter: drop-shadow(0 0 Npx ...)` and Tailwind arbitrary `drop-shadow-[0_0_Npx_...]` / `shadow-[0_0_Npx_...]` in addition to `box-shadow`.
  - `css.purple` now detects `pink-(400|500|600|700)`, fuchsia/pink `rgb()`/`rgba()` values, and reports all distinct offending color stops on the same gradient line (e.g., `#7c3aed`, `#ec4899`, `#d946ef`).
  - Added `copy.synergy` and `copy.reimagined` rules (`69` lint rules + `6` redesign preservation rules total).
  - Documented intentional count thresholds (`css.glass > 1`, `css.radius > 3`, `css.center > 5`) directly in rule messages, `--list-rules` (`[threshold: >N]`), and `README.md`.
- **Anti-circular benchmark corpus:** Added 16 labeled fixtures in `tests/corpus/{clean,slop}/` plus `scripts/eval_corpus.py` (`make eval-corpus`) to measure Precision, Recall, F1, FPR, and FNR (extensible with users' own saved real-world pages).
- **Verified reference accuracy:** Removed duplicate VoltAgent URL in `references/github-references.md` (exact 17 unique GitHub URLs enforced by unit test) and reframed `references/reference-sites.md` honestly as directional case studies without unverifiable DOM pixel/gradient counts.

# Changelog

## 2.3.0 - 2026-12-08

### Added
- **Automated lint-gated Vercel deployment (`scripts/deploy_vercel.py` + `references/vercel-deploy.md`):**
  - Enforces `slop_lint.py --min-score 85 --check-contrast` (and optional `--kept` snapshot) before touching Vercel.
  - Auto-detects framework (`Next.js`, `Vite`, `Astro`, `SvelteKit`, `Nuxt`, `Create React App`, `Static HTML`).
  - Automatically infers a clean kebab-case project slug (`https://<slug>.vercel.app`) from `<title>`, `<h1>`, `package.json`, or directory name when `--name` and `--domain` are omitted.
  - Supports optional `--domain <hostname>` (+ `--with-www`) running `vercel domains add` + `vercel domains verify` and printing accurate project-specific DNS instructions (`A` / `CNAME` / `TXT`, preserving email `MX` records).
  - Includes `--doctor` readiness check, offline `--dry-run`, `--write-config` (static security headers + `cleanUrls`), sensitive-file warning (`.env`, `*.pem`, `*.key`), and strict `VERCEL_TOKEN` masking.
- **Starter deploy templates:** `assets/vercel.static.json` and `assets/github-deploy-vercel.yml`.
- **Unit tests (`tests/test_deploy_vercel.py`):** 9 offline tests covering auto-slugging, domain validation, framework detection, DNS guidance, secret masking, slop blocking, and CLI usage errors.

### Updated
- **`README.md` (flagship overhaul, English-only root + 5 translations in `docs/i18n/`):** added centered brand logo lockup, badge strip, quick-nav links, all 3 side-by-side Before -> After visual comparisons inline, Mermaid pipeline diagram, comparison table vs default AI prompting, collapsible CLI sample output, SVG icon specimen showcase, Vercel auto-deploy section, FAQ, and roadmap.
- **`SKILL.md`:** added Step 7 (Deploy to Vercel) with user preparation checklist, auto-subdomain vs custom-domain rules, and security guardrails.

## 2.2.0 - 2026-12-08

### Added
- **Redesign preservation snapshots (`--before` / `--kept`):** inspired by `nutlope/hallmark` and `flamehaven01/ai-slop-detector`, `scripts/slop_lint.py` now records and verifies real functional wiring across redesigns:
  - `--before <file.json>`: saves baseline score, SHA-256 file hashes, real `<a href>` links (excluding dead `#`/empty links), `<form>` actions/IDs, `<input>`/`<textarea>`/`<select>` fields, event handlers (HTML `on*`, React `onClick`/`onSubmit`/`onChange`/`onInput`, Vue `@click`/`@submit`, Svelte `on:click`/`on:submit`, HTMX `hx-*`), structural/referenced `#id` anchors, and `h1`-`h3` headings. Always exits `0` so baseline capture works in shell chains.
  - `--kept <file.json>`: fails with exit code `1` if any real link, form, input, handler, or anchor `#id` disappeared during redesign, while reporting `score_delta`, `findings_delta`, and `suppression_delta` (flagging newly added `slop-ignore` comments).
  - Companion flags: `--allow-drop <pattern>` (repeatable globs for intentional removals), `--strict-headings`, `--ignore-ids`, and `--kept-only`.
  - Full integration across `text`, `json`, `markdown` (Before/After PR tables), and `sarif` (`redesign.dropped-*` rule IDs), plus summary listing in `--list-rules`.
- **Expanded JSX/TSX handler parsing:** `_preprocess_jsx()` now preserves `onClick`, `onSubmit`, `onChange`, and `onInput` handler expressions before stripping JS braces.
- **GitHub-ready repository pack & multi-language README:** upgraded root `README.md` (English only, badges, language switcher), added 5 full translations under `docs/i18n/` (`id`, `zh-CN`, `ja`, `es`, `ko`), reusable composite `action.yml` GitHub Action, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `AGENTS.md`, `.editorconfig`, PR template, YAML Issue Forms (`bug_report`, `false_positive`, `new_rule`, `config`), `.github/dependabot.yml`, and automated tag-based `.github/workflows/release.yml`.
- **Visual Before & After showcase (`docs/before-after.md`):** added 3 side-by-side comparison banners (`before-after-clinic.png`, `before-after-bengkel-id.png`, `before-after-devtool.png`), full desktop renders, and a third clean benchmark page (`examples/clean-devtool.html`, Kit C Cool Chalk & Cobalt, 100.0/100).
- **Custom non-slop SVG icon system (`assets/icons/` + `references/icon-system.md`):** added 48 bespoke 24x24 SVG icons across 4 styles (`mono-line`, `solid-geometric`, `hairline-editorial`, `duotone-ink`), 3 architectural chamfered brand marks (`assets/icons/brand/`), `sprite-mono-line.svg`, visual specimen `docs/icon-specimen.png`, and XML/anti-slop automated validation tests.
- **Unit test & CI coverage:** added 10 preservation snapshot tests and a `--before` / `--kept` gate in `.github/workflows/ci.yml`.

## 2.1.0 - 2026-12-08

### Added
- **`references/inspiration-sources.md`:** 22 verified live websites for AI agents to study and adapt, grouped across `DESIGN.md` directories (`getdesign.md`, `impeccable.style`), curated galleries (`Minimal Gallery`, `One Page Love`, `Unsection`, `Land-book`, `Godly`, `siteInspire`, `Awwwards`, `Refero`, `21st.dev`, `The Component Gallery`), public design systems (`GOV.UK`, `GitHub Primer`, `Shopify Polaris`, `IBM Carbon`), and typography/layout/UX resources (`Practical Typography`, `Utopia`, `Every Layout`, `Inclusive Components`, `Laws of UX`, `Fontshare`), complete with a 4-step **Study -> Extract -> Adapt** protocol and originality/clone rules.
- **`references/github-references.md`:** 17 verified open-source GitHub repositories related to anti-slop AI web design (`pbakaus/impeccable`, `nutlope/hallmark`, `AntonioCardenas/unmistakable`, `nextlevelbuilder/ui-ux-pro-max-skill`, `leonxlnx/taste-skill`, `Krirox/anti-ai-slop-skills`, `vijay2411/Anti-Slop-FrontEnd`, `aladicf/better-web-ui`, `anthropics/skills`, `vercel-labs/web-interface-guidelines`, `vercel-labs/agent-skills`, `VoltAgent/awesome-design-md`, `VoltAgent/official-design-md`, `VoltAgent/awesome-claude-design`, plus companion code/prose scanners `scanaislop/aislop`, `flamehaven01/ai-slop-detector`, `antydizajn/ai-slop-detect`), pairing recipes, and concrete roadmap ideas.
- **`assets/design-md-template.md`:** 9-section `DESIGN.md` extraction template so agents capture measurable decisions from real websites before building.
- **Link-integrity unit test:** verifies every relative Markdown link inside `SKILL.md` resolves to an existing file in the repository and enforces `SKILL.md` frontmatter and punctuation hygiene.

### Updated
- **`SKILL.md`:** integrated the **Study -> Extract -> Adapt (`DESIGN.md`)** workflow in Step 3, added full UI state coverage reminder (`default`, `loading`, `empty`, `error`, `edge`), redesign preservation reminder in Mode B, and anti-rationalization guard under Gotchas.
- **`references/reference-sites.md`:** linked cross-references to `inspiration-sources.md` and `assets/design-md-template.md`.
- **`README.md`, `scripts/slop_lint.py`, `scripts/token_contrast.py`:** bumped version to `2.1.0`.

## 2.0.0 - 2026-12-08

### Critical bug fixes
- **Fixed `html.placeholder-img` never firing:** previously defaulted to `scope="text"`, so `<img src="https://placehold.co/...">` passed at 100/100. Implemented `_check_markup()` scanning `src`, `srcset`, `poster`, `data-src`, `data-bg`, and CSS `url(...)`.
- **Fixed Vue/Svelte/component false positives:** partial components no longer fail document-level rules (`a11y.lang`, `structure.title`, `structure.h1`, `structure.missing-main`). Added `--mode auto|document|component`.
- **Fixed CI exit-code assertion bug:** `.github/workflows/ci.yml` previously used `|| test $? -eq 1`, which silently passed if `slop-landing.html` exited with `0`.
- **Fixed vendor-prefix double counting:** `-webkit-background-clip: text` adjacent to `background-clip: text` (and `-webkit-backdrop-filter`) now collapse into a single finding.
- **Fixed CSS comment false positives:** `/* ... */` comments are stripped while preserving exact line numbers.
- **Fixed `--list-rules` drift:** unified registry covers every rule (`a11y.lang` and `copy.question-headline` were missing; `css.radius` severity/message mismatch fixed).
- **Fixed hardcoded `line=1` in count rules:** `css.radius`, `css.center`, `structure.dead-links`, and `copy.emoji` now report the exact line number of the first match.
- **Fixed `structure.dead-links` scanning HTML comments:** now uses parsed `<a>` tags, enforces zero dead links (`#`, `""`, `javascript:void(0)`), and adds `structure.broken-anchor` for missing in-page `#id` targets.
- **Fixed documentation threshold contradictions:** aligned default `--min-score` to `85.0` (was `80.0` in CLI vs `85` in `SKILL.md`), fixed `rubric.md` overlap at `13/16` (`13-16` now unambiguously Ship), and fixed typography scale wording (`7+ arbitrary sizes`).
- **Fixed `examples/clean-landing.html` defects:** raised `.off` contrast from `2.62:1` (FAIL) to `6.36:1` on `#fffdf7` (`5.78:1` on `#f5f2ea`), added `:focus-visible`, `@media (prefers-reduced-motion: reduce)`, skip link, visible wrapping mobile nav, `<th scope="col">`, ordered media queries largest-to-smallest, and added Saturday shift column so table hours math equals exact 40h/staff.
- **Removed shipped `__pycache__/*.pyc` binaries** from the archive.

### Major new features
- **Tailwind CSS utility detection:** catches `bg-purple-600`, `from-violet-500`, `bg-clip-text text-transparent`, `backdrop-blur-xl`, `rounded-3xl`, `shadow-purple-500/50`, and `text-center` directly in `class` / `className`.
- **JSX / TSX / Astro support:** scans `.jsx`, `.tsx`, and `.astro` files directly alongside HTML/CSS/SCSS/Less/Vue/Svelte.
- **Indonesian (`copy.id.*`) rule pack:** auto-activated via `lang="id"` or prose detection (`--lang auto|en|id|all`), including `copy.id.mixed-register` (`Anda` vs `kamu`).
- **WCAG 2.1 contrast auditor (`scripts/token_contrast.py`):** standalone CLI and integrated `--check-contrast` flag with `:root` `var()` resolution, alpha compositing, and nearest accessible hex suggestions (`--suggest`).
- **Config & inline suppressions:** `.sloplint.json` discovery, `--disable`, `--fail-on`, `--min-severity`, `--per-file`, and inline `slop-ignore` / `slop-ignore-next-line` / `slop-disable` comments.
- **Rich output formats:** added `--format markdown` (PR comments) and `--format sarif` (SARIF 2.1.0 for GitHub Code Scanning), plus per-file score summaries.
- **Expanded rule coverage:** 67 total rules across copy (EN/ID), visual (CSS + Tailwind), structure, proof, and a11y.
- **Calibrated `css.glass`:** `count_over=1` so a single subtle glass navigation bar is permitted as documented.
- **Docs-safe code skipping:** ignores `<code>`/`<pre>` text by default (`--lint-code` to opt in).
- **Skill & reference upgrades:** `references/design-tokens.md`, `references/page-types.md`, 22 patterns in `references/slop-patterns.md`, `assets/` templates, and `clean-landing-id.html` / `slop-landing-id.html` / `slop-tailwind.html`.

## 1.1.0

- Initial public release with `SKILL.md`, four reference guides, two example pages, `scripts/slop_lint.py`, and 15 unit tests.
