# Architecture Blueprint — `anti-slop-web` v3.0.0

Status: **Approved (Stage 1 in progress)**  
Target Runtime: **Python 3.11+ (zero external dependencies for Layer 0)** + optional **Node 22 / Playwright** for Layer 1–2.

## 1. Core Design Principles

1. **Separate Filter, Visual Direction, and Factual Truth:**
   - `FACTS.md` locks what actually exists (metrics, pricing, real features vs not built yet, verified proof, `NOT YET AVAILABLE`, `DO NOT SAY`).
   - `DESIGN.md` locks visual direction (binding `:root` CSS custom properties, Identity & Brand Test, Palette Usage Rules, Component Anatomy & States, Dials `ENERGY / RHYTHM / MOTION`).
   - `anti-slop-web` filters slop and verifies compliance deterministically without forcing every page into a sterile "warm paper" default (Gen-2 AI slop).
2. **Three-Tier Rule Hierarchy:**
   - **Hard Gate (blocking):** factual integrity (`--facts`), WCAG 2.2 + APCA contrast, zero placeholders, zero console errors/overflow, zero slopsquatting, and initial-HTML *Agent Read* parity.
   - **Purpose-Gate (requires written rationale in `DESIGN.md`):** gradients, dark themes, card grids, motion, or WebGL.
   - **Quality Locks:** slop tell density, `:root` token consistency (`--design`), editorial cadence, and AST code hygiene.
3. **Fail-Fast Three-Layer Verification (Token-Efficient):**
   - **Layer 0 (0 Vision tokens, Python 3.11+ zero-dep):** `slop_lint.py --design DESIGN.md --facts FACTS.md --check-contrast --check-agent-read --check-code` + `token_contrast.py` (WCAG 2.2 + APCA).
   - **Layer 1 (0 Vision tokens, Playwright):** `browser_gate.mjs` across 5 viewports (`1440`, `1024`, `820`, `768`, `390`) checking HTTP 200, zero console errors, zero horizontal overflow, `@axe-core/playwright` (`serious`/`critical`), APCA computed styles, and real scripted interactions.
   - **Layer 2 (Independent Evaluator, isolated context):** `anti-slop-eval` reading `SPRINT_CONTRACT.md`, 3 temporal screenshots (**Before / During / After**, `animations: 'disabled'`), and human-curated *Fail Anchors* (including Gen-1 neon purple and Gen-2 sterile warm-paper). Evicts old screenshots between rounds; capped at **3 rounds** (*Stop Hook*).

## 2. Target Repository Layout

```text
anti-slop-web/
├── skills/
│   ├── anti-slop-core/SKILL.md
│   ├── anti-slop-ui/SKILL.md
│   ├── anti-slop-copy/SKILL.md
│   ├── anti-slop-eval/SKILL.md
│   └── vercel-gated-deploy/SKILL.md
├── contracts/
│   ├── FACTS.template.md
│   ├── DESIGN.template.md
│   └── SPRINT_CONTRACT.template.md
├── scripts/
│   ├── deal.py
│   ├── slop_lint.py
│   ├── slop_lint_pkg/
│   │   ├── rules_copy.py
│   │   ├── rules_visual.py
│   │   ├── facts_check.py
│   │   ├── design_check.py
│   │   ├── agent_read.py
│   │   └── code_hygiene.py
│   ├── token_contrast.py
│   └── browser_gate.mjs
└── eval/
    ├── anchors/
    └── corpus_realworld/
```

## 3. Delivery Roadmap

- **Stage 1 — Contracts & Layer 0 Core:** Contract templates (`FACTS`, `DESIGN`, `SPRINT_CONTRACT`), WCAG 2.2 + APCA in `token_contrast.py`, `--facts`, `--design`, `--check-agent-read`, EN/ID negative-parallelism & manufactured-hook rules, and `<label>` false-positive fix in `copy.placeholder`.
- **Stage 2 — Programmatic Dealing & Modular Skills:** `scripts/deal.py` (6 business kinds, 11 tested hero layouts, non-slop palettes/fonts, 1–2 dealt moments) + split into 5 modular skills + `eval/anchors/` Fail Anchors.
- **Stage 3 — Layer 1–2 Browser Gate & Code/Supply-Chain Hygiene:** `scripts/browser_gate.mjs` (Playwright 5-viewport + `axe-core` + temporal screenshots + 3-round Stop Hook) and `code_hygiene.py` (AST error-masking/duplication + lockfile anti-slopsquatting).
- **Stage 4 — Non-Circular Visual & Functional Benchmark:** Re-evaluate real sites built with `FACTS.md` + `DESIGN.md` + real browser screenshots + independent Evaluator scoring.
