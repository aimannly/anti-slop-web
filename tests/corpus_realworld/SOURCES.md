# Real-World Holdout Corpus Sources

This directory (`tests/corpus_realworld/clean/` and `tests/corpus_realworld/slop/`) stores **self-contained, complete, non-truncated HTML snapshots of real external websites** fetched via `scripts/fetch_realworld.py`. Every snapshot has:
- External `<link rel="stylesheet">` CSS fetched and **inlined** into `<style>` tags (with relative `url(...)` rewritten to absolute URLs) so pages render with their real styling when opened locally (`file://`) and expose real CSS rules to `slop_lint.py`.
- Relative image/media URLs rewritten to absolute URLs.
- Runtime `<script>` tags stripped (preserving `application/ld+json`) so SPA hydration scripts never crash or blank out local offline previews.
- Full HTML integrity verified (`<!doctype html>`/`<html>`, closing `</html>`, `>= 80` visible words, and Headless Chromium local render check).

- **`clean/`** contains genuine human-crafted OSS, documentation, editorial, and Indonesian reference websites.
- **`slop/`** contains **genuine AI-generated websites** (Vercel v0 Next.js SSR deployments and AI-built landing pages in English and Indonesian — not normal human-designed commercial SaaS sites).

> **Status (v3.0.2 · Captured 2026-12-10):** Populated with **36 verified self-contained external websites** — **24 English** (`14` clean, `10` AI-generated) and **12 Indonesian** (`4` clean, `8` AI-generated). Full per-site rule logs are recorded below and in [`EVAL_LOG.json`](EVAL_LOG.json).

## Reproduce locally

```bash
# Re-evaluate committed snapshots offline (zero network required)
make eval-realworld

# Re-fetch fresh self-contained snapshots from the manifest
python3 scripts/fetch_realworld.py
```

## Clean pages (`clean/` · 18 sites)

| Filename | Lang | Origin | Source URL | Bytes | Inline CSS | Words | Score | Grade | Triggered Rules |
|---|---|---|---|---:|---:|---:|---:|---|---|
| `en_postgresql.html` | `en` | Human-crafted OSS | https://www.postgresql.org/ | 278,531 | 256,796 (3 sheets) | 988 | 71.5 | C | `a11y.empty-control`, `a11y.low-contrast`, `a11y.unlabelled-input`, `copy.exclamation`, `copy.generic-cta`, `css.center`, `structure.missing-main` |
| `en_python.html` | `en` | Human-crafted OSS | https://www.python.org/ | 558,962 | 516,322 (4 sheets) | 1,115 | 68.5 | C | `a11y.low-contrast`, `copy.generic-cta`, `css.center`, `css.glow`, `css.no-reduced-motion`, `structure.dead-links`, `structure.h1` |
| `en_go.html` | `en` | Human-crafted OSS | https://go.dev/ | 165,364 | 115,172 (2 sheets) | 1,100 | 68.5 | C | `a11y.empty-control`, `a11y.img-alt`, `a11y.low-contrast`, `copy.generic-cta`, `css.center`, `structure.dead-links` |
| `en_rust.html` | `en` | Human-crafted OSS | https://www.rust-lang.org/ | 125,050 | 108,505 (4 sheets) | 520 | 68.0 | C | `a11y.low-contrast`, `copy.empower`, `copy.exclamation`, `copy.generic-cta`, `copy.lightning-fast`, `copy.supercharge`, `css.center`, `css.glow` |
| `en_zig.html` | `en` | Human-crafted OSS | https://ziglang.org/ | 24,471 | 13,254 (3 sheets) | 467 | 70.0 | C | `a11y.empty-control`, `a11y.img-alt`, `a11y.low-contrast`, `a11y.no-focus-visible`, `copy.generic-cta`, `copy.leverage`, `css.center`, `structure.h1` |
| `en_htmx.html` | `en` | Human-crafted OSS | https://htmx.org/ | 28,046 | 9,950 (1 sheets) | 363 | 85.0 | B | `a11y.low-contrast`, `copy.generic-cta`, `css.center`, `structure.h1` |
| `en_buttondown.html` | `en` | Human-crafted indie SaaS | https://buttondown.com/ | 161,036 | 115,702 (1 sheets) | 828 | 51.0 | D | `a11y.low-contrast`, `copy.cutting-edge`, `copy.enterprise-grade`, `copy.question-headline`, `copy.seamless`, `css.center`, `css.glass`, `css.purple`, `structure.missing-main` |
| `en_plausible.html` | `en` | Human-crafted OSS SaaS | https://plausible.io/ | 132,615 | 55,780 (2 sheets) | 1,357 | 55.0 | D | `a11y.empty-control`, `a11y.img-alt`, `a11y.low-contrast`, `a11y.unlabelled-input`, `copy.emoji`, `css.center`, `css.no-reduced-motion`, `css.purple` |
| `en_kernel.html` | `en` | Human-crafted OSS | https://www.kernel.org/ | 38,235 | 22,063 (1 sheets) | 296 | 82.0 | B | `a11y.empty-control`, `a11y.low-contrast`, `structure.h1`, `structure.missing-main` |
| `en_debian.html` | `en` | Human-crafted OSS | https://www.debian.org/ | 51,713 | 36,913 (4 sheets) | 299 | 70.0 | C | `a11y.empty-control`, `a11y.low-contrast`, `a11y.unlabelled-input`, `css.center`, `structure.broken-anchor`, `structure.h1`, `structure.missing-main` |
| `en_archlinux.html` | `en` | Human-crafted OSS | https://archlinux.org/ | 43,746 | 22,681 (2 sheets) | 813 | 71.5 | C | `a11y.low-contrast`, `copy.generic-cta`, `copy.unlock`, `css.center`, `structure.h1`, `structure.missing-main`, `structure.missing-viewport` |
| `en_nginx.html` | `en` | Human-crafted OSS | https://nginx.org/ | 15,639 | 8,156 (1 sheets) | 358 | 82.0 | B | `a11y.lang`, `a11y.low-contrast`, `a11y.no-focus-visible`, `structure.heading-skip`, `structure.missing-main` |
| `en_curl.html` | `en` | Human-crafted OSS | https://curl.se/ | 33,604 | 21,251 (1 sheets) | 532 | 85.0 | B | `a11y.low-contrast`, `structure.h1`, `structure.missing-main` |
| `en_jvns.html` | `en` | Human-crafted technical blog | https://jvns.ca/ | 165,473 | 45,299 (3 sheets) | 5,708 | 60.5 | D | `a11y.low-contrast`, `copy.emoji`, `copy.exclamation`, `copy.not-just`, `copy.tenx`, `css.center`, `css.no-reduced-motion`, `structure.heading-skip`, `structure.missing-main` |
| `id_petanikode.html` | `id` | Human-crafted ID dev portal | https://www.petanikode.com/ | 136,108 | 72,466 (1 sheets) | 664 | 63.0 | D | `a11y.empty-control`, `a11y.low-contrast`, `copy.emoji`, `copy.question-headline`, `css.glass`, `css.no-reduced-motion`, `css.purple`, `structure.h1`, `structure.missing-main` |
| `id_pandi.html` | `id` | Human-crafted ID registry | https://pandi.id/ | 198,386 | 165,242 (5 sheets) | 328 | 64.0 | D | `a11y.empty-control`, `a11y.low-contrast`, `a11y.unlabelled-input`, `copy.generic-cta`, `copy.id.generic-cta`, `css.center`, `css.no-reduced-motion`, `structure.dead-links`, `structure.h1`, `structure.heading-skip`, `structure.missing-main` |
| `id_bmkg.html` | `id` | Human-crafted ID agency | https://www.bmkg.go.id/ | 259,726 | 107,493 (1 sheets) | 1,047 | 54.0 | D | `a11y.low-contrast`, `copy.id.generic-cta`, `css.center`, `css.glass`, `css.no-reduced-motion`, `css.purple`, `css.radius`, `structure.dead-links`, `structure.h1` |
| `id_ugm.html` | `id` | Human-crafted ID university | https://ugm.ac.id/ | 1,551,082 | 1,369,310 (14 sheets) | 1,241 | 56.5 | D | `a11y.empty-control`, `a11y.low-contrast`, `a11y.unlabelled-input`, `css.center`, `css.glass`, `css.glow`, `structure.broken-anchor`, `structure.dead-links`, `structure.heading-skip`, `structure.missing-main` |

## Genuine AI-generated pages (`slop/` · 18 sites)

| Filename | Lang | Origin | Source URL | Bytes | Inline CSS | Words | Score | Grade | Triggered Rules |
|---|---|---|---|---:|---:|---:|---:|---|---|
| `en_v0_cuterabbit.html` | `en` | Vercel v0 (AI-generated) | https://cuterabbit.vercel.app/ | 116,065 | 70,876 (1 sheets) | 374 | 39.5 | F | `a11y.empty-control`, `a11y.low-contrast`, `copy.ai-powered`, `copy.bank-level`, `copy.question-headline`, `copy.streamline`, `css.center`, `css.gradient-text`, `css.no-reduced-motion`, `css.purple`, `proof.trusted-by`, `structure.dead-links`, `structure.missing-main` |
| `en_v0_wheat.html` | `en` | Vercel v0 (AI-generated) | https://v0-modern-landing-page-design-eight-wheat.vercel.app/ | 99,418 | 61,879 (1 sheets) | 407 | 54.0 | D | `a11y.empty-control`, `a11y.low-contrast`, `copy.ai-powered`, `copy.generic-cta`, `copy.question-headline`, `copy.streamline`, `css.center`, `css.no-reduced-motion`, `css.purple`, `proof.trusted-by`, `structure.dead-links`, `structure.missing-main` |
| `en_v0_gunx.html` | `en` | Vercel v0 (AI-generated) | https://gunx.vercel.app/ | 114,806 | 68,339 (1 sheets) | 402 | 46.5 | F | `a11y.empty-control`, `a11y.low-contrast`, `copy.ai-powered`, `copy.game-changer`, `copy.generic-cta`, `copy.question-headline`, `copy.streamline`, `css.center`, `css.glass`, `css.no-reduced-motion`, `css.purple`, `proof.trusted-by`, `structure.missing-main` |
| `en_v0_fawn.html` | `en` | Vercel v0 (AI-generated) | https://v0-modern-landing-page-design-eta-fawn.vercel.app/ | 59,144 | 20,203 (1 sheets) | 390 | 60.0 | D | `a11y.empty-control`, `a11y.low-contrast`, `copy.ai-powered`, `copy.generic-cta`, `copy.question-headline`, `copy.streamline`, `css.no-reduced-motion`, `css.purple`, `proof.trusted-by`, `structure.dead-links`, `structure.missing-main` |
| `en_v0_saas_nine.html` | `en` | Vercel v0 (AI-generated) | https://saa-s-landing-page-nine.vercel.app/ | 99,872 | 61,516 (1 sheets) | 392 | 43.0 | F | `a11y.empty-control`, `a11y.low-contrast`, `copy.ai-powered`, `copy.bank-level`, `copy.generic-cta`, `copy.question-headline`, `copy.seamless`, `copy.streamline`, `css.center`, `css.no-reduced-motion`, `css.purple`, `proof.trusted-by`, `structure.broken-anchor`, `structure.dead-links`, `structure.missing-main` |
| `en_v0_pointer_ai.html` | `en` | Vercel v0 (AI-generated) | https://v0-pointer-ai-landing-page-seven-lyart-49.vercel.app/ | 318,429 | 80,525 (1 sheets) | 1,092 | 28.0 | F | `a11y.low-contrast`, `copy.adverb-fluff`, `copy.ai-powered`, `copy.emoji`, `copy.empower`, `copy.enterprise-grade`, `copy.game-changer`, `copy.generic-cta`, `copy.seamless`, `copy.streamline`, `copy.transform`, `copy.unleash`, `css.center`, `css.glass`, `css.no-reduced-motion`, `css.radius`, `structure.dead-links` |
| `en_v0_legal_ai.html` | `en` | Vercel v0 (AI-generated) | https://v0-legal-ai-sooty.vercel.app/ | 108,159 | 63,262 (1 sheets) | 579 | 59.0 | D | `a11y.empty-control`, `a11y.low-contrast`, `copy.ai-powered`, `copy.generic-cta`, `copy.transform`, `css.center`, `css.no-reduced-motion`, `proof.trusted-by`, `structure.broken-anchor`, `structure.dead-links` |
| `en_v0_mazharul.html` | `en` | Vercel v0 (AI-generated) | https://v0-mazharul.vercel.app/ | 187,256 | 132,754 (2 sheets) | 626 | 63.5 | D | `a11y.low-contrast`, `copy.ai-powered`, `copy.cutting-edge`, `copy.leverage`, `copy.transform`, `css.center`, `css.glass`, `css.no-reduced-motion`, `css.purple` |
| `en_v0_templates.html` | `en` | Vercel v0 (AI-generated) | https://v0-premium-templates.vercel.app/ | 264,029 | 118,318 (2 sheets) | 2,642 | 58.0 | D | `a11y.low-contrast`, `copy.ai-powered`, `copy.cutting-edge`, `copy.elevate`, `copy.empower`, `copy.enterprise-grade`, `copy.leverage`, `copy.revolution`, `copy.seamless`, `copy.streamline`, `copy.transform`, `copy.unlock`, `css.no-reduced-motion`, `structure.heading-skip` |
| `en_ai_kronx.html` | `en` | AI-generated Netlify landing | https://kronx.netlify.app/services | 1,010,114 | 247,576 (0 sheets) | 1,876 | 38.5 | F | `a11y.empty-control`, `a11y.low-contrast`, `a11y.unlabelled-input`, `copy.adverb-fluff`, `copy.ai-powered`, `copy.cutting-edge`, `copy.exclamation`, `copy.leverage`, `copy.next-level`, `copy.seamless`, `css.glass`, `css.gradient-text`, `css.no-reduced-motion`, `css.radius`, `structure.h1` |
| `id_v0_energi_ai.html` | `id` | Vercel v0 (AI-generated ID) | https://v0-ai-untuk-pemanasan-global.vercel.app/ | 134,447 | 107,011 (2 sheets) | 266 | 82.0 | B | `a11y.low-contrast`, `copy.id.generic-cta`, `css.center`, `css.glass`, `css.gradient-text`, `css.no-reduced-motion` |
| `id_v0_ai_learning.html` | `id` | Vercel v0 (AI-generated ID) | https://v0-ai-learning-app-one.vercel.app/ | 79,615 | 62,668 (1 sheets) | 216 | 67.0 | C | `a11y.low-contrast`, `css.center`, `css.no-reduced-motion`, `css.purple`, `structure.missing-main` |
| `id_v0_legalix_pro.html` | `id` | Vercel v0 (AI-generated ID) | https://v0-legalix-pro-platform-km.vercel.app/ | 119,866 | 82,235 (1 sheets) | 436 | 40.0 | F | `a11y.low-contrast`, `copy.ai-powered`, `copy.id.terpercaya`, `copy.question-headline`, `css.center`, `css.gradient-text`, `css.no-reduced-motion`, `css.purple`, `structure.broken-anchor`, `structure.dead-links`, `structure.missing-main` |
| `id_v0_aska_portfolio.html` | `id` | Vercel v0 (AI-generated ID) | https://website-portofolio-aska-salsabila.vercel.app/ | 95,721 | 58,974 (1 sheets) | 585 | 74.5 | C | `a11y.low-contrast`, `copy.id.generic-cta`, `copy.leverage`, `css.center`, `css.no-reduced-motion`, `structure.missing-main` |
| `id_v0_rumah_labuh.html` | `id` | Vercel v0 (AI-generated ID) | https://v0-labuh-booking-design.vercel.app/ | 234,819 | 164,148 (2 sheets) | 1,317 | 80.5 | B | `a11y.low-contrast`, `css.center`, `css.no-reduced-motion` |
| `id_v0_global_trustech.html` | `id` | Vercel v0 (AI-generated ID) | https://v0-global-trustech-website.vercel.app/ | 109,648 | 75,393 (1 sheets) | 360 | 52.0 | D | `a11y.low-contrast`, `copy.id.generic-cta`, `copy.question-headline`, `css.center`, `css.gradient-text`, `css.no-reduced-motion`, `css.purple`, `structure.dead-links`, `structure.heading-skip` |
| `id_v0_forklift_rental.html` | `id` | Vercel v0 (AI-generated ID) | https://v0-forklift-company-website.vercel.app/ | 184,318 | 126,472 (2 sheets) | 499 | 68.0 | C | `a11y.empty-control`, `a11y.low-contrast`, `copy.id.generic-cta`, `copy.id.mudah-praktis`, `copy.question-headline`, `css.center`, `css.no-reduced-motion`, `css.purple`, `structure.dead-links`, `structure.heading-skip` |
| `id_v0_jaya_motor.html` | `id` | Vercel v0 (AI-generated ID) | https://v0-jaya-motor-website.vercel.app/ | 157,407 | 119,345 (2 sheets) | 346 | 80.5 | B | `a11y.low-contrast`, `copy.id.generic-cta`, `css.center`, `css.no-reduced-motion`, `structure.dead-links` |
