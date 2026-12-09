<div align="center">

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/icons/brand/anti-slop-badge-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/icons/brand/anti-slop-badge-moss.svg">
  <img src="assets/icons/brand/anti-slop-badge-moss.svg" width="64" height="64" alt="anti-slop-web">
</picture>

<h1>anti-slop-web</h1>

<p>
  <strong>Build websites that look designed, not generated.</strong><br>
  A 3-layer fail-fast harness for AI coding agents: programmatic design dealer,<br>
  81-rule HTML/CSS/Tailwind/Vue/Svelte/Astro/TSX linter, WCAG 2.1 + APCA contrast auditor,<br>
  real Headless Chromium 5-viewport gate, 5 modular skills, and redesign safety net.
</p>

<p>
  <a href="https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml"><img src="https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/release-v3.0.0-1d4ed8?style=flat-square" alt="Release v3.0.0"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%2B-1d4ed8?style=flat-square" alt="Python 3.11 to 3.14"></a>
  <a href="scripts/slop_lint.py"><img src="https://img.shields.io/badge/core_dependencies-0-1f5c45?style=flat-square" alt="Zero core dependencies"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-475569?style=flat-square" alt="MIT License"></a>
</p>

<p>
  <strong>English</strong> ·
  <a href="docs/i18n/README.id.md">Bahasa Indonesia</a> ·
  <a href="docs/i18n/README.zh-CN.md">简体中文</a> ·
  <a href="docs/i18n/README.ja.md">日本語</a> ·
  <a href="docs/i18n/README.es.md">Español</a> ·
  <a href="docs/i18n/README.ko.md">한국어</a>
</p>

</div>

<br>

## The difference

Ask an AI to *"build a modern landing page"* and you get one of two clichés: the **Gen-1 neon SaaS clone** (violet-to-pink gradients, frosted glass cards, *"Supercharge your seamless AI-powered workflow"*, dead `#` links, fake `50,000+` stats) or the **Gen-2 rebound clone** (warm beige, italic serif, and forest green stamped onto every industry with identical default sans fallback).

`anti-slop-web v3.0.0` replaces both defaults with a **3-layer contract & verification harness** — dealing a non-slop visual direction (`DESIGN.md`), locking factual truth (`FACTS.md`), linting static code offline, and verifying live pixels in Headless Chromium.

![Before and After: NusaKas POS v3.0.0 Critic & Fix — 0.0/100 to 100.0/100](docs/before-after-nusakas-v3.png)

<p align="center">
  <sub>
    <strong>v3.0.0 Live Critic &amp; Fix · NusaKas Indonesian POS</strong> —
    AI Slop (<code>0.0/100 F</code>, 30 findings, 4 WCAG / 7 APCA fails, 4 unlabeled inputs) →
    Redesigned with <code>deal.py</code> + <code>FACTS.md</code> + <code>browser_gate.py</code> (<code>100.0/100 A</code>, 33/33 live WCAG &amp; APCA, 100% wiring kept, 0 mobile edge-clip)
  </sub>
</p>

![Before and After: Clinic Staff Scheduling SaaS — 0.0/100 to 100.0/100](docs/before-after-clinic.png)

<p align="center">
  <sub>
    <strong>Case 1 · Clinic Scheduling SaaS (English · Kit A)</strong> —
    <a href="examples/slop-landing.html"><code>slop-landing.html</code></a> (0.0/100, 50 findings) →
    <a href="examples/clean-landing.html"><code>clean-landing.html</code></a> (100.0/100, 28/28 WCAG AA)
  </sub>
</p>

| Case 2 · Indonesian Workshop (`lang="id"`, Kit B) | Case 3 · Developer Webhook API (Tailwind, Kit C) |
|---|---|
| [![NotaBengkel Before and After](docs/before-after-bengkel-id.png)](docs/before-after.md#case-2-motorcycle-workshop--bengkel-bahasa-indonesia) | [![HookLog Before and After](docs/before-after-devtool.png)](docs/before-after.md#case-3-developer-webhook-api-tool-tailwind--english) |
| [`slop-landing-id.html`](examples/slop-landing-id.html) **9.5/100** → [`clean-landing-id.html`](examples/clean-landing-id.html) **100.0/100** | [`slop-tailwind.html`](examples/slop-tailwind.html) **19.0/100** → [`clean-devtool.html`](examples/clean-devtool.html) **100.0/100** |

Full copy diffs, full-page desktop renders, and reproduction commands live in [`docs/before-after.md`](docs/before-after.md), and three Chromium-verified v3.0.0 multi-vertical reference builds live in [`examples/v3/`](examples/v3).

## Honest benchmark & test results (v3.0.0)

Every number below comes directly from real test runs — **no cherry-picking, no inflated scores, and all real-world caveats disclosed openly**:

| Test Suite | Scope | Measured Result | Honest Caveats & Notes |
|---|---|---|---|
| **Strict Live English Web** | 28 real external websites (`15` clean, `13` slop) at `--min-score 85 --min-f1 0.85` | **PASS** · `F1 86.67%` · **Recall `100.00%`** (`13/13` slop caught, `0` FN) · Precision `76.47%` | `11/15` clean sites passed (`86.5–97.0`); `4/15` (`postgresql.org`, `buttondown.com`, `fly.io`, `plausible.io`) scored `64.0–83.5` due to real contrast, a11y, or marketing-copy flags (`FPR 26.67%`). |
| **Live Indonesian Web** | 12 real `.id`/`.co.id` sites (`6` clean commercial, `6` slop) | **Recall `100.00%`** (`6/6` slop caught, `0` FN) · `F1 66.67%` | All 6 Indonesian commercial comparison sites also scored `< 85` (`45.5–83.5`) because their live pages genuinely contain local marketing clichés, low contrast, or unlabeled inputs. |
| **Adversarial "Stealth Slop"** | 5 crafted bypass attempts (hallucinated metrics, token drift, empty SPA shell, silent `catch {}`, Gen-2 ID stealth copy) | **5/5 blocked (`rc=1`)** | Facts `55.0 D`, Token Drift `55.0 D`, SPA Shell `55.0 D`, Code Hygiene `55.0 D`, Gen-2 ID Copy `80.0 B`. |
| **Critic & Fix (Chromium 156)** | Full redesigns (`NusaKas` + live slop site) with `--before`/`--kept`, `--design`, `--facts`, and 5-viewport Chromium | **PASS** · `0.0 F → 100.0 A` & `41.5 F → 100.0 A` | `33/33` live WCAG & APCA contrast pass, `0` overflow, `0` mobile `<4px` edge-clip, `100%` wiring kept; sabotage dropping 1 link failed `--kept` (`rc=1`). |
| **Internal Suite (`make check-all`)** | Unit tests + 40-file synthetic regression corpus + WCAG AA + DeepL dry-run | **115/115 unit tests OK** · Corpus **40/40 (`F1 100%`)** · **74/74 WCAG AA PASS** | Verified on Python 3.11 AST; `tests/corpus/` is explicitly a synthetic regression suite, not an external holdout. |

## What's new in v3.0.0: the 3-layer harness

Instead of relying on regex alone, `v3.0.0` splits quality enforcement across three deterministic layers (see [`docs/ARCHITECTURE_V3.md`](docs/ARCHITECTURE_V3.md)):

| Layer | Component | What it enforces |
|---|---|---|
| **Layer 0 · Offline Static Gate** | `scripts/slop_lint.py` (`81` lint + `6` redesign rules) + `scripts/token_contrast.py` | Catches Gen-1 & Gen-2 EN/ID slop, `--facts FACTS.md` hallucination guard, `--design DESIGN.md` `:root` color/font token drift (`critical`), `--check-agent-read` SPA shell & JSON-LD parity, `--check-code` silent `catch {}` / `except: pass` (`critical`) & lockfile hygiene, Vue `<template>` scanning, plus WCAG 2.1 AA/AAA & **APCA 0.0.98G-4g** contrast. |
| **Layer 1 · Programmatic Dealer** | `scripts/deal.py` + `contracts/` (`DESIGN.md`, `FACTS.md`, `SPRINT_CONTRACT.md`) | Deterministic design direction across **6 business kinds** (`software`, `tech`, `gaming`, `product`, `service`, `place`), **11 hero layouts**, **6 APCA/WCAG-verified palettes**, and **8 three-tier typographic pairings** (`--font-display` + `--font-sans` + `--font-mono`) with character-matched local fallbacks so sites never collapse into one monotonous sans font. |
| **Layer 2 · Real Browser & Critique Gate** | `scripts/browser_gate.py` + 5 modular skills (`skills/anti-slop-{core,ui,copy,eval}`, `vercel-gated-deploy`) | Runs Headless Chromium across **5 viewports** (`1440`, `1024`, `820`, `768`, `390px`) checking live computed WCAG/APCA contrast, console errors, DOM mutation on click, **mobile `<4px` edge-clipping**, clipped tables/containers, and bloated mobile sticky headers (`>14%` vh) — backed by the **5-step Real User Critique & Non-Regression Protocol**. |

## Quickstart

### Install as an agent skill

This repository is a ready-to-use `SKILL.md` + modular `skills/` directory — no build step, no `pip install` for Layer 0–1, and no API keys.

```bash
# Claude Code (personal)
git clone https://github.com/aimannly/anti-slop-web.git ~/.claude/skills/anti-slop-web

# Claude Code (project-scoped)
git clone https://github.com/aimannly/anti-slop-web.git .claude/skills/anti-slop-web

# Cursor, Gemini, Codex CLI, Windsurf, OpenCode, or generic Agent Skills runners
git clone https://github.com/aimannly/anti-slop-web.git /path/to/workspace/skills/anti-slop-web
```

### Run the v3.0.0 CLI workflow

Core tools require **Python 3.11+** (tested on **Python 3.11–3.14**, standard library only). `browser_gate.py` optionally uses local Chromium + Selenium.

```bash
# 1. Deal a deterministic non-slop direction & write binding DESIGN.md
python3 scripts/deal.py --kind software --seed 42 --name "NusaKas" --write-design DESIGN.md

# 2. Run the full Layer 0 static gate (HTML/CSS/Tailwind/Vue/Svelte/Astro/JSX/TSX)
python3 scripts/slop_lint.py index.html \
  --design DESIGN.md \
  --facts FACTS.md \
  --check-contrast \
  --check-agent-read \
  --check-code

# 3. Audit WCAG 2.1 + APCA contrast and get the nearest accessible hex
python3 scripts/token_contrast.py examples/clean-landing.html --suggest
python3 scripts/token_contrast.py --pair "#a49e8f" "#fffdf7" --suggest

# 4. Run the real Headless Chromium 5-viewport + interaction + mobile geometry gate
python3 scripts/browser_gate.py index.html --click "#billing-toggle" --screenshots ./shots --json

# 5. Generate PR Markdown comments or GitHub Code Scanning SARIF
python3 scripts/slop_lint.py dist --format markdown
python3 scripts/slop_lint.py src --format sarif > slop.sarif
```

<details>
<summary><strong>Sample terminal output</strong></summary>

```text
$ python3 scripts/slop_lint.py examples/slop-landing.html --quiet
--------------------------------------------------------------------
FAIL  score 0.0/100 (F) · 1 file(s) · 156 words · 50 finding(s)
deductions: a11y -1.5, copy -45, proof -14, structure -14, visual -27
reasons: score below 85; 1 critical finding(s)

$ python3 scripts/slop_lint.py examples/clean-landing.html --check-contrast
anti-slop-web 3.0.0

No slop patterns found.
--------------------------------------------------------------------
PASS  score 100.0/100 (A) · 1 file(s) · 467 words · 0 finding(s)

$ python3 scripts/deal.py --kind software --seed 42 --name "NusaKas"
anti-slop-web dealer (software, seed=42)
  Palette : Workshop Steel & Signal Cobalt (workshop-steel-cobalt)
  Fonts   : "Fraunces", "Bitstream Charter", Georgia, serif | "Plus Jakarta Sans", "Carlito", system-ui, sans-serif | "JetBrains Mono", "Liberation Mono", ui-monospace, monospace
  Hero    : product — Full-width interactive product surface or live data table immediately above the fold.
```

</details>

## Redesign safety net

Before letting an agent redesign an existing page, snapshot its live wiring:

```bash
# 1. Capture baseline (exits 0 even on a 0/100 slop page)
python3 scripts/slop_lint.py site/ --before .slop-before.json

# 2. Redesign, then verify score + contrast + contracts + zero dropped links/inputs/handlers
python3 scripts/slop_lint.py site/ --kept .slop-before.json --design DESIGN.md --facts FACTS.md --check-contrast

# 3. Explicitly allow intentional removals (e.g., removing fabricated testimonials)
python3 scripts/slop_lint.py site/ --kept .slop-before.json --allow-drop "#testimoni"
```

`--kept` also tracks `suppression_delta` and warns if an agent tried to game the score by adding new `slop-ignore` comments.

## Custom SVG icon system

Every icon in [`assets/icons/`](assets/icons) sits on a clean 24×24 grid using `currentColor` across four styles (`mono-line`, `solid-geometric`, `hairline-editorial`, `duotone-ink`), plus three brand marks and [`sprite-mono-line.svg`](assets/icons/sprite-mono-line.svg). Usage patterns live in [`references/icon-system.md`](references/icon-system.md).

![Custom SVG icon specimen](docs/icon-specimen.png)

## Optional: lint-gated Vercel deploy

Deployment is separated into an optional companion skill ([`skills/vercel-gated-deploy/SKILL.md`](skills/vercel-gated-deploy/SKILL.md)) so everyday UI tasks stay lightweight. When you are ready to ship, `scripts/deploy_vercel.py` enforces `slop_lint.py --check-contrast` first, detects your framework (`Next.js`, `Vite`, `Astro`, `SvelteKit`, `Nuxt`, `Create React App`, or static HTML), and deploys to Vercel.

**One-time setup:** a Vercel account, `vercel login` (or `export VERCEL_TOKEN=...`), and Node.js 18+.

```bash
# Preview exact plan and run the lint gate offline
python3 scripts/deploy_vercel.py ./site --dry-run --prod

# Deploy with an auto-generated *.vercel.app subdomain
python3 scripts/deploy_vercel.py ./site --prod --write-config

# Deploy with a custom domain (+ www) and print project-specific DNS verification steps
python3 scripts/deploy_vercel.py ./site --prod --domain roster.id --with-www
```

Full DNS guidance (`A` / `CNAME` / `TXT`, email `MX` safety) and a GitHub Actions deploy template live in [`references/vercel-deploy.md`](references/vercel-deploy.md) and [`assets/github-deploy-vercel.yml`](assets/github-deploy-vercel.yml).

## GitHub Action

Gate pull requests with the bundled composite [`action.yml`](action.yml):

```yaml
name: anti-slop-check
on: [pull_request]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aimannly/anti-slop-web@v3.0.0
        with:
          paths: dist
          min-score: "85"
          check-contrast: "true"
          format: markdown
```

Pass `format: sarif` and `sarif-file: slop.sarif` to upload findings to GitHub Code Scanning.

## Run verification locally

```bash
make check-all       # 115 unit tests, example gates, 74 WCAG AA pairs, DeepL dry-run, 40-file corpus
make eval-corpus     # Precision, Recall, F1, FPR, and FNR on tests/corpus/ (synthetic regression)
make eval-realworld  # Precision, Recall, F1, FPR, and FNR on tests/corpus_realworld/ (external holdout)
```

## Reference details

<details>
<summary><strong>Configuration (<code>.sloplint.json</code>) &amp; inline suppressions</strong></summary>

Copy [`.sloplint.example.json`](.sloplint.example.json) to `.sloplint.json`:

```json
{
  "min_score": 85,
  "lang": "auto",
  "check_contrast": true,
  "per_file": false,
  "fail_on": "critical",
  "lint_code_blocks": false,
  "disable": ["css.purple"],
  "exclude": ["**/legacy/**", "**/vendor/**"],
  "severity_override": {
    "copy.ai-powered": "medium"
  }
}
```

Or suppress a single legitimate line in HTML, CSS (`/* slop-ignore: rule */`), or JS/JSX (`// slop-ignore-next-line: rule`):

```html
<!-- slop-ignore-next-line: copy.unlock -->
<p>Unlock the clinic front door with a PIN.</p>
```

</details>

<details>
<summary><strong>Scoring model &amp; intentional count thresholds</strong></summary>

Deductions scale by severity (`critical` 15, `high` 5, `medium` 3, `low` 1.5), capped per category:

| Category | Cap | What it catches |
|---|---|---|
| `copy` | 45 | EN/ID buzzwords, Gen-2 negative parallelism & manufactured hooks, Lorem ipsum, placeholders, generic CTAs, mixed `Anda`/`kamu`, rhetorical headlines |
| `visual` | 32 | Gradient text, violet/indigo/fuchsia/pink palettes (CSS & Tailwind), `DESIGN.md` color/font token drift (`critical`), `box-shadow`/`drop-shadow` glows, stacked glass, heavy radii |
| `structure` | 25 | Placeholder images, multiple `<h1>`, dead links, broken `#id` anchors, empty SPA shells, silent `catch {}` / `except: pass` (`critical`), missing `<main>` / viewport |
| `proof` | 16 | Unsourced *"trusted by thousands"*, `FACTS.md` ungrounded metrics & forbidden claims, uptime without a measured window, anonymous five-star rows |
| `a11y` | 18 | Missing `lang`/`alt`, empty controls, unlabeled inputs, missing `:focus-visible` / `prefers-reduced-motion`, low WCAG/APCA contrast |

Any **critical** finding caps the score at **55** and fails the check. Grades: `A >= 90`, `B >= 80`, `C >= 65`, `D >= 50`, `F < 50`.

**Intentional count thresholds:** restrained usage is allowed before a rule fires — `css.glass` triggers above `1` blur surface, `css.radius` above `3` heavy-radius elements (`22–40px` / `rounded-3xl`), and `css.center` above `5` centered blocks. Run `python3 scripts/slop_lint.py --list-rules` to inspect all **81 lint rules**, **6 redesign rules**, and `[threshold: >N]` annotations.

</details>

<details>
<summary><strong>Repository architecture</strong></summary>

```text
anti-slop-web/
├── SKILL.md                        # Root entrypoint & Real User Critique non-regression protocol
├── skills/
│   ├── anti-slop-core/             # Intake, FACTS.md contract, and 3-layer workflow orchestration
│   ├── anti-slop-ui/               # Visual direction, DESIGN.md tokens, 3-tier typography, mobile layout
│   ├── anti-slop-copy/             # EN/ID anti-slop copywriting & Gen-2 cliché elimination
│   ├── anti-slop-eval/             # Independent evaluator, Sprint Contracts, 5-step human critique loop
│   └── vercel-gated-deploy/        # Optional companion skill for lint-gated Vercel deploys
├── contracts/                      # FACTS.template.md, DESIGN.template.md, SPRINT_CONTRACT.template.md
├── eval/anchors/                   # Gen-1 neon & Gen-2 warm-paper Fail/Pass calibration anchors
├── pyproject.toml                  # Python >=3.11 metadata (zero core dependencies)
├── action.yml                      # Reusable composite GitHub Action
├── scripts/
│   ├── deal.py                     # Programmatic dealer (6 kinds, 11 heroes, 6 palettes, 8 font trios)
│   ├── slop_lint.py                # Thin CLI entrypoint for scripts/slop_lint_pkg/
│   ├── slop_lint_pkg/              # Modular 81-rule linter + facts_check, design_check, agent_read, code_hygiene
│   ├── token_contrast.py           # WCAG 2.1 AA/AAA + APCA 0.0.98G-4g contrast auditor + --suggest
│   ├── browser_gate.py             # Real Headless Chromium 5-viewport + APCA + mobile geometry gate
│   ├── deploy_vercel.py            # Lint-gated Vercel deployer (auto slug or custom domain)
│   ├── eval_corpus.py              # Precision/Recall/FPR/FNR evaluator on labeled corpus
│   ├── translate_readme_deepl.py   # Optional DeepL API README translator (Markdown/XML-safe)
│   └── init_repo.py                # Fork helper to rewrite GitHub owner references
├── references/                     # Design tokens, page types, icon rules, 17 GitHub repos, case studies
├── assets/                         # 52 SVGs + templates (brief, copy deck, DESIGN.md, CSS tokens, Vercel configs)
├── examples/                       # 3 classic clean/slop pairs + examples/v3/ (3 Chromium-verified builds)
├── docs/                           # Architecture v3, before/after renders, icon specimen, i18n READMEs
└── tests/                          # 115 unit tests + 40-file synthetic corpus + tests/corpus_realworld/
```

</details>

<details>
<summary><strong>Translate READMEs with your own DeepL API key</strong></summary>

```bash
# Offline check: verifies XML tag masking and character count (0 quota used)
python3 scripts/translate_readme_deepl.py --dry-run

# Translate all 5 locales using DeepL Free (:fx) or Pro API key
export DEEPL_API_KEY="your-key:fx"
python3 scripts/translate_readme_deepl.py
```

</details>

<details>
<summary><strong>FAQ</strong></summary>

- **What if my real brand color is purple or indigo?** Disable only `css.purple` in `.sloplint.json` (`"disable": ["css.purple"]`) or wrap the element in `<!-- slop-disable: css.purple -->`.
- **Does linting require internet access or an LLM key?** No. `slop_lint.py`, `deal.py`, `token_contrast.py`, and `eval_corpus.py` run 100% offline on stock Python 3.11+.
- **What if I don't own a custom domain for Vercel?** Omit `--domain` and `deploy_vercel.py` derives a clean `*.vercel.app` slug from `<title>`, `<h1>`, `package.json`, or the folder name.
- **Will every site end up beige with serif headings or identical sans?** No. `scripts/deal.py` deals from 6 APCA/WCAG palettes, 11 hero layouts, and 8 distinct `--font-display` + `--font-sans` + `--font-mono` trios, and Gen-2 warm-paper monotony is explicitly rejected in `eval/anchors/`.

</details>

## Contributing & license

Contributions are welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md) (every new rule ships with a positive test, a false-positive guard, and a concrete replacement hint).

Security disclosures: [`SECURITY.md`](SECURITY.md) · Community standards: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) · Releases: [`CHANGELOG.md`](CHANGELOG.md) · Credits: [`references/github-references.md`](references/github-references.md)

MIT License — see [`LICENSE`](LICENSE).
