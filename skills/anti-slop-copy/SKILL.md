---
name: anti-slop-copy
description: Anti-slop English and Indonesian copywriting, factual claim grounding against FACTS.md, SEO/social metadata, and Agent-Read readiness for AI buyer agents.
compatibility: Requires Python 3.11+ (scripts/slop_lint.py --facts --check-agent-read) and pairs with anti-slop-core.
---

# anti-slop-copy

Load together with `anti-slop-core` when writing or auditing website headlines, body copy, pricing, CTAs, or structured data.

## 1. Human-First Anti-Slop Copy (EN & ID)
- Eliminate AI rhetorical tells: negative parallelism (*"It's not just X, it's Y"* / *"Bukan sekadar X, melainkan Y"*), manufactured hooks (*"In today's rapidly evolving..."* / *"Di era digital yang terus berkembang"*), repeated em dashes, bold lead-ins on every bullet, and buzzwords (*seamless, empower, leverage*).
- Apply the **25/50/25 rule**: human writes raw facts first (25%), AI tightens structure (50%), human edits final pass (25%).
- Re-audit all numbers, dates, and claims against `FACTS.md` **after** rewriting: AI edits often smuggle in unverified claims.
- **Actionable CTAs & Sourced Metrics:** Point primary CTAs directly to the real signup/activation action (`mailto:`, form, or route), never loop back to `#pricing`. Link every measured metric (e.g., `42 ms p95`) to its status/source page or mark it explicitly as sample data (`data-sample="true"`).

## 2. Agent-Read, SEO, & Social Share Metadata
Most AI buyer agents read raw HTML without executing JavaScript. Ensure initial SSR/static HTML states all 5 shortlist facts clearly:
1. What the product does and for whom (1 plain sentence).
2. Exact price, currency, and trial/return policy (all advertised tiers visible in initial HTML, not hidden behind JS clicks).
3. Vendor's own real security/compliance status (only if in `FACTS.md`).
4. Named integrations in visible text (never logo images without text).
5. Concrete next step to start or buy.

Always ship:
- `application/ld+json` (`Organization`, `Product` + `Offer`) matching visible page text 100%, verified via `--check-agent-read`.
- `<meta name="description">`, `<link rel="canonical">`, Open Graph (`og:title`, `og:description`, `og:type`, `og:url`, `og:image` `1200x630`), and Twitter Card (`summary_large_image`, `twitter:title`, `twitter:description`, `twitter:image`).
- An explicit HTML comment warning whenever `.example` domains or placeholder addresses are used so they are replaced before production.
