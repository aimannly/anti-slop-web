# GitHub Repositories: Anti-Slop AI & Web Design Reference Stack

Curated directory of 17 open-source GitHub repositories dedicated to preventing AI slop in generated websites, frontend interfaces, design systems, and supporting code/copy. Use this file when:

- Evolving `anti-slop-web` with new rules, checklists, or browser-verification scripts.
- Pairing `anti-slop-web` with complementary agent skills or `DESIGN.md` libraries.
- Studying how other deterministic slop scanners structure their AST/CSS/visual checks.

## 1. Anti-slop frontend design skills (purpose-built for websites)

| Repository | URL | Focus & highlights | What to borrow for your workflow |
|---|---|---|---|
| **pbakaus/impeccable** | https://github.com/pbakaus/impeccable | Design vocabulary skill for coding agents (docs: https://impeccable.style/). Ships **62 deterministic slop rules**, steering commands (`critique`, `audit`, `polish`, `bolder`, `quieter`, `live`), P0-P3 severity ranking, and hooks that run on every UI edit. Explicitly flags *rebound slop* ("AI beige + italic serif"). | Pre-edit/post-edit hook workflow, `PRODUCT.md` + `DESIGN.md` memory files, and sharp vocabulary commands instead of vague "make it pop" prompts. |
| **nutlope/hallmark** | https://github.com/nutlope/hallmark | Anti-AI-slop design skill by Together AI. Ships 50 material-based themes, 755 openly licensed photos, hero-first cold review, and `sloplint.mjs --render` across 8 viewport widths. | Redesign preservation contract (`--before` records all existing links, inputs, handlers, headings; `--kept` fails the redesign if any go missing). |
| **AntonioCardenas/unmistakable** | https://github.com/AntonioCardenas/unmistakable | MIT-licensed anti-slop frontend skill with a **57-rule offline Python stdlib scanner**, SARIF output, 18-gate ship checklist, living `DESIGN.md` motif inventory, and built-in SEO/GEO (`JSON-LD` validation). | Visitor Modes (`Persuade`, `Operate`, `Read`, `Experience`), "one graphic language" icon/motif inventory, and positive + false-positive test pairs for every rule. |
| **nextlevelbuilder/ui-ux-pro-max-skill** | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill | Large community UI/UX design-intelligence skill with a built-in BM25 recommendation engine across 22 frameworks, styles, palettes, font pairings, and industry-specific anti-patterns. | Domain-to-palette reasoning and edge-case production rules (reflow under zoom, chip wrapping with `+n` disclosure, non-colour badge cues). |
| **leonxlnx/taste-skill** | https://github.com/leonxlnx/taste-skill | `design-taste-frontend` agent skill focused on art direction, credited open-archive photography, quiet micro-interactions, real browser checker (Chrome/Chromium), and a final finish gate. | One-section-per-screen discipline and verifying rendered output in a headless browser before declaring done. |
| **Krirox/anti-ai-slop-skills** | https://github.com/Krirox/anti-ai-slop-skills | Lightweight, prompt-portable `SKILL.md` built around 4 root causes of slop (*no hierarchy, no specificity, no restraint, no opinion*), a 0-30 slop rubric, and the meta-rule *"What did I do here that another AI wouldn't?"* | Mandatory **full UI state coverage** check: `empty`, `loading`, `error`, `edge`, and `zero` states (not just the happy path). |
| **vijay2411/Anti-Slop-FrontEnd** | https://github.com/vijay2411/Anti-Slop-FrontEnd | Meta-skill pack orchestrating routing by vibe, hard-blocking 14 slop patterns, a rationalization table, and a 3-phase `verify-frontend-render` Playwright check at `375 / 768 / 1440px`. | The **rationalization table** technique (blocking common LLM excuses for keeping defaults) and mandatory multi-width visual verification. |
| **aladicf/better-web-ui** | https://github.com/aladicf/better-web-ui/blob/main/skills/frontend-design/reference/ai-slop-detection.md | Focused reference catalogue documenting visual tells (purple-blue gradient syndrome, neon-on-dark, glassmorphism overuse, icon-above-heading templates, safe-shadow boxes). | Diagnostic cold-read questions and concise visual-smell checklists. |

## 2. Official vendor frontend & web interface skills

| Repository | URL | Focus & highlights | What to borrow |
|---|---|---|---|
| **anthropics/skills (`frontend-design`)** | https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md | Official Anthropic `frontend-design` Agent Skill for distinctive, production-grade web interfaces that avoid generic AI aesthetics. | Tight, high-freedom skill phrasing that avoids over-constraining creative direction. |
| **vercel-labs/web-interface-guidelines** | https://github.com/vercel-labs/web-interface-guidelines | Canonical Web Interface Guidelines maintained by Vercel Labs (interactive ergonomics, accessibility, typography, animation, forms). | Precision rules for focus rings, `tabular-nums`, keyboard flows, and responsive ergonomics. |
| **vercel-labs/agent-skills (`web-design-guidelines`)** | https://github.com/vercel-labs/agent-skills/blob/main/skills/web-design-guidelines/SKILL.md | Agent Skill wrapping pinned snapshots of Vercel's Web Interface Guidelines for deterministic `file:line` UI audits. | Pinning upstream rule snapshots with commit SHA + SHA-256 and emitting terse `file:line` audit reports. |

## 3. `DESIGN.md` repositories (real brand systems readable by AI)

`DESIGN.md` (introduced by Google Stitch) captures a real website's design tokens, typography, spacing, and component rules in plain Markdown so any coding agent can read them directly.

| Repository | URL | Focus & highlights | Best use |
|---|---|---|---|
| **VoltAgent/awesome-design-md** | https://github.com/VoltAgent/awesome-design-md | Massive community collection of extracted `DESIGN.md` analyses for popular web products (also browsable via https://getdesign.md/). | Study how specific products structure tokens, spacing, and elevation; mix decisions from 2-3 brands instead of cloning one verbatim. |
| **VoltAgent/official-design-md** | https://github.com/VoltAgent/official-design-md | Tracker of **first-party** `DESIGN.md` files published directly by companies themselves (e.g. Ant Design, Atlassian, Clerk, Juspay, Microsoft FAST). | Authoritative examples of how engineering teams document their own design systems for AI agents. |
| **VoltAgent/awesome-claude-design** | https://github.com/VoltAgent/awesome-claude-design | Curated set of 68 ready-to-use `DESIGN.md` files formatted for drop-in agent scaffolding. | Fast structural benchmarking when starting a new web project. |

## 4. Companion code-slop & prose-slop scanners

Pair these with `scripts/slop_lint.py` when auditing full-stack web repositories:

| Repository | URL | Layer covered | Why pair it |
|---|---|---|---|
| **scanaislop/aislop** | https://github.com/scanaislop/aislop | TypeScript, JavaScript, Python, Go, Rust, Ruby, PHP **code slop** (50+ deterministic rules). | Catches narrative comments, swallowed exceptions, `as any` casts, dead code, and oversized functions in React/Next/backend logic. |
| **flamehaven01/ai-slop-detector** | https://github.com/flamehaven01/ai-slop-detector | Static stub/code slop detector with SHA-256 bound AI work orders (`snapshot` / `prove` loop). | Strong architecture reference for verifying that an agent *actually fixed* a finding rather than hiding it with a suppression comment. |
| **antydizajn/ai-slop-detect** | https://github.com/antydizajn/ai-slop-detect | **Prose & Markdown** LLM pattern linter (70+ phrase patterns, em-dash density, decorative emoji clusters). | Complements `slop_lint.py` on blog posts, changelogs, and README docs outside HTML markup. |

## 5. Recommended combinations by task

- **Greenfield marketing site / portfolio:** `anti-slop-web` + 1-2 `DESIGN.md` references from `VoltAgent/awesome-design-md` + `scripts/slop_lint.py --check-contrast`.
- **Full-stack React / Next.js web app:** `anti-slop-web` + `vercel-labs/web-interface-guidelines` + `scanaislop/aislop` (for `.ts`/`.tsx` logic hygiene).
- **Redesigning an existing ugly site:** `anti-slop-web` (Mode B: Audit) + ideas from `pbakaus/impeccable` (`critique`/`audit` loop) and `nutlope/hallmark` (inventory every existing link, form field, and handler before rewriting).
- **Strengthening `anti-slop-web` next (roadmap ideas inspired by these repos):**
  1. ~~Add a `--before` / `--kept` snapshot command to `slop_lint.py`~~ *(shipped in v2.2.0!)*
  2. Add optional Playwright visual verification (`360 / 768 / 1440px` screenshots + console error check) when a browser runtime is available.
  3. Add optional `JSON-LD` structured-data syntax checks for public marketing pages (inspired by `unmistakable`).
