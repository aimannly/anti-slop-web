&lt;div align=&quot;center&quot;&gt;

<br>

&lt;picture&gt;
  &lt;source media=&quot;(prefers-color-scheme: dark)&quot; srcset=&quot;assets/icons/brand/anti-slop-badge-dark.svg&quot;&gt;
  &lt;source media=&quot;(prefers-color-scheme: light)&quot; srcset=&quot;assets/icons/brand/anti-slop-badge-moss.svg&quot;&gt;
  &lt;img src=&quot;assets/icons/brand/anti-slop-badge-moss.svg&quot; width=&quot;68&quot; height=&quot;68&quot; alt=&quot;anti-slop-web&quot;&gt;
&lt;/picture&gt;

&lt;h1&gt;anti-slop-web&lt;/h1&gt;

&lt;p&gt;
  &lt;strong&gt;Build websites that look designed, not generated.&lt;/strong&gt;&lt;br&gt;
  A 3-layer fail-fast harness for AI coding agents: programmatic design dealer,&lt;br&gt;
  81-rule offline linter (HTML/CSS/Tailwind/Vue/Svelte/Astro/TSX), WCAG 2.1 + APCA contrast auditor,&lt;br&gt;
  Headless Chromium 5-viewport gate, &lt;code&gt;web_checker.py&lt;/code&gt; live auditor, and full-stack anti-theater guardrails.
&lt;/p&gt;

&lt;p&gt;
  &lt;a href=&quot;https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml&quot;&gt;&lt;img src=&quot;https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml/badge.svg&quot; alt=&quot;CI status&quot;&gt;&lt;/a&gt;
  &lt;a href=&quot;CHANGELOG.md&quot;&gt;&lt;img src=&quot;https://img.shields.io/badge/release-v3.0.1-1d4ed8?style=flat-square&quot; alt=&quot;Release v3.0.1&quot;&gt;&lt;/a&gt;
  &lt;a href=&quot;pyproject.toml&quot;&gt;&lt;img src=&quot;https://img.shields.io/badge/python-3.11%2B-1d4ed8?style=flat-square&quot; alt=&quot;Python 3.11+&quot;&gt;&lt;/a&gt;
  &lt;a href=&quot;scripts/slop_lint.py&quot;&gt;&lt;img src=&quot;https://img.shields.io/badge/core_dependencies-0-1f5c45?style=flat-square&quot; alt=&quot;Zero core dependencies&quot;&gt;&lt;/a&gt;
  &lt;a href=&quot;LICENSE&quot;&gt;&lt;img src=&quot;https://img.shields.io/badge/license-MIT-475569?style=flat-square&quot; alt=&quot;MIT License&quot;&gt;&lt;/a&gt;
&lt;/p&gt;

&lt;p&gt;
  &lt;a href=&quot;#the-difference&quot;&gt;Before &amp;amp; After&lt;/a&gt; ·
  &lt;a href=&quot;#3-layer-architecture&quot;&gt;Architecture&lt;/a&gt; ·
  &lt;a href=&quot;#verified-test--benchmark-results&quot;&gt;Benchmarks&lt;/a&gt; ·
  &lt;a href=&quot;#real-world-holdout-corpus-2026-12-10-re-snapshot&quot;&gt;Real-World Corpus&lt;/a&gt; ·
  &lt;a href=&quot;#full-stack-hardening--concurrency-benchmarks&quot;&gt;Full-Stack Audit&lt;/a&gt; ·
  &lt;a href=&quot;#quickstart&quot;&gt;Quickstart&lt;/a&gt; ·
  &lt;a href=&quot;#known-limitations&quot;&gt;Known Limits&lt;/a&gt;
&lt;/p&gt;

&lt;p&gt;
  &lt;strong&gt;English&lt;/strong&gt; ·
  &lt;a href=&quot;docs/i18n/README.id.md&quot;&gt;Bahasa Indonesia&lt;/a&gt; ·
  &lt;a href=&quot;docs/i18n/README.zh-CN.md&quot;&gt;简体中文&lt;/a&gt; ·
  &lt;a href=&quot;docs/i18n/README.ja.md&quot;&gt;日本語&lt;/a&gt; ·
  &lt;a href=&quot;docs/i18n/README.es.md&quot;&gt;Español&lt;/a&gt; ·
  &lt;a href=&quot;docs/i18n/README.ko.md&quot;&gt;한국어&lt;/a&gt;
&lt;/p&gt;

&lt;/div&gt;

<br>

## The difference

Ask an AI coding agent to *"build a modern landing page"* and it defaults to one of two templates:

- **Gen-1 neon SaaS slop** — violet-to-pink gradients, stacked glass cards, *"Supercharge your seamless AI-powered workflow"*, dead `#` links, and invented `50,000+` stats.
- **Gen-2 warm-paper clone** — identical beige background, italic serif heading, forest-green CTA, and unverified mock UI wired to fake state.

`anti-slop-web` replaces prompt-only hope with a **deterministic contract and verification harness**: it deals a non-slop design direction (`DESIGN.md`), locks factual claims (`FACTS.md`), lints static code offline with zero dependencies, audits real backend/state integrity, and verifies live pixels across 5 viewports in Headless Chromium.



&lt;p align=&quot;center&quot;&gt;
  &lt;sub&gt;
    &lt;strong&gt;Case 1 · Clinic Scheduling SaaS (English · Kit A)&lt;/strong&gt; —
    &lt;a href=&quot;examples/slop-landing.html&quot;&gt;&lt;code&gt;slop-landing.html&lt;/code&gt;&lt;/a&gt; (0.0/100, 50 findings) →
    &lt;a href=&quot;examples/clean-landing.html&quot;&gt;&lt;code&gt;clean-landing.html&lt;/code&gt;&lt;/a&gt; (100.0/100, 28/28 WCAG AA)
  &lt;/sub&gt;
&lt;/p&gt;

| Case 2 · Indonesian Workshop (`lang="id"`, Kit B) | Case 3 · Developer Webhook API (Tailwind, Kit C) |
|---|---|
| [NotaBengkel Before and After](https://www.google.com/search?q=docs%2Fbefore-after.md%23case-2-motorcycle-workshop--bengkel-bahasa-indonesia) | [HookLog Before and After](https://www.google.com/search?q=docs%2Fbefore-after.md%23case-3-developer-webhook-api-tool-tailwind--english) |
| [slop-landing-id.html](https://www.google.com/search?q=examples%2Fslop-landing-id.html) **9.5/100** → [clean-landing-id.html](https://www.google.com/search?q=examples%2Fclean-landing-id.html) **100.0/100** | [slop-tailwind.html](https://www.google.com/search?q=examples%2Fslop-tailwind.html) **19.0/100** → [clean-devtool.html](https://www.google.com/search?q=examples%2Fclean-devtool.html) **100.0/100** |

Full copy diffs, full-page desktop renders, and reproduction commands live in [docs/before-after.md](https://www.google.com/search?q=docs%2Fbefore-after.md). Three v3 multi-vertical reference builds (complete with `FACTS.md`, `DESIGN.md`, `index.html`, and Open Graph cards) live in [examples/v3/](https://www.google.com/search?q=examples%2Fv3).

## 3-layer architecture

Rather than relying on a single regex list or subjective prompt advice, `anti-slop-web` splits verification into three layers (details in [docs/ARCHITECTURE\_V3.md](https://www.google.com/search?q=docs%2FARCHITECTURE_V3.md)):

| Layer | Components | What it enforces |
|---|---|---|
| **Layer 0 · Offline Static Gate** | `scripts/slop_lint.py` (`81` lint + `6` redesign rules) · `scripts/token_contrast.py` | Catches Gen-1 & Gen-2 EN/ID slop, `--facts FACTS.md` hallucination guard, `--design DESIGN.md` `:root` color/font token drift (`critical`), `--check-agent-read` SPA shell & JSON-LD parity, `--check-code` silent `catch {}` / `except: pass` (`critical`) & lockfile checks, Vue `<template>` scanning, plus WCAG 2.1 AA/AAA & **APCA 0.0.98G-4g** contrast. Zero third-party dependencies. |
| **Layer 1 · Programmatic Dealer & Contracts** | `scripts/deal.py` · `contracts/` (`DESIGN.md`, `FACTS.md`, `SPRINT_CONTRACT.md`) | Deterministic direction across **6 business kinds** (`software`, `tech`, `gaming`, `product`, `service`, `place`), **11 hero layouts**, **6 APCA/WCAG-verified palettes**, and **8 three-tier font trios** (`--font-display`, `--font-sans`, `--font-mono`) with character-matched local fallbacks. |
| **Layer 2 · Browser, Live Checker & Skill Gates** | `scripts/browser_gate.py` · `scripts/web_checker.py` · 5 modular skills in `skills/` | Headless Chromium checks across **5 viewports** (`1440`, `1024`, `820`, `768`, `390px`) for live computed contrast, console errors, click DOM mutation, mobile `<4px` edge-clipping, and sticky header bloat (`>14%` vh) — paired with `web_checker.py` (with explicit user permission gate), Rust backend integrity rules, and anti-fabrication standards. |

## Verified test & benchmark results

Every metric in this README comes directly from executed test runs in this repository. Where a check fails, triggers false positives, or hits an environment limit, it is reported verbatim.

| Verification Suite | Scope | Verified Result | Reproduction Command |
|---|---|---|---|
| **Unit test suite** | All tests in `tests/test_*.py` (including `test_web_checker.py`; 2 Chromium tests auto-skip without `selenium`) | **122/122 OK** (with Chromium) · **120 passed, 2 skipped, 0 failed** (stdlib-only CI on Python 3.11–3.14) | `python3 -m unittest discover -s tests -v` |
| **GitHub CodeQL & CI** | Static security analysis (`actions`, `javascript-typescript`, `python`) + 4-version Python matrix | **0 open alerts** (all 9 prior CodeQL alerts resolved) · **CI green on Python 3.11–3.14** | `.github/workflows/ci.yml` |
| **Synthetic regression corpus** | 40 unique files (`20` clean, `20` slop, 0 MD5 duplicates) in `tests/corpus/` | **40/40** (`Precision 100.00%`, `Recall 100.00%`, `F1 100.00%`, `FPR 0.00%`, `FNR 0.00%`) | `make eval-corpus` |
| **Real-world external holdout** | 36 self-contained standalone HTML snapshots with **inlined CSS** (`36/36 PASS` local Chromium render check) in [tests/corpus\_realworld/](https://www.google.com/search?q=tests%2Fcorpus_realworld%2FSOURCES.md) | **Combined `F1 69.23%`** (**`Recall 100.00%`**, `FNR 0.00%`, `Precision 52.94%`, **`FPR 88.89%`**) — full breakdown below | `make eval-realworld` |
| **Example WCAG 2.1 AA contrast** | 3 clean landing examples (`clean-landing`, `clean-landing-id`, `clean-devtool`) | **74/74 pairs PASS** (`0` AA failures) | `make contrast` |
| **v3 reference builds** | `api-provider-kirimhook`, `service-bengkelcatat`, `tech-meterlab` (`FACTS` + `DESIGN` + agent-read + contrast) | **3/3 PASS at `100.0/100 (A)`** (`0` findings) | `for d in examples/v3/*; do python3 scripts/slop_lint.py "$d/index.html" --facts "$d/FACTS.md" --design "$d/DESIGN.md" --check-agent-read --check-contrast; done` |
| **Rule catalog** | Offline static lint rules + redesign preservation rules | **81 lint rules + 6 redesign rules** | `python3 scripts/slop_lint.py --list-rules` |

## Real-world holdout corpus (2026-12-10 re-snapshot)

`tests/corpus_realworld/` exists strictly for **honest measurement — never for overfitting linter rules**.

During auditing we found severe defects in the original `v3.0.1` corpus: downloads were capped at `450 KB` (truncating `13/19` slop files mid-tag), `en_fly.html` saved raw Markdown instead of HTML, and normal human-designed commercial SaaS websites (Notion, Framer, Webflow, Airtable, HubSpot, Mekari, etc.) were mislabeled as `slop/`. We rebuilt `scripts/fetch_realworld.py` from scratch and re-snapshotted the entire corpus into **self-contained standalone HTML** (`8.1 KB`–`1.37 MB` of real inlined CSS per file, absolutized asset URLs, runtime hydration scripts stripped, and **`36/36 PASS`** in local Headless Chromium `file://` visual checks).

### Corpus evolution across 3 measured stages

| Stage | Dataset Composition & Snapshot Quality | Precision | Recall | F1 | FPR | FNR |
|---|---|---:|---:|---:|---:|---:|
| **v3.0.1 (old, flawed)** | 40 sites — 13/19 slop truncated at 450 KB, `fly.io` saved as Markdown, commercial SaaS mislabeled as `slop/` | `59.09%` | `68.42%` | `63.41%` | `42.86%` | `31.58%` |
| **v3.0.2 Pass 1 (HTML only)** | 36 complete HTML sites — 18 human-crafted `clean/` vs 18 **genuine AI-generated** `slop/` (Vercel v0 SSR + AI Netlify), external CSS un-inlined | `63.64%` | `77.78%` | `70.00%` | `44.44%` | `22.22%` |
| **v3.0.2 Current (standalone + inlined CSS)** | **36 self-contained sites** (`36/36` local Chromium render PASS) — full external stylesheets inlined so static CSS is visible | `52.94%` | **`100.00%`** | `69.23%` | **`88.89%`** | **`0.00%`** |

### Language breakdown on current 36 standalone snapshots (`EVAL_LOG.json`)

| Slice | Clean (`TN` / `FP`) | Genuine AI Slop (`TP` / `FN`) | Precision | Recall | F1 | FPR | FNR |
|---|---:|---:|---:|---:|---:|---:|---:|
| **English (`24` sites)** | `14` (`2` TN / `12` FP) | `10` (`10` TP / `0` FN) | `45.45%` | **`100.00%`** | `62.50%` | `85.71%` | `0.00%` |
| **Indonesian (`12` sites)** | `4` (`0` TN / `4` FP) | `8` (`8` TP / `0` FN) | `66.67%` | **`100.00%`** | `80.00%` | `100.00%` | `0.00%` |
| **Combined (`36` sites)** | `18` (`2` TN / `16` FP) | `18` (`18` TP / `0` FN) | `52.94%` | **`100.00%`** | `69.23%` | `88.89%` | `0.00%` |

**What this real measurement actually proved:**
- **100% recall on real AI-generated websites (`18/18` caught, score range `28.0–82.0`, avg `57.5`):** Every Vercel v0 and AI-built site in both English and Indonesian is flagged once its real CSS is present.
- **Real weakness exposed on large production CSS bundles (`FPR 88.89%`, clean score range `51.0–85.0`, avg `68.1`):** Only `en_curl.html` (`85.0`) and `en_htmx.html` (`85.0`) passed `>= 85`. Inlining full framework stylesheets (Bootstrap, Tailwind, WordPress themes up to `1.37 MB` CSS) causes static rules (`a11y.low-contrast`, `css.center`, `css.no-reduced-motion`, `css.purple`, `css.glow`) to fire on unused utility or theme selectors. Full per-site logs live in [tests/corpus\_realworld/SOURCES.md](https://www.google.com/search?q=tests%2Fcorpus_realworld%2FSOURCES.md) and [tests/corpus\_realworld/EVAL\_LOG.json](https://www.google.com/search?q=tests%2Fcorpus_realworld%2FEVAL_LOG.json).

## Full-stack hardening & concurrency benchmarks

Testing AI coding agents end-to-end on a full-stack campus library web app (**Pustaka Teknik** — student portal `index.html`, live admin supervision view `admin.html`, and a Rust `axum` + SQLite backend) surfaced concrete vulnerabilities that static UI linting misses.

### 1. Six real bugs caught & fixed in the reference build
1. **Duplicate-key mutation collision:** switched loan actions to unique `id` endpoints instead of mutable book codes.
2. **Static overdue strings:** added real server-computed `days_overdue` and fine calculations (`/overdue`).
3. **Hardcoded UI labels:** replaced static button/badge text with live state-driven rendering and distinct semantic styling.
4. **Single-user blind spot:** added `?nim=` student switching to test multiple accounts against shared state.
5. **Disconnected catalog counts:** wired availability directly to live `/api/catalog` SQLite queries.
6. **Concurrent zero-stock & overbooking race condition:** added an atomic `available_copies_for_code` guard returning `HTTP 409` on zero-stock/overbooking while preserving `renewed` history on return.

### 2. Verified concurrency & race-condition benchmarks
Measured against the compiled release Rust `axum` + SQLite binary on a **2-vCPU Linux sandbox over loopback (`127.0.0.1`)**:

| Test / Workload | Concurrency & Requests | Verified Outcome | Latency (`p50` / `p95` / `p99`) | Backend RSS |
|---|---|---|---|---|
| **Frontend static & browser gates** | `index.html` + `admin.html` | `slop_lint.py` **`100.0/100 (A)`** (`0` findings) · `browser_gate.py` **PASS** (5 viewports `1440×900`–`390×844`, `0` overflow, `0` WCAG/APCA fails) | — | — |
| **Zero-stock hammer (`TEST_A1`)** | 50 barrier threads on `0`-copy item (`FT-118.03`) | **`50/50` rejected with `HTTP 409`** (`0` overbookings) | `p95 = 21.77 ms` | — |
| **3-copy race contention (`TEST_A2`)** | 50 barrier threads competing for `3` copies (`FT-412.02`) | **Exactly `3` × `HTTP 201`, `47` × `HTTP 409`** (`available_copies = 0` after) | `p95 = 21.59 ms` | — |
| **50 concurrent HTTP workers** | 200 requests in `0.098 s` | **`200/200 OK`**, `0` 5xx/socket errors, **`2,049.7 req/s`** | `17.15` / `35.88` / `43.71 ms` (`max 73.3 ms`) | `1.98 MB` |
| **100 concurrent HTTP workers** | 400 requests in `0.192 s` | **`400/400 OK`**, `0` 5xx/socket errors, **`2,078.5 req/s`** | `31.33` / `78.84` / `105.34 ms` (`max 148.4 ms`) | `3.14 MB` |
| **200 concurrent HTTP workers** | 800 requests in `0.413 s` | **`800/800 OK`**, `0` 5xx/socket errors, **`1,935.0 req/s`** | `70.85` / `165.37` / `205.37 ms` (`max 253.37 ms`) | `4.50 MB` |

> **Honest testing scope disclosure:** The numbers above measure **real HTTP + SQLite throughput and atomic locking** driven by synchronized Python HTTP worker threads on `127.0.0.1` (2 vCPU) — **not** 20–200 independent autonomous LLM browser agents. A single-model sandbox cannot spawn dozens of independent real LLM agents with separate browser instances; earlier scripted persona runs were explicitly marked **invalid as autonomous AI-agent testing** and are not presented as such.

### 3. Skill & security upgrades rolled back into this repository
- **`skills/anti-slop-core/SKILL.md` (Sections 5–6):** Rust (`axum`/`actix-web` + `sqlx`/`rusqlite` + `serde`) backend default + **Backend & State Integrity Checklist (Anti-Theater)**.
- **`skills/anti-slop-ui/SKILL.md` (Sections 5–6):** Header/footer craft, status-badge vs. action-button clarity, centered alignment for short standalone actions, and 10 UX/spacing/anti-repetition rules.
- **`skills/anti-slop-eval/SKILL.md` (Sections 4–5) + `scripts/web_checker.py`:** Live HTTP/DOM auditor with an **explicit user permission gate** before running `npm`/external checks + **Honest Verification & Anti-Fabrication Gate**.
- **Security & CI hardening:** All 9 GitHub CodeQL alerts resolved (linear `O(n)` JS catch scanner replacing ReDoS regex, `HTMLParser`/linear script & HTML comment scanners, codepoint emoji scan, removed API-key taint from logs, least-privilege `permissions: contents: read` in `ci.yml`, and idempotent `--clobber` uploads in `release.yml`).

## Known limitations

- **High false-positive rate on inlined production CSS bundles (`FPR 88.89%` on `tests/corpus_realworld/`):** Static CSS scanning cannot currently distinguish unused framework utility classes (Bootstrap/Tailwind/WordPress) from styles actually applied to visible DOM nodes. For CSS-heavy production sites, pair `slop_lint.py` with `scripts/browser_gate.py` (computed styles).
- **Synthetic corpus is regression-only:** The `40`-file `tests/corpus/` suite (`100%` F1) verifies rule behavior and guards against regressions; it is **not** a claim of `100%` precision on arbitrary live websites.
- **Optional browser gate dependency:** `scripts/browser_gate.py` requires `selenium` plus local Chromium and `chromedriver`. Without them it exits cleanly with exit code `3` and an install hint, and the 2 Chromium unit tests auto-skip.
- **Static analysis scope:** Remote CDN stylesheets and client-side-only SPA shells (`<div id="root"></div>`) require `--check-agent-read`, `scripts/web_checker.py`, or `scripts/browser_gate.py`.

## Quickstart

### Install as an AI coding agent skill

This repository works out of the box as a `SKILL.md` + modular `skills/` pack — no build step, no `pip install` for Layer 0–1, and no API keys.

```bash
# Claude Code (personal)
git clone https://github.com/aimannly/anti-slop-web.git ~/.claude/skills/anti-slop-web

# Claude Code (project-scoped)
git clone https://github.com/aimannly/anti-slop-web.git .claude/skills/anti-slop-web

# Cursor, Gemini, Codex CLI, Windsurf, OpenCode, or generic Agent Skills runners
git clone https://github.com/aimannly/anti-slop-web.git /path/to/workspace/skills/anti-slop-web
```

### Run the CLI workflow

Core scripts run on stock **Python 3.11+** (zero third-party dependencies).

**Optional `[browser]` extra for `scripts/browser_gate.py`:**

```bash
pip install "anti-slop-web[browser]"   # or: pip install selenium
# plus OS Chromium + chromedriver (e.g. Debian/Ubuntu):
# sudo apt install chromium chromium-driver
```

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

# 3. Audit WCAG 2.1 + APCA contrast and get nearest accessible hex suggestions
python3 scripts/token_contrast.py examples/clean-landing.html --suggest
python3 scripts/token_contrast.py --pair "#a49e8f" "#fffdf7" --suggest

# 4. Run the optional Headless Chromium 5-viewport + interaction + mobile geometry gate
python3 scripts/browser_gate.py index.html --click "#billing-toggle" --screenshots ./shots --json

# 5. Run live web checker (HTTP/DOM + optional npm audit with user permission gate)
python3 scripts/web_checker.py --help

# 6. Export PR Markdown comments or GitHub Code Scanning SARIF
python3 scripts/slop_lint.py dist --format markdown
python3 scripts/slop_lint.py src --format sarif > slop.sarif
```

&lt;details&gt;
&lt;summary&gt;&lt;strong&gt;Sample terminal output&lt;/strong&gt;&lt;/summary&gt;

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

&lt;/details&gt;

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

`--kept` also tracks `suppression_delta` and warns if an agent tries to game the score by adding new `slop-ignore` comments.

## Custom SVG icon system

Every icon in [assets/icons/](https://www.google.com/search?q=assets%2Ficons) sits on a 24×24 grid using `currentColor` across four styles (`mono-line`, `solid-geometric`, `hairline-editorial`, `duotone-ink`), plus three brand marks and [sprite-mono-line.svg](https://www.google.com/search?q=assets%2Ficons%2Fsprite-mono-line.svg). Usage patterns live in [references/icon-system.md](https://www.google.com/search?q=references%2Ficon-system.md).



## Optional: lint-gated Vercel deploy

Deployment is isolated in [skills/vercel-gated-deploy/SKILL.md](https://www.google.com/search?q=skills%2Fvercel-gated-deploy%2FSKILL.md) so everyday UI tasks stay lightweight. `scripts/deploy_vercel.py` enforces `slop_lint.py --check-contrast` first, detects your framework (`Next.js`, `Vite`, `Astro`, `SvelteKit`, `Nuxt`, `Create React App`, or static HTML), and deploys to Vercel.

**One-time setup:** a Vercel account, `vercel login` (or `export VERCEL_TOKEN=...`), and Node.js 18+.

```bash
# Preview exact plan and run the lint gate offline
python3 scripts/deploy_vercel.py ./site --dry-run --prod

# Deploy with an auto-generated *.vercel.app subdomain
python3 scripts/deploy_vercel.py ./site --prod --write-config

# Deploy with a custom domain (+ www) and print DNS verification steps
python3 scripts/deploy_vercel.py ./site --prod --domain roster.id --with-www
```

Full DNS guidance (`A` / `CNAME` / `TXT`, email `MX` safety) and a GitHub Actions template live in [references/vercel-deploy.md](https://www.google.com/search?q=references%2Fvercel-deploy.md) and [assets/github-deploy-vercel.yml](https://www.google.com/search?q=assets%2Fgithub-deploy-vercel.yml).

## GitHub Action

Gate pull requests with the bundled composite [action.yml](https://www.google.com/search?q=action.yml):

```yaml
name: anti-slop-check
on: [pull_request]

jobs:
  lint:
    runs-on: ubuntu-latest
    permissions:
      contents: read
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
make eval-realworld  # Precision, Recall, F1, FPR, and FNR on tests/corpus_realworld/ (36 standalone snapshots)
```

## Reference details

&lt;details&gt;
&lt;summary&gt;&lt;strong&gt;Configuration (&lt;code&gt;.sloplint.json&lt;/code&gt;) &amp;amp; inline suppressions&lt;/strong&gt;&lt;/summary&gt;

Copy [.sloplint.example.json](https://www.google.com/search?q=.sloplint.example.json) to `.sloplint.json`:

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

&lt;/details&gt;

&lt;details&gt;
&lt;summary&gt;&lt;strong&gt;Scoring model &amp;amp; intentional count thresholds&lt;/strong&gt;&lt;/summary&gt;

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

&lt;/details&gt;

&lt;details&gt;
&lt;summary&gt;&lt;strong&gt;Repository architecture&lt;/strong&gt;&lt;/summary&gt;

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
│   ├── fetch_realworld.py          # Self-contained standalone HTML fetcher with inlined CSS & validation
│   ├── deploy_vercel.py            # Lint-gated Vercel deployer (auto slug or custom domain)
│   ├── eval_corpus.py              # Precision/Recall/FPR/FNR evaluator on labeled corpus
│   ├── translate_readme_deepl.py   # Optional DeepL API README translator (Markdown/XML-safe)
│   └── init_repo.py                # Fork helper to rewrite GitHub owner references
├── references/                     # Design tokens, page types, icon rules, 17 GitHub repos, case studies
├── assets/                         # 52 SVGs + templates (brief, copy deck, DESIGN.md, CSS tokens, Vercel configs)
├── examples/                       # 3 classic clean/slop pairs + examples/v3/ (3 verified builds with OG cards)
├── docs/                           # Architecture v3, before/after renders, icon specimen, i18n READMEs
└── tests/                          # 122 unit tests + 40 synthetic corpus files + 36 standalone real-world snapshots
```

&lt;/details&gt;

&lt;details&gt;
&lt;summary&gt;&lt;strong&gt;Translate READMEs with your own DeepL API key&lt;/strong&gt;&lt;/summary&gt;

```bash
# Offline check: verifies XML tag masking and character count (0 quota used)
python3 scripts/translate_readme_deepl.py --dry-run

# Translate all 5 locales using DeepL Free (:fx) or Pro API key
export DEEPL_API_KEY="your-key:fx"
python3 scripts/translate_readme_deepl.py
```

&lt;/details&gt;

&lt;details&gt;
&lt;summary&gt;&lt;strong&gt;FAQ&lt;/strong&gt;&lt;/summary&gt;

- **What if my real brand color is purple or indigo?** Disable only `css.purple` in `.sloplint.json` (`"disable": ["css.purple"]`) or wrap the element in `<!-- slop-disable: css.purple -->`.
- **Does linting require internet access or an LLM key?** No. `slop_lint.py`, `deal.py`, `token_contrast.py`, and `eval_corpus.py` run 100% offline on stock Python 3.11+.
- **What if I don't own a custom domain for Vercel?** Omit `--domain` and `deploy_vercel.py` derives a clean `*.vercel.app` slug from `<title>`, `<h1>`, `package.json`, or the folder name.
- **Will every site end up beige with serif headings or identical sans?** No. `scripts/deal.py` deals from 6 APCA/WCAG palettes, 11 hero layouts, and 8 distinct `--font-display` + `--font-sans` + `--font-mono` trios, and Gen-2 warm-paper monotony is explicitly rejected in `eval/anchors/`.

&lt;/details&gt;

## Contributing & license

Contributions are welcome — especially ideas or PRs that reduce false positives on inlined CSS frameworks in `tests/corpus_realworld/` without hurting AI-slop recall. See [CONTRIBUTING.md](https://www.google.com/search?q=CONTRIBUTING.md) (every new rule ships with a positive test, a false-positive guard, and a concrete replacement hint).

Security disclosures: [SECURITY.md](https://www.google.com/search?q=SECURITY.md) · Community standards: [CODE\_OF\_CONDUCT.md](https://www.google.com/search?q=CODE_OF_CONDUCT.md) · Releases: [`CHANGELOG.md`](CHANGELOG.md) · Credits: [references/github-references.md](https://www.google.com/search?q=references%2Fgithub-references.md)

MIT License — see [LICENSE](https://www.google.com/search?q=LICENSE).
