# Before & After Showcase: AI Slop -> Professional Website

Three end-to-end transformations built and verified offline using `anti-slop-web` v2.6.0. Each pair uses a **different industry, language/stack, and WCAG-verified color kit** from [`references/design-tokens.md`](../references/design-tokens.md) to show that removing AI slop does **not** force every site into the same warm-beige template.

## Summary scorecard

| Case | Domain & language | Token kit | Before (`slop_lint.py`) | After (`slop_lint.py --check-contrast`) | WCAG 2.1 AA pairs |
|---|---|---|---|---|---|
| **1. Roster** | Clinic staff scheduling (EN) | Kit A: Warm Paper & Moss | **0.0/100 (F)** · 50 findings (1 critical) | **100.0/100 (A)** · 0 findings | 28/28 pass |
| **2. NotaBengkel** | Motorcycle workshop POS (ID) | Kit B: Limestone & Terracotta | **9.0/100 (F)** · 23 findings (1 critical) | **100.0/100 (A)** · 0 findings | 21/21 pass |
| **3. HookLog** | Webhook relay & replay API (EN / Tailwind) | Kit C: Cool Chalk & Cobalt | **11.0/100 (F)** · 26 findings (1 critical) | **100.0/100 (A)** · 0 findings | 25/25 pass |

*(All scores reproduced locally on v2.6.0 via `python3 scripts/slop_lint.py <file>` for slop pages, `python3 scripts/slop_lint.py <file> --check-contrast` for clean pages, and `python3 scripts/token_contrast.py <file>`.)*

---

## Case 1: Clinic Staff Scheduling SaaS (English)

![Case 1 Before and After: Clinic Staff Scheduling SaaS](before-after-clinic.png)

- **Before:** [`examples/slop-landing.html`](../examples/slop-landing.html) ([full screenshot](slop-landing.png)) - **0.0/100 (F)**, 50 findings (`copy -45`, `visual -32`, `structure -19`, `proof -14`, `a11y -1.5`; 51 findings with `--check-contrast`).
- **After:** [`examples/clean-landing.html`](../examples/clean-landing.html) ([full screenshot](clean-landing.png)) - **100.0/100 (A)**, 0 findings, 28/28 WCAG AA pairs passing.
- **Brief:** Clinic managers (10-40 staff) who build next month's shift roster in Excel at 9pm.
- **Reference decisions borrowed (not surfaces):** Basecamp long-form + price letter, Stripe artifact beside claim (`48/16` scale, restrained `2-3px` radii), original warm paper/moss palette (`#f5f2ea` / `#1f5c45`).

| Dimension | Before (AI slop) | After (`anti-slop-web`) |
|---|---|---|
| Headline | *"Supercharge your workflow with AI-powered insights"* | *"The schedule that stops changing at 9pm."* |
| Hero visual | Purple-pink gradient wash + sparkles badge | Live clinic shift-roster table (`Week 12 · Klinik Sehat, Bandung`) |
| Social proof | *"Trusted by 10,000+ teams"* + `Sarah M., CEO at Acme Corp` + `John Doe` | *"14 clinics in Bandung and Jakarta · 380 staff · Since 2022"* |
| CTAs & links | Twin pills *"Get started free"* / *"Learn more"*, 7 dead `href="#"` | Concrete *"Build January's roster"* + quiet link *"See a sample week"*, 0 dead links |
| Accessibility | 2 `<h1>` tags, `React App` title, no `<main>`, no `:focus-visible` | 1 `<h1>`, semantic landmarks, skip link, `:focus-visible`, `prefers-reduced-motion` |

---

## Case 2: Motorcycle Workshop / Bengkel (Bahasa Indonesia)

![Case 2 Before and After: Motorcycle Workshop in Bahasa Indonesia](before-after-bengkel-id.png)

- **Before:** [`examples/slop-landing-id.html`](../examples/slop-landing-id.html) ([full screenshot](slop-landing-id.png)) - **9.0/100 (F)**, 23 findings (`copy -45`, `structure -25`, `visual -16`, `proof -5`, incl. `copy.id.*`, `copy.id.mixed-register`, and critical `html.placeholder-img`).
- **After:** [`examples/clean-landing-id.html`](../examples/clean-landing-id.html) ([full screenshot](clean-landing-id.png)) - **100.0/100 (A)**, 0 findings, 21/21 WCAG AA pairs passing.
- **Brief:** Independent motorcycle workshop owners (2-8 mechanics) still writing service receipts and oil stock in paper ledgers.
- **Token kit:** Kit B — Limestone & Terracotta (`#f6f3ee` background, `#1f1a17` ink, `#a63d20` accent), completely distinct from Case 1.

| Dimension | Before (Indonesian AI slop) | After (`anti-slop-web`) |
|---|---|---|
| Headline | *"Solusi terbaik untuk bisnis Anda di masa depan?"* (rhetorical + emoji) | *"Nota servis selesai, stok oli langsung terpotong."* |
| Opener & register | *"Di era digital yang serba cepat..."* + mixed `Anda` & `kamu` (`copy.id.mixed-register`) | Direct cashier workflow description + consistent formal `Anda` |
| Hero artifact | `placehold.co/600x400` placeholder image (critical) | Real monospace workshop receipt (`NO. NB-2026-0412`, `Rp 143.000`, stock decrement `14 -> 13`) |
| Proof | *"Dipercaya ribuan perusahaan di seluruh Indonesia!"* | *"9 bengkel di Makassar dan Ambon · 1.420 nota/bulan (2025)"* |
| CTAs | *"Mulai sekarang"*, *"Pelajari lebih lanjut"*, *"Hubungi kami"* (`href="#"`) | *"Coba cetak 10 nota pertama"*, *"Lihat alur kasir"*, *"Kirim daftar suku cadang Anda"* |

---

## Case 3: Developer Webhook API Tool (Tailwind / English)

![Case 3 Before and After: Developer Webhook API Tool](before-after-devtool.png)

- **Before:** [`examples/slop-tailwind.html`](../examples/slop-tailwind.html) ([full screenshot](slop-tailwind.png)) - **11.0/100 (F)**, 26 findings (`visual -32`, `copy -29`, `structure -25`, `a11y -3`, caught directly from Tailwind utility classes without building CSS).
- **After:** [`examples/clean-devtool.html`](../examples/clean-devtool.html) ([full screenshot](clean-devtool.png)) - **100.0/100 (A)**, 0 findings, 25/25 WCAG AA pairs passing.
- **Brief:** Backend engineers (2-20 person teams) debugging dropped Stripe/Midtrans webhooks in server logs.
- **Token kit:** Kit C — Cool Chalk & Cobalt (`#f7f8fa` background, `#0f172a` ink, `#1d4ed8` accent, monospace console & code blocks).

| Dimension | Before (Tailwind slop) | After (`anti-slop-web`) |
|---|---|---|
| Navigation | Mystery-meat: `Solutions · Platform · Resources` (`copy.template-nav`) | Literal: `Replay CLI · Specs · Pricing` |
| Styling defaults | `from-violet-600 via-purple-600 to-pink-500`, `bg-clip-text text-transparent`, `backdrop-blur-xl`, `rounded-3xl`, `shadow-purple-500/50` | Flat neutral canvas, `1px` borders, `6-8px` radii, restrained cobalt CTA |
| Hero & copy | *"Unleash your enterprise-grade workflow"* + *"Delve into a rich tapestry"* + `picsum.photos` (no `alt`) | *"Stop hunting dropped webhooks in server logs."* + live HTTP `200`/`502` delivery table |
| Proof | None (broken anchor `#missing-section`) | *"18M events/month (Q3 2026) · 99.96% uptime over the last 12 months · p95 19 ms"* |
| Developer ergonomics | Zero code sample, no pricing | Copyable `curl` batch replay command, `<dl>` spec limits, clear `$19` / `$79` plans |

---

## Reproduce these checks locally

```bash
# Audit all three clean pages (lint + WCAG 2.1 AA contrast)
python3 scripts/slop_lint.py examples/clean-landing.html examples/clean-landing-id.html examples/clean-devtool.html --min-score 95 --check-contrast

# Audit all three slop pages
python3 scripts/slop_lint.py examples/slop-landing.html --no-color
python3 scripts/slop_lint.py examples/slop-landing-id.html --no-color
python3 scripts/slop_lint.py examples/slop-tailwind.html --no-color

# Run full standalone WCAG contrast audit
python3 scripts/token_contrast.py examples/clean-landing.html examples/clean-landing-id.html examples/clean-devtool.html
```

*(Note: in offline preview renders of `slop-landing-id.html` and `slop-tailwind.html`, external `placehold.co` and `picsum.photos` requests are represented as dashed wireframe boxes to show the exact placeholder dimensions without network access.)*
