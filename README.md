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
  An agent skill, deterministic HTML/CSS/Tailwind linter, WCAG 2.1 contrast auditor,<br>
  52 custom SVG icons, and redesign safety net — written in zero-dependency Python 3.11+.
</p>

<p>
  <a href="https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml"><img src="https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%2B-1d4ed8?style=flat-square" alt="Python 3.11 to 3.14"></a>
  <a href="scripts/slop_lint.py"><img src="https://img.shields.io/badge/dependencies-0-1f5c45?style=flat-square" alt="Zero dependencies"></a>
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

Ask an AI to *"build a modern landing page"* and you get one of two clichés: the **neon SaaS clone** (violet-to-pink gradients, frosted glass cards, *"Supercharge your seamless AI-powered workflow"*, dead `#` links) or the **rebound clone** (warm beige, italic serif, and forest green stamped onto every industry).

`anti-slop-web` replaces defaults with concrete product decisions — and enforces them with offline Python tooling.

![Before and After: Clinic Staff Scheduling SaaS — 0.0/100 to 100.0/100](docs/before-after-clinic.png)

<p align="center">
  <sub>
    <strong>Case 1 · Clinic Scheduling SaaS (English · Kit A)</strong> —
    <a href="examples/slop-landing.html"><code>slop-landing.html</code></a> (0.0/100, 48 findings) →
    <a href="examples/clean-landing.html"><code>clean-landing.html</code></a> (100.0/100, 28/28 WCAG AA)
  </sub>
</p>

| Case 2 · Indonesian Workshop (`lang="id"`, Kit B) | Case 3 · Developer Webhook API (Tailwind, Kit C) |
|---|---|
| [![NotaBengkel Before and After](docs/before-after-bengkel-id.png)](docs/before-after.md#case-2-motorcycle-workshop--bengkel-bahasa-indonesia) | [![HookLog Before and After](docs/before-after-devtool.png)](docs/before-after.md#case-3-developer-webhook-api-tool-tailwind--english) |
| [`slop-landing-id.html`](examples/slop-landing-id.html) **9.0/100** → [`clean-landing-id.html`](examples/clean-landing-id.html) **100.0/100** | [`slop-tailwind.html`](examples/slop-tailwind.html) **11.0/100** → [`clean-devtool.html`](examples/clean-devtool.html) **100.0/100** |

Full copy diffs, full-page desktop renders, and reproduction commands live in [`docs/before-after.md`](docs/before-after.md).

## Quickstart

### Install as an agent skill

This repository is a ready-to-use `SKILL.md` directory — no build step, no `pip install`, no API keys.

```bash
# Claude Code (personal)
git clone https://github.com/aimannly/anti-slop-web.git ~/.claude/skills/anti-slop-web

# Claude Code (project-scoped)
git clone https://github.com/aimannly/anti-slop-web.git .claude/skills/anti-slop-web

# Cursor, Gemini, Codex CLI, Windsurf, OpenCode, or generic Agent Skills runners
git clone https://github.com/aimannly/anti-slop-web.git /path/to/workspace/skills/anti-slop-web
```

### Run the linter from the command line

Requires **Python 3.11+** (tested on **Python 3.11–3.14**). Standard library only.

```bash
# Lint HTML, CSS/SCSS, Tailwind, Vue, Svelte, Astro, JSX, or TSX (pass >= 85/100)
python3 scripts/slop_lint.py . --check-contrast

# Audit WCAG 2.1 color contrast and get the nearest accessible hex
python3 scripts/token_contrast.py examples/clean-landing.html --suggest
python3 scripts/token_contrast.py --pair "#a49e8f" "#fffdf7" --suggest

# Generate PR Markdown comments or GitHub Code Scanning SARIF
python3 scripts/slop_lint.py dist --format markdown
python3 scripts/slop_lint.py src --format sarif > slop.sarif
```

<details>
<summary><strong>Sample terminal output</strong></summary>

```text
$ python3 scripts/slop_lint.py examples/slop-landing.html --quiet
--------------------------------------------------------------------
FAIL  score 0.0/100 (F) · 1 file(s) · 156 words · 48 finding(s)
deductions: a11y -1.5, copy -45, proof -11, structure -19, visual -32
reasons: score below 85; 1 critical finding(s)

$ python3 scripts/slop_lint.py examples/clean-landing.html --check-contrast
anti-slop-web 2.5.0

No slop patterns found.
--------------------------------------------------------------------
PASS  score 100.0/100 (A) · 1 file(s) · 467 words · 0 finding(s)

$ python3 scripts/token_contrast.py --pair "#a49e8f" "#fffdf7" --suggest
#a49e8f on #fffdf7  2.62:1  [FAIL] -> try #7c7564
```

</details>

## What it solves

| Problem | How `anti-slop-web` handles it |
|---|---|
| **Generic visual defaults** | 6 WCAG-verified starter palettes in [`references/design-tokens.md`](references/design-tokens.md) plus CSS & Tailwind checks for violet/pink gradients, `box-shadow` / `filter: drop-shadow` glows, stacked glass, and uniform `rounded-3xl` cards. |
| **Buzzword copy (EN & ID)** | Plain-text copy deck before markup, backed by **72 deterministic rules** catching clichés (*"supercharge"*, *"synergy"*, *"reimagined"*, *"solusi terbaik"*), fake proof, and mixed Indonesian `Anda`/`kamu` register. |
| **Broken redesigns** | `--before` / `--kept` snapshots lock working `<a href>` links, `<form>` actions, inputs, `#id` anchors, and HTML/React/Vue/Svelte/HTMX event handlers so redesigns never drop live wiring. |
| **Low contrast & a11y gaps** | Resolves `:root var()` chains and `rgba()`/`hsla()` compositing against WCAG 2.1 AA/AAA, and flags missing `:focus-visible`, `prefers-reduced-motion`, `<label>`, and `alt`. |
| **Emoji & mismatched icons** | **52 custom `currentColor` SVGs** (4 cohesive 24×24 styles, 3 brand marks, 1 symbol sprite) with zero sparkles, rockets, or hardcoded gradients. |
| **Framework noise** | Automatically treats `.vue`, `.svelte`, `.jsx`, and `.tsx` as partial components and skips `<code>`/`<pre>` examples by default (`--lint-code` to opt in). |

## Redesign safety net

Before letting an agent redesign an existing page, snapshot its live wiring:

```bash
# 1. Capture baseline (exits 0 even on a 0/100 slop page)
python3 scripts/slop_lint.py site/ --before .slop-before.json

# 2. Redesign, then verify score + contrast + zero dropped links/inputs/handlers
python3 scripts/slop_lint.py site/ --kept .slop-before.json --check-contrast

# 3. Explicitly allow intentional removals with globs
python3 scripts/slop_lint.py site/ --kept .slop-before.json --allow-drop "/legacy-*"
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
      - uses: aimannly/anti-slop-web@v2.5.0
        with:
          paths: dist
          min-score: "85"
          check-contrast: "true"
          format: markdown
```

Pass `format: sarif` and `sarif-file: slop.sarif` to upload findings to GitHub Code Scanning.

## Benchmark & verification

To avoid circular validation, the repository includes a 40-file labeled benchmark corpus (16 base + 24 holdout pages) (`tests/corpus/clean/` and `tests/corpus/slop/`) covering government forms, API docs, essays, pricing pages, e-commerce, Indonesian clinics, React TSX components, and real-world slop edge cases. Drop your own saved HTML pages into either folder and run:

```bash
make check-all     # 91 unit tests, example gates, WCAG AA check, dry-runs, corpus eval
make eval-corpus   # Precision, Recall, F1, FPR, and FNR on tests/corpus/{clean,slop}/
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
| `copy` | 45 | EN/ID buzzwords, Lorem ipsum, placeholders, generic CTAs, mixed `Anda`/`kamu`, rhetorical headlines |
| `visual` | 32 | Gradient text, violet/indigo/fuchsia/pink palettes (CSS & Tailwind), `box-shadow`/`drop-shadow` glows, stacked glass, heavy radii |
| `structure` | 25 | Placeholder images, multiple `<h1>`, dead links, broken `#id` anchors, missing `<main>` / viewport |
| `proof` | 16 | Unsourced *"trusted by thousands"*, uptime without a measured window, anonymous five-star rows |
| `a11y` | 18 | Missing `lang`/`alt`, empty controls, unlabeled inputs, missing `:focus-visible` / `prefers-reduced-motion`, low contrast |

Any **critical** finding caps the score at **55** and fails the check. Grades: `A >= 90`, `B >= 80`, `C >= 65`, `D >= 50`, `F < 50`.

**Intentional count thresholds:** restrained usage is allowed before a rule fires — `css.glass` triggers above `1` blur surface, `css.radius` above `3` heavy-radius elements (`22–40px` / `rounded-3xl`), and `css.center` above `5` centered blocks. Run `python3 scripts/slop_lint.py --list-rules` to inspect all 72 lint rules, 6 redesign rules, and `[threshold: >N]` annotations.

</details>

<details>
<summary><strong>Repository architecture</strong></summary>

```text
anti-slop-web/
├── SKILL.md                        # Core web design & audit skill (offline Python 3.11+)
├── skills/vercel-gated-deploy/     # Optional companion skill for lint-gated Vercel deploys
├── pyproject.toml                  # Python >=3.11 metadata (zero dependencies)
├── action.yml                      # Reusable composite GitHub Action
├── scripts/
│   ├── slop_lint.py                # Thin CLI entrypoint for scripts/slop_lint_pkg/
│   ├── slop_lint_pkg/              # Modular 72-rule linter (models, rules, parser, checks, redesign, reporters, cli)
│   ├── token_contrast.py           # WCAG 2.1 contrast auditor + --suggest
│   ├── deploy_vercel.py            # Lint-gated Vercel deployer (auto slug or custom domain)
│   ├── eval_corpus.py              # Precision/Recall/FPR/FNR evaluator on labeled corpus
│   ├── translate_readme_deepl.py   # Optional DeepL API README translator (Markdown/XML-safe)
│   └── init_repo.py                # Fork helper to rewrite GitHub owner references
├── references/                     # Design tokens, page types, icon rules, 17 GitHub repos, inspiration directory, case studies
├── assets/                         # 52 SVGs + templates (brief, copy deck, DESIGN.md, CSS tokens, Vercel configs)
├── examples/                       # 3 clean (100/100) + 3 slop benchmark pages
├── docs/                           # Before/After showcase, desktop renders, icon specimen, i18n READMEs
└── tests/                          # 91 unit tests + 40-file clean/slop benchmark corpus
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
- **Does linting require internet access or an LLM key?** No. `slop_lint.py`, `token_contrast.py`, and `eval_corpus.py` run 100% offline on stock Python 3.11+.
- **What if I don't own a custom domain for Vercel?** Omit `--domain` and `deploy_vercel.py` derives a clean `*.vercel.app` slug from `<title>`, `<h1>`, `package.json`, or the folder name.
- **Will every site end up beige with serif headings?** No. Rebound beige monotony is explicitly flagged in [`references/slop-patterns.md`](references/slop-patterns.md) (*Pattern #17*).

</details>

## Contributing & license

Contributions are welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md) (every new rule ships with a positive test, a false-positive guard, and a concrete replacement hint).

Security disclosures: [`SECURITY.md`](SECURITY.md) · Community standards: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) · Releases: [`CHANGELOG.md`](CHANGELOG.md) · Credits: [`references/github-references.md`](references/github-references.md)

MIT License — see [`LICENSE`](LICENSE).
