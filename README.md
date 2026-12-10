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
  optional Headless Chromium 5-viewport gate, <code>web_checker.py</code> live auditor, 5 modular skills, and redesign safety net.
</p>

<p>
  <a href="https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml"><img src="https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/release-v3.0.1-1d4ed8?style=flat-square" alt="Release v3.0.1"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%2B-1d4ed8?style=flat-square" alt="Python 3.11+"></a>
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

`anti-slop-web` replaces both defaults with a **3-layer contract & verification harness** — dealing a non-slop visual direction (`DESIGN.md`), locking factual truth (`FACTS.md`), linting static code offline, verifying backend/state integrity against AI "theater", and optionally verifying live pixels in Headless Chromium.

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

Full copy diffs, full-page desktop renders, and reproduction commands live in [`docs/before-after.md`](docs/before-after.md), and three v3 multi-vertical reference builds (each with `FACTS.md`, `DESIGN.md`, `index.html`, `og-image.png`, and OG/Twitter metadata) live in [`examples/v3/`](examples/v3).

## Reproducible verification results

Every number below is reproducible directly from this repository using the command in the rightmost column:

| Check | Scope | Verified Result | Reproduction Command |
|---|---|---|---|
| **Unit tests** | All offline tests (`tests/test_*.py`, including `test_web_checker.py`; 2 Chromium tests auto-skip when `selenium`/Chromium is absent) | **122/122 OK** (with Chromium) · **120 passed, 2 skipped, 0 failed** (without `selenium`) | `python3 -m unittest discover -s tests -v` |
| **Synthetic regression corpus** | 40 unique files (`20` clean, `20` slop, 0 MD5 duplicates) in `tests/corpus/` | **40/40** (`Precision 100%`, `Recall 100%`, `F1 100%`, `FPR 0%`, `FNR 0%`) | `make eval-corpus` |
| **Real-world external holdout** | 36 self-contained HTML snapshots with **inlined CSS** & local Chromium render check (`36/36 PASS`; `24` EN: 14 human-crafted clean / 10 genuine AI-generated; `12` ID: 4 human-crafted clean / 8 genuine AI-generated v0) in [`tests/corpus_realworld/`](tests/corpus_realworld/SOURCES.md) | **Combined `F1 69.23%`** (`Prec 52.94%`, **`Rec 100.00%`**, `FPR 88.89%`, `FNR 0.00%`) · **EN (24):** `F1 62.50%` (`Prec 45.45%`, `Rec 100.00%`, `FPR 85.71%`) · **ID (12):** `F1 80.00%` (`Prec 66.67%`, `Rec 100.00%`, `FPR 100.00%`) | `make eval-realworld` (`scripts/fetch_realworld.py` to re-fetch) |
| **Example WCAG 2.1 AA contrast** | 3 clean landing examples (`clean-landing`, `clean-landing-id`, `clean-devtool`) | **74/74 pairs PASS** (`0` AA failures) | `make contrast` |
| **v3 reference builds** | `api-provider-kirimhook`, `service-bengkelcatat`, `tech-meterlab` (`FACTS.md` + `DESIGN.md` + agent-read + contrast) | **3/3 PASS at `100.0/100 (A)`** (`0` findings) | `for d in examples/v3/*; do python3 scripts/slop_lint.py "$d/index.html" --facts "$d/FACTS.md" --design "$d/DESIGN.md" --check-agent-read --check-contrast; done` |
| **Rule catalog** | Offline static rules + redesign preservation rules | **81 lint rules + 6 redesign rules** | `python3 scripts/slop_lint.py --list-rules` |

## Full-stack hardening, `web_checker.py` & benchmark findings

Real-world end-to-end testing of AI coding agents building a full-stack campus library web app (**Pustaka Teknik** — student portal `index.html`, admin supervision dashboard `admin.html`, and a Rust `axum` + SQLite backend) exposed concrete failure modes that static UI linting alone does not catch. The skill pack and tooling were updated directly from those findings:

### 1. Skill vulnerability & anti-theater fixes
- **`skills/anti-slop-core/SKILL.md` (Sections 5–6):**
  - Establishes **Rust** (`axum`/`actix-web` + `sqlx`/`rusqlite` + `serde`) as the default backend stack for full-stack builds when low memory, strict typing, and race-safe concurrency matter.
  - Adds the **Backend & State Integrity Checklist (Anti-Theater)** requiring unique record IDs on all mutations, atomic server-side stock/seat/inventory guards (`HTTP 409` on zero-stock or concurrent overbooking), real server-derived status fields (e.g., overdue days & fines), and live client-server sync instead of hardcoded UI mocks.
- **`skills/anti-slop-ui/SKILL.md` (Sections 5–6):**
  - Adds **Header, Footer Craft & Status-vs-Button Clarity** (clear semantic color distinction between status badges and interactive buttons; centered alignment for short standalone action labels vs. aligned multi-action toolbars) plus 10 UX, readability, spacing, and anti-repetition guardrails.
- **`skills/anti-slop-eval/SKILL.md` (Sections 4–5) + `scripts/web_checker.py`:**
  - Adds **`scripts/web_checker.py`** (with unit tests in `tests/test_web_checker.py`) for live HTTP/DOM checks and optional `npm`/Chromium audits gated behind an **explicit user permission check** before installing or running external tools.
  - Adds the **Honest Verification & Anti-Fabrication Gate**: agents must never fabricate multi-agent simulations, fake logs, or synthetic metrics, and must explicitly report test failures or environment limits.

### 2. Full-stack reference build & concurrency benchmark (`Pustaka Teknik`)
During strict testing of the reference **Pustaka Teknik** build (Rust `axum` + SQLite release binary), **6 real defects** were uncovered and fixed before final measurement:
1. Duplicate-key loan mutations switched to unique `id` endpoints.
2. Added server-side `days_overdue` & fine computation (`/overdue`) instead of static status strings.
3. Replaced hardcoded UI labels with dynamic state-driven status/action rendering.
4. Added `?nim=` student switcher for real multi-user testing.
5. Wired catalog availability directly to live `/api/catalog` SQLite state.
6. Closed the concurrent stock race condition with an atomic `available_copies_for_code` guard returning `HTTP 409` on zero-stock/overbooking while preserving `renewed` history on return.

**Verified frontend & concurrency results** (measured on a 2-vCPU Linux sandbox over loopback `127.0.0.1` against the release Rust binary):

| Test / Benchmark | Workload | Verified Result | Latency (`p50` / `p95` / `p99`) | Backend RSS |
|---|---|---|---|---|
| **Frontend static & browser gates** | `index.html` + `admin.html` | `slop_lint.py` **`100.0/100 (A)`** (`0` findings) · `browser_gate.py` **PASS** (5 viewports `1440×900`–`390×844`, `0` overflow, `0` WCAG/APCA fails) | — | — |
| **Zero-stock hammer (`TEST_A1`)** | 50 synchronized threads hitting a `0`-copy book (`FT-118.03`) | **`50/50` rejected with `HTTP 409`** (`0` overbookings) | `p95 = 21.77 ms` | — |
| **3-copy race contention (`TEST_A2`)** | 50 synchronized threads competing for `3` copies (`FT-412.02`) | **Exactly `3` × `HTTP 201`, `47` × `HTTP 409`** (`available_copies = 0` after) | `p95 = 21.59 ms` | — |
| **50 concurrent HTTP workers** | 200 total requests (`0.098 s`) | **`200/200 OK`**, `0` 5xx/socket errors, **`2,049.7 req/s`** | `17.15` / `35.88` / `43.71 ms` (`max 73.3 ms`) | `1.98 MB` |
| **100 concurrent HTTP workers** | 400 total requests (`0.192 s`) | **`400/400 OK`**, `0` 5xx/socket errors, **`2,078.5 req/s`** | `31.33` / `78.84` / `105.34 ms` (`max 148.4 ms`) | `3.14 MB` |
| **200 concurrent HTTP workers** | 800 total requests (`0.413 s`) | **`800/800 OK`**, `0` 5xx/socket errors, **`1,935.0 req/s`** | `70.85` / `165.37` / `205.37 ms` (`max 253.37 ms`) | `4.50 MB` |

> **Honest scope disclosure (multi-agent testing limit):** The concurrency benchmarks above measure **real HTTP + SQLite throughput and atomic locking** driven by synchronized Python HTTP worker threads on `127.0.0.1` (2 vCPU) — **not** 20–200 independent autonomous LLM browser agents. A single-model sandbox cannot spawn dozens of independent real LLM agents with separate browser sessions; earlier attempts to simulate persona-driven "AI agents" via scripted flows were explicitly flagged as **invalid as autonomous AI-agent testing** and are not claimed as such.

## Known limitations

We document known weaknesses openly rather than hiding them behind synthetic scores:

- **Real-world self-contained corpus & high CSS-bundle false-positive rate (`tests/corpus_realworld/`):** Previously (`v3.0.1`), `scripts/fetch_realworld.py` capped downloads at `450 KB` (truncating `13/19` snapshots), left relative `/_next/static/css/*.css` links broken when opened locally, saved Markdown for `fly.io`, and mislabeled normal commercial SaaS sites (Notion, Framer, Webflow, Airtable, HubSpot, Mekari, etc.) as `slop/`. `fetch_realworld.py` now produces **self-contained standalone HTML** (inlining external stylesheets with absolutized `url(...)`, absolutizing image/media URLs, stripping runtime hydration scripts while keeping JSON-LD, and verifying `36/36 PASS` in local Headless Chromium; full log in [`SOURCES.md`](tests/corpus_realworld/SOURCES.md) and [`EVAL_LOG.json`](tests/corpus_realworld/EVAL_LOG.json)):
  - **100% Recall on genuine AI-generated sites (`18/18` caught — `10/10` EN + `8/8` ID, `FNR 0.00%`):** With real Tailwind/Next.js CSS inlined, every single Vercel v0 and AI-built site in both English and Indonesian is caught (`score 28.0–82.0`).
  - **High false-positive rate when full external CSS bundles are inlined (`FPR 88.89%` combined — `16/18` clean sites flagged; only `en_curl.html` `85.0` and `en_htmx.html` `85.0` pass):** Inlining large production stylesheets (Bootstrap, Tailwind, WordPress themes, syntax highlighters) exposes a real weakness in `slop_lint.py` — static regex rules (`a11y.low-contrast`, `css.center`, `css.no-reduced-motion`, `css.purple`, `css.glow`) fire on unused or framework-level CSS rules rather than only rendered elements. Use `scripts/browser_gate.py` for computed-style verification on CSS-heavy sites.
- **Synthetic corpus is regression-only:** The `40`-file `tests/corpus/` suite (`20` clean, `20` slop) guards against regressions and verifies rule behavior; a `100%` score on `tests/corpus/` does **not** guarantee `100%` precision on arbitrary live websites.
- **Optional browser gate dependency:** `scripts/browser_gate.py` is not zero-dependency — it requires `selenium` plus local Chromium and `chromedriver`. Without them it exits cleanly with exit code `3` and an install hint, and the two browser unit tests are skipped in CI.
- **Static analysis scope:** `scripts/slop_lint.py` inspects static HTML, CSS, Tailwind classes, and component templates. Styles loaded only from remote CDNs or client-side-only SPAs (`<div id="root"></div>`) require `--check-agent-read`, `scripts/web_checker.py`, or `scripts/browser_gate.py`.

## What's new in v3.0.x: the 3-layer harness

Instead of relying on regex alone, `v3.0.x` splits quality enforcement across three deterministic layers (see [`docs/ARCHITECTURE_V3.md`](docs/ARCHITECTURE_V3.md)):

| Layer | Component | What it enforces |
|---|---|---|
| **Layer 0 · Offline Static Gate** | `scripts/slop_lint.py` (`81` lint + `6` redesign rules) + `scripts/token_contrast.py` | Catches Gen-1 & Gen-2 EN/ID slop, `--facts FACTS.md` hallucination guard, `--design DESIGN.md` `:root` color/font token drift (`critical`), `--check-agent-read` SPA shell & JSON-LD parity, `--check-code` silent `catch {}` / `except: pass` (`critical`) & lockfile hygiene, Vue `<template>` scanning, plus WCAG 2.1 AA/AAA & **APCA 0.0.98G-4g** contrast. |
| **Layer 1 · Programmatic Dealer** | `scripts/deal.py` + `contracts/` (`DESIGN.md`, `FACTS.md`, `SPRINT_CONTRACT.md`) | Deterministic design direction across **6 business kinds** (`software`, `tech`, `gaming`, `product`, `service`, `place`), **11 hero layouts**, **6 APCA/WCAG-verified palettes**, and **8 three-tier typographic pairings** (`--font-display` + `--font-sans` + `--font-mono`) with character-matched local fallbacks so sites never collapse into one monotonous sans font. |
| **Layer 2 · Optional Browser, Live Checker & Critique Gate** | `scripts/browser_gate.py` + `scripts/web_checker.py` + 5 modular skills (`skills/anti-slop-{core,ui,copy,eval}`, `vercel-gated-deploy`) | Runs Headless Chromium across **5 viewports** (`1440`, `1024`, `820`, `768`, `390px`) checking live computed WCAG/APCA contrast, console errors, DOM mutation on click, **mobile `<4px` edge-clipping**, clipped tables/containers, and bloated mobile sticky headers (`>14%` vh) — backed by the **5-step Real User Critique & Non-Regression Protocol**, Rust backend integrity rules, and honest verification gates. |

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

### Run the v3.0.1 CLI workflow

Core tools require **Python 3.11+** (standard library only, verified on Python 3.11).

**Optional browser gate dependencies (`[browser]` extra):** `scripts/browser_gate.py` requires `selenium` plus local Chromium and `chromedriver`:

```bash
pip install "anti-slop-web[browser]"   # or: pip install selenium
# plus OS Chromium + chromedriver, e.g. on Debian/Ubuntu:
# sudo apt install chromium chromium-driver
```

Without `selenium` or Chromium, `scripts/browser_gate.py` prints an install hint and exits cleanly with exit code `3`.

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

# 4. Run the optional Headless Chromium 5-viewport + interaction + mobile geometry gate
python3 scripts/browser_gate.py index.html --click "#billing-toggle" --screenshots ./shots --json

# 5. Run live web checker (HTTP/DOM + optional npm audit with user permission gate)
python3 scripts/web_checker.py --help

# 6. Generate PR Markdown comments or GitHub Code Scanning SARIF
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
anti-slop-web 3.0.1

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
      - uses: aimannly/anti-slop-web@v3.0.1
        with:
          paths: dist
          min-score: "85"
          check-contrast: "true"
          format: markdown
```

Pass `format: sarif` and `sarif-file: slop.sarif` to upload findings to GitHub Code Scanning.

## Run verification locally

```bash
make check-all       # 122 unit tests, example gates, 74 WCAG AA pairs, DeepL dry-run, 40-file corpus
make eval-corpus     # Precision, Recall, F1, FPR, and FNR on tests/corpus/ (40 unique synthetic files)
make eval-realworld  # Precision, Recall, F1, FPR, and FNR on tests/corpus_realworld/ (36 verified real-world snapshots)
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
│   ├── anti-slop-core/             # Intake, FACTS.md contract, Rust backend default & state integrity
│   ├── anti-slop-ui/               # Visual direction, DESIGN.md tokens, header/footer & UX rules
│   ├── anti-slop-copy/             # EN/ID anti-slop copywriting & Gen-2 cliché elimination
│   ├── anti-slop-eval/             # Independent evaluator, web_checker.py permission gate, anti-fabrication
│   └── vercel-gated-deploy/        # Optional companion skill for lint-gated Vercel deploys
├── contracts/                      # FACTS.template.md, DESIGN.template.md, SPRINT_CONTRACT.template.md
├── eval/anchors/                   # Gen-1 neon & Gen-2 warm-paper Fail/Pass calibration anchors
├── pyproject.toml                  # Python >=3.11 metadata (zero core deps, optional [browser] extra)
├── action.yml                      # Reusable composite GitHub Action
├── scripts/
│   ├── deal.py                     # Programmatic dealer (6 kinds, 11 heroes, 6 palettes, 8 font trios)
│   ├── slop_lint.py                # Thin CLI entrypoint for scripts/slop_lint_pkg/
│   ├── slop_lint_pkg/              # Modular 81-rule linter + facts_check, design_check, agent_read, code_hygiene
│   ├── token_contrast.py           # WCAG 2.1 AA/AAA + APCA 0.0.98G-4g contrast auditor + --suggest
│   ├── browser_gate.py             # Optional Headless Chromium 5-viewport + APCA + mobile geometry gate
│   ├── web_checker.py              # Live HTTP/DOM checker + npm audit helper with user permission gate
│   ├── fetch_realworld.py          # Verified full-HTML real-world holdout fetcher (no truncation)
│   ├── deploy_vercel.py            # Lint-gated Vercel deployer (auto slug or custom domain)
│   ├── eval_corpus.py              # Precision/Recall/FPR/FNR evaluator on labeled corpus
│   ├── translate_readme_deepl.py   # Optional DeepL API README translator (Markdown/XML-safe)
│   └── init_repo.py                # Fork helper to rewrite GitHub owner references
├── references/                     # Design tokens, page types, icon rules, 17 GitHub repos, case studies
├── assets/                         # 52 SVGs + templates (brief, copy deck, DESIGN.md, CSS tokens, Vercel configs)
├── examples/                       # 3 classic clean/slop pairs + examples/v3/ (3 verified builds with OG cards)
├── docs/                           # Architecture v3, before/after renders, icon specimen, i18n READMEs
└── tests/                          # 122 unit tests + 40 synthetic corpus files + 36 verified real-world snapshots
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
