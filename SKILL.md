---
name: anti-slop-web
description: Use when building, redesigning, or auditing websites and web UIs (landing pages, marketing sites, portfolios, docs, pricing pages, or app views) so they avoid generic AI templates, buzzword copy, and low-contrast defaults; or when refactoring AI-written HTML, CSS, Tailwind, JSX/TSX, Vue, Svelte, or Astro code.
compatibility: Requires Python 3.11+ standard library (offline, zero external dependencies). Optional network access only if browsing external inspiration URLs. For Vercel deployment, use the separate companion skill in skills/vercel-gated-deploy/SKILL.md (requires Node.js 18+ and Vercel CLI).
---

# anti-slop-web

Slop is not ugliness. It is the absence of decisions: the purple-to-pink gradient because it was available, the three equal cards because there were three slots, or the beige-and-serif layout because every "tasteful" template looks like a magazine. A model trained on millions of websites reproduces their average unless forced to make concrete, product-specific choices.

## Operating Principle

Every element must be traceable to the product, the audience, or real proof. If a headline, card, or section could be pasted onto a competitor's site unchanged, it is slop. Replace defaults with decisions, and record them in a brief or `DESIGN.md` so later edits do not revert to boilerplate.

Choose the mode that matches the user's request:

- **Mode A (Build from scratch):** follow Steps 1 through 6.
- **Mode B (Audit and redesign existing code):** record a baseline snapshot with `slop_lint.py <path> --before .slop-before.json` before touching markup (captures every real link, form, input, event handler, and `#id`), triage Critical -> High -> Copy -> Layout -> Visual, honor real brand colors via `.sloplint.json`, verify zero dropped wiring with `--kept .slop-before.json`, then run Step 6.
- **Mode C (Clean-Room Rebuild from a reference URL):** run the isolated `Study -> Build -> Check` loop below so your output matches the reference's layout cadence, UI hierarchy, typography proportions, and motion feel using 100% original code and the user's real product copy.

## Workflow

### 1. Write a six-line brief (Build Mode)

Do this before generating any markup (template in [assets/brief-template.md](assets/brief-template.md)). If two or more lines are blank, ask at most three focused questions; otherwise infer and state assumptions explicitly.

1. **Audience** - a role in a concrete situation ("the clinic manager building next month's roster in Excel at 9pm"), never "everyone" or "businesses".
2. **One job** - the single action or decision the page exists to produce.
3. **Proof inventory** - numbers, named customers, screenshots, demos, or benchmarks that actually exist. Explicitly list what does *not* exist so nothing is fabricated later.
4. **Vocabulary** - five nouns the customer uses daily, taken from their domain rather than software jargon.
5. **Constraints** - stack, brand colors or assets, language (e.g. English or Indonesian register: `Anda` vs `kamu`), accessibility target.
6. **Non-goals** - claims the page will not make and sections it will not include.

### 2. Write the copy deck before the markup

Draft plain text first (template in [assets/copy-deck-template.md](assets/copy-deck-template.md)): H1, subhead, section headings, proof lines, CTA labels, and footer. Read it aloud before writing CSS.

- **H1:** names the product or category plus the concrete change. Twelve words or fewer. No metaphor, no rhetorical question, no "supercharge", "synergy", or "reimagined".
- **Subhead:** one sentence explaining the mechanism: what the product reads, changes, or replaces.
- **Sections:** answer the buyer's questions in order (what is it -> does it work -> what does it cost -> what are its limits -> what happens next).
- **Proof:** attach a number, name, date, or live artifact to every claim. If none exist, write a smaller true sentence instead of a larger vague one.
- **CTA:** name the concrete next step ("Build January's roster", "Kirim jadwal Januari"), not generic filler ("Get started", "Learn more", "Mulai sekarang").

Full EN and ID rewrite tables live in [references/copy-rules.md](references/copy-rules.md).

### 3. Choose a spine & study live references (`DESIGN.md`)

Commit to one structural spine instead of averaging several:

| Spine | Use when | Hero is |
|---|---|---|
| **Artifact-led** | The output is visual: schedule, editor, report, code | The real artifact, not a fake mockup |
| **Editorial** | An argument, launch essay, or clear point of view | A specific sentence worth reading |
| **Catalogue** | Many items, docs topics, or plans to compare | A dense, scannable index |
| **Utility** | A tool, calculator, app, docs, or reference | The working input or surface itself |
| **Narrative** | Case study, portfolio, or about page | A specific story with a date and place |

For dashboards, docs, pricing pages, portfolios, and auth flows, apply the surface-specific rules in [references/page-types.md](references/page-types.md) and design full UI states (`default`, `loading`, `empty`, `error`, `edge`), not just the happy path.

Rules: 4 to 8 sections for marketing pages; one dominant focal point per viewport; alternate dense and quiet bands; delete any section that exists only to fill a template slot.

**Study -> Extract -> Adapt loop (when referencing real websites):**

1. Pick **at most three references**, one per job (structure, typography, proof/components), using [references/reference-sites.md](references/reference-sites.md) or browsing live directories and public design systems in [references/inspiration-sources.md](references/inspiration-sources.md).
2. Extract concrete decisions (type scale, tracking, radius ladder, grid symmetry, section order, proof placement) into a project `DESIGN.md` using [assets/design-md-template.md](assets/design-md-template.md).
3. Borrow the **structural grammar**, never proprietary logos, copyrighted text/illustrations, or verbatim palette+font clones from a single brand. Swap in the user's palette and typeface so the page passes the blur test.

**Mode C: Clean-Room Rebuild Protocol (URL -> Original Rebuild):**

When the user provides a reference website URL and asks to recreate its layout, UI craft, typography scale, or motion feel with clean original code, run this strict 3-stage loop (via CLI or MCP server `scripts/cleanroom_mcp.py`):

1. **Study (`cleanroom_study`):** Run `python3 scripts/cleanroom_study.py <url>` (or MCP tool `cleanroom_study`) to measure `1440 / 768 / 390px` geometry, computed typography, WCAG/APCA palette, radii/shadows, CSS transitions, `@keyframes`, and live `:hover` deltas into `references/cleanroom/<slug>/` (`DESIGN_BLUEPRINT.md`, `cleanroom_spec.json`, and 3 viewport PNGs). Never inspect or copy raw HTML, CSS, JS, logos, or brand copy from the target.
2. **Build (100% original):** Author fresh semantic HTML/CSS/components from the measured blueprint and screenshots, substituting the user's brief, domain copy, original brand assets, and accessible palette/font tokens. Always add `@media (prefers-reduced-motion: reduce)` and visible `:focus-visible` states.
3. **Check & Refine (`cleanroom_compare`):** Run `python3 scripts/cleanroom_study.py --compare <build.html> --against references/cleanroom/<slug>/cleanroom_spec.json` (or MCP tool `cleanroom_compare`). Loop until zero overflow on `1440/768/390px`, typography/cadence/motion parity passes, and `slop_lint >= 85` (0 critical).

### 4. Set design tokens & icons before building components

Avoid both classic AI slop (violet/pink gradients on dark glass) **and** rebound anti-slop slop (reusing warm beige `#f5f2ea` + serif + forest green on every project). Pick a palette from the product's physical world using the six WCAG-verified starter kits in [references/design-tokens.md](references/design-tokens.md) and starter CSS in [assets/tokens-starter.css](assets/tokens-starter.css).

- **Type:** one family, or one display plus one text face (add monospace only for code/data). 3 to 6 content sizes and 2 weights. Body 16-19px, line-height 1.5-1.65, measure 60-75 characters. Display 48-80px at line-height 1.0-1.12 and tight tracking (-0.01 to -0.04em); normal tracking below 24px.
- **Color:** one accent on under 10% of the surface; 4 tinted neutrals; normal text contrast >= 4.5:1 (large >= 3.0:1). Keep gradients inside a product artifact or single brand asset, never as the default page wash.
- **Space:** 4/8px scale. Desktop section padding 64-120px; mobile 40-64px. Group with proximity and 1px rules before adding cards.
- **Radius:** 2-8px for surfaces and controls, up to 12px for cards, 999px only for small pills/tags. Never apply 22-40px rounding to every container.
- **Shadow:** elevation only, low opacity, short offset. No colored glow (`box-shadow` or `filter: drop-shadow` with `0 0 Npx`).
- **Icons:** pick one SVG family from [references/icon-system.md](references/icon-system.md) (`mono-line`, `solid-geometric`, `hairline-editorial`, or `duotone-ink`) using `currentColor`; never mix stroke weights or decorate with emoji/sparkles.
- **Motion & focus:** 120-240ms ease-out for state changes only. Always include visible `:focus-visible` outlines and `@media (prefers-reduced-motion: reduce)`.

### 5. Lint and verify contrast deterministically

Run the zero-dependency Python scripts from this skill's directory (Python 3.11+), or wire `scripts/cleanroom_mcp.py` as a local stdio MCP server in OpenCode/Claude/Gemini CLI (`python3 scripts/cleanroom_mcp.py --print-opencode-config`):

```bash
# Full lint (HTML, CSS, SCSS, Tailwind classes, Vue, Svelte, Astro, JSX, TSX)
python3 scripts/slop_lint.py /path/to/project --min-score 85 --check-contrast

# Redesign preservation guard (Mode B: ensure no link/form/input/handler/#id is lost)
python3 scripts/slop_lint.py /path/to/project --before .slop-before.json
python3 scripts/slop_lint.py /path/to/project --kept .slop-before.json --check-contrast
python3 scripts/slop_lint.py /path/to/project --kept .slop-before.json --allow-drop "/legacy-*"

# Clean-Room Rebuild study & parity gate (Mode C)
python3 scripts/cleanroom_study.py https://reference.example/
python3 scripts/cleanroom_study.py --compare build/index.html --against references/cleanroom/<slug>/cleanroom_spec.json

# Machine-readable or PR-ready reports
python3 scripts/slop_lint.py /path/to/project --format markdown
python3 scripts/slop_lint.py /path/to/project --format sarif > slop.sarif

# Standalone WCAG 2.1 contrast audit with nearest passing hex suggestions
python3 scripts/token_contrast.py /path/to/page.html --suggest
python3 scripts/token_contrast.py --pair "#6b675c" "#f5f2ea" --suggest
```

Use `.sloplint.json` (see `.sloplint.example.json`) or targeted inline comments (`<!-- slop-ignore: css.purple -->`, `/* slop-ignore-next-line: css.glass */`) when a legitimate brand asset triggers a rule. Note that count-based rules intentionally allow small legitimate usage (`css.glass` triggers above `1`, `css.radius` above `3`, `css.center` above `5` - run `--list-rules` to inspect all thresholds).

Required to ship: score **>= 85/100**, **zero critical findings**, and **zero WCAG AA contrast failures**.

### 6. Run the human pass

Deterministic linters catch vocabulary, visual defaults, and broken structure; they cannot judge whether the argument convinces a skeptical buyer. Score the page against [references/rubric.md](references/rubric.md) (8 dimensions, 0-2 each) and apply five quick tests:

- **Five-second test:** a stranger can state what it is and who it is for without scrolling.
- **Substitution test:** swap in a competitor's logo; if the copy still fits, rewrite it.
- **Squint test:** one clear focal point per viewport and obvious reading order.
- **Delete test:** remove each section mentally; if nothing is lost, leave it deleted.
- **Read-aloud test:** cut any sentence you would feel awkward saying to a customer in person.

### Optional companion skill: Vercel deployment

Deployment is intentionally separated so routine UI/design tasks do not load deployment instructions. Only when the user explicitly asks to deploy a finished site to Vercel, load [skills/vercel-gated-deploy/SKILL.md](skills/vercel-gated-deploy/SKILL.md) (which runs `scripts/deploy_vercel.py` with the `slop_lint.py` quality gate).

## Hard Rules

1. Zero lorem ipsum, "Your headline here", "Acme", `[TBD]`, or placeholder image URLs (`placehold.co`, `picsum.photos`) in shipped site deliverables.
2. Zero invented proof. If a metric or customer quote does not exist, shrink the claim or omit the block.
3. Full documents have exactly one `<h1>`, a `<main>` landmark, a `<meta name="viewport">`, and a descriptive `<title>`.
4. One accent color justified in one sentence tied to the product's world. No default violet/pink gradient hero.
5. No emoji as UI icons, eyebrow prefixes, or bullet markers.
6. No three-card equal feature grid unless there are genuinely three equal capabilities.
7. Every link resolves. Zero `href="#"`, empty `href=""`, `javascript:void(0)`, or broken `#id` anchors.
8. Mobile navigation remains usable at 360px (never hide `<nav>` with `display: none` without a fallback).
9. Visible keyboard focus (`:focus-visible`) and `@media (prefers-reduced-motion: reduce)` on every animated or smooth-scrolling page.
10. One consistent Indonesian register when writing in Bahasa Indonesia (`Anda` OR `kamu`, never mixed).

## Gotchas

- **Anti-slop monotony:** do not copy `examples/clean-landing.html`'s warm paper + serif + moss palette onto every site. Match the domain.
- **Copying surfaces instead of decisions:** when asked to imitate a reference site, document its layout/scale/proof in `DESIGN.md` and swap in original colors, typography, copy, and assets.
- **Rationalizing defaults:** reject excuses like *"users expect a placeholder number for now"*, *"purple looks modern"*, or *"three cards balance the grid"*. Use real data or drop the block.
- **Docs pages showing examples:** `slop_lint.py` skips `<code>` and `<pre>` text by default so documentation examples do not cause false positives (`--lint-code` to opt in).
- **Legitimate brand colors:** if the client's real brand color is purple or indigo, disable `css.purple` in `.sloplint.json` instead of hacking around the linter.

## Reference Files

- [references/icon-system.md](references/icon-system.md) - 48 custom SVG icons across 4 styles (`mono-line`, `solid-geometric`, `hairline-editorial`, `duotone-ink`), 3 brand marks, `<symbol>` sprite, and authoring rules.
- [references/inspiration-sources.md](references/inspiration-sources.md) - curated directory of galleries, public design systems, typography/layout tools, and the Study -> Extract -> Adapt protocol.
- [references/github-references.md](references/github-references.md) - 17 open-source anti-slop web GitHub repositories and companion scanners.
- [references/design-tokens.md](references/design-tokens.md) - six WCAG-verified starter palettes, font pairings, and Tailwind v4 `@theme` starter.
- [references/page-types.md](references/page-types.md) - layout and density rules for dashboards, docs, pricing, portfolios, auth, and web apps.
- [references/slop-patterns.md](references/slop-patterns.md) - 22 named AI and template slop patterns with concrete replacements.
- [references/copy-rules.md](references/copy-rules.md) - headline formulas, EN/ID banned-word tables, proof hierarchy, and editing passes.
- [references/reference-sites.md](references/reference-sites.md) - 14 illustrative homepage case studies (directional design notes to borrow and defaults to skip).
- [references/rubric.md](references/rubric.md) - 8-dimension human review (0-16) and ship checklist.

## Templates (`assets/`)

- [assets/brief-template.md](assets/brief-template.md) - six-line brief + reference decision log.
- [assets/copy-deck-template.md](assets/copy-deck-template.md) - plain-text copy deck written before markup.
- [assets/design-md-template.md](assets/design-md-template.md) - 9-section `DESIGN.md` template for extracting and adapting real reference websites.
- [assets/icons/sprite-mono-line.svg](assets/icons/sprite-mono-line.svg) - single-asset SVG `<symbol>` sprite (plus 48 standalone SVGs and 3 brand marks under `assets/icons/`).
- [assets/tokens-starter.css](assets/tokens-starter.css) - ready-to-use CSS custom property skeleton with `:focus-visible`, skip link, and `prefers-reduced-motion`.

## Definition of Done

- `slop_lint.py` score >= 85/100 with zero critical findings (`--check-contrast` clean).
- `rubric.md` score >= 13/16 with no dimension at 0.
- Six-line brief, copy deck, and (when studying references) `DESIGN.md` match the shipped page.
- All links, internal `#id` anchors, images, and form actions resolve (for redesigns, `--kept .slop-before.json` passes with zero unplanned drops).
- Verified at 360px, 768px, and 1440px with usable mobile navigation, visible `:focus-visible` states, and honored `prefers-reduced-motion`.

## v3.0.0 Modular Skills, Contracts, & Verified Reference Builds

For multi-step production builds, pair this entrypoint with the modular skills under `skills/`:

- `skills/anti-slop-core/SKILL.md`: 3-tier rules, `FACTS.md` / `DESIGN.md` / `SPRINT_CONTRACT.md` workflow, and Layer 0 gate (`--design`, `--facts`, `--check-contrast`, `--check-agent-read`, `--check-code`).
- `skills/anti-slop-ui/SKILL.md`: `scripts/deal.py`, mobile `<pre tabindex="0">` horizontal code scroll, non-wrapping tab bars with right-edge fade hints, `>=44px` touch targets, `<=600px` stacked ARIA tables, font honesty (self-host `.woff2` or system stack), `color-scheme: dark` + dark scrollbars, and `<noscript>`/`prefers-reduced-motion` fallbacks.
- `skills/anti-slop-copy/SKILL.md`: EN/ID anti-slop copy, actionable CTAs, sourced metrics, initial-HTML *Agent Read* parity, and SEO/OG/Twitter share metadata (`og:image` `1200x630`).
- `skills/anti-slop-eval/SKILL.md`: Independent Evaluator protocol across `320`-`1920px`, keyboard Tab/Arrow checks, `200%` zoom, No-JS, APCA smallest-text contrast, and honest Swap Test.

Study all three Chromium-verified reference builds in `examples/v3/` (never anchor on a single vertical):

- `examples/v3/api-provider-kirimhook/` (Dark Software API Provider + `og-image.png`)
- `examples/v3/service-bengkelcatat/` (Light Indonesian Service SaaS)
- `examples/v3/tech-meterlab/` (Dark Technical Audio Tool)

## Real User Critique & Non-Regression Protocol

When responding to a user's visual or UX critique, never patch blindly or ship a screenshot with a known defect:

1. Pinpoint the exact selector and DOM bounding box (`scripts/browser_gate.py` checks mobile edge gutters `>= 4px`, clipped tables/containers, and bloated mobile sticky headers).
2. Patch only the targeted selector block (never blind first-match string replacement).
3. Re-run `slop_lint.py --kept` + `browser_gate.py` AND inspect the fresh screenshots yourself before replying; loop until every critiqued issue is resolved with zero regressions.
