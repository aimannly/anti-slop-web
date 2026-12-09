---
name: anti-slop-core
description: Core 3-tier anti-slop filter, contract workflow (FACTS.md, DESIGN.md, SPRINT_CONTRACT.md), and deterministic Layer 0 gate for any website or UI task.
compatibility: Requires Python 3.11+ (zero external dependencies) and the anti-slop-web scripts/ directory.
---

# anti-slop-core

Use this core skill on every UI, landing page, or copy task. Load specialist skills (`anti-slop-ui`, `anti-slop-copy`, `anti-slop-eval`) only when the task needs them.

## 1. Filter != Style Guide != Factual Truth
- `FACTS.md` is the sole source of truth for numbers, prices, features, certifications, and quotes. Never invent missing proof; omit sections marked `none`. Mark interactive sample/demo blocks explicitly with `data-sample="true"` and a visible sample label.
- `DESIGN.md` holds the binding `:root` tokens, Brand Test, and Dials (`ENERGY`, `RHYTHM`, `MOTION`). If `DESIGN.md` is absent, run `python3 scripts/deal.py --kind <kind> --write-design DESIGN.md` or label the output **draft without direction**.
- `SPRINT_CONTRACT.md` locks the 4 grading weights (*Design Quality, Originality, Craft, Functionality*) before writing code.

## 2. Three-Tier Rules
1. **Hard Gate (blocking):** factual integrity (`--facts`), WCAG 2.2 + APCA contrast (`--check-contrast`), zero placeholders, zero dead controls, code/supply-chain hygiene (`--check-code`), and initial-HTML *Agent Read* parity (`--check-agent-read`).
2. **Purpose-Gate (requires rationale in `DESIGN.md`):** gradients, dark themes, cards, motion, or WebGL. Never ban blindly; reject only when decorative without purpose.
3. **Quality Locks:** `:root` token compliance (`--design`), slop density (<3 tells together), clean semantic HTML, and zero unhosted external font names.

## 3. Verified Reference Archetypes (`examples/v3/`)
Study all three Chromium-verified reference builds (do not anchor only on one vertical):
- `examples/v3/api-provider-kirimhook/`: Dark Software API Provider (interactive sandbox, dark scrollbars, stacked mobile table, ARIA tabs, `<noscript>` fallbacks, OG/Twitter preview).
- `examples/v3/service-bengkelcatat/`: Light Indonesian Service SaaS (split hero with live SPK board, branch pricing calculator, transparent shipped-vs-unbuilt section).
- `examples/v3/tech-meterlab/`: Dark Technical Audio Tool (product-first hero, live loudness target inspector, APCA-verified dark muted tokens).

## 4. Modes & Layer 0 Delivery Gate
- **`during` mode:** build against contracts, then run Layer 0 before handing off:
  ```bash
  python3 scripts/slop_lint.py <target> --design DESIGN.md --facts FACTS.md --check-contrast --check-agent-read --check-code
  ```
- **`after` mode:** run the audit first, present numbered findings with line numbers, and wait for user approval before editing.
