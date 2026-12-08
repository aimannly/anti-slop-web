# The Slop Pattern Catalogue

Twenty-two patterns that make a page read as machine-made or unedited template output. Each entry includes the tell, why it reads as AI, and a concrete replacement that costs roughly the same to build.

## Contents

1. [Purple gradient hero](#1-purple-gradient-hero)
2. [Three-card feature grid](#2-three-card-feature-grid)
3. [Buzzword sandwich](#3-buzzword-sandwich)
4. [Fake dashboard](#4-fake-dashboard)
5. [Ghost logo wall](#5-ghost-logo-wall)
6. [Emoji confetti](#6-emoji-confetti)
7. [Glass card stack](#7-glass-card-stack)
8. [Centered everything](#8-centered-everything)
9. [Stranger testimonials](#9-stranger-testimonials)
10. [Lorem scaffold](#10-lorem-scaffold)
11. [Radius everything](#11-radius-everything)
12. [Icon roulette](#12-icon-roulette)
13. [Mystery-meat navigation](#13-mystery-meat-navigation)
14. [Scroll-jacked reveal](#14-scroll-jacked-reveal)
15. [Metric wall](#15-metric-wall)
16. [The "we believe" manifesto](#16-the-we-believe-manifesto)
17. [Beige editorial clone (anti-slop slop)](#17-beige-editorial-clone-anti-slop-slop)
18. [Bento box soup](#18-bento-box-soup)
19. [Neon-dark terminal clone](#19-neon-dark-terminal-clone)
20. [Fake trust badge strip](#20-fake-trust-badge-strip)
21. [Generic CTA twins](#21-generic-cta-twins)
22. [Floating chat bubble & popup maze](#22-floating-chat-bubble--popup-maze)

---

## 1. Purple gradient hero

**Tell.** A violet-to-pink (or indigo-to-cyan) radial glow behind a centred headline, often with a faint grid or noise overlay. Gradient text on the H1.

**Why it reads as AI.** It is the single most duplicated hero in generated frontends: models reach for `#7c3aed -> #ec4899` because that pair dominated their training data. It carries no product meaning.

**Build instead.** Choose a surface from the product's physical world (see [design-tokens.md](design-tokens.md)). Let typography and one real artifact carry the hero.

## 2. Three-card feature grid

**Tell.** Three equal cards, each with a line icon, a two-word title ("Lightning Fast", "Enterprise Ready"), and two lines of abstract benefit copy.

**Why it reads as AI.** The number three comes from the template, not from the product. Equal visual weight implies all three capabilities matter equally, which is almost never true.

**Build instead.** Lead with the one capability that decides the purchase and show it working (screenshot, table, snippet, before/after). Put secondary details in a compact definition list (`<dl>`) where unequal facts stay unequal.

## 3. Buzzword sandwich

**Tell.** "Supercharge your workflow with AI-powered insights." / "Solusi cerdas untuk meningkatkan produktivitas bisnis Anda di era digital."

**Why it reads as AI.** Generated copy optimises for plausibility, not information. "Seamlessly", "unlock", "elevate", "revolutionize" are high-probability continuations that carry zero facts.

**Build instead.** Subject, verb, object from the customer's world: "Roster fills next month's shifts from your opening hours and leave calendar."

## 4. Fake dashboard

**Tell.** A floating browser window with invented charts: "Revenue $48,290 up 12.4%", five coloured pills, a bar chart with no units or time axis.

**Why it reads as AI.** It simulates proof without the cost of a real screenshot.

**Build instead.** Screenshot the real product with real (or redacted) data. If the product has no UI, show its output: a PDF, WhatsApp message, spreadsheet row, or physical photo.

## 5. Ghost logo wall

**Tell.** "Trusted by 10,000+ teams" above six grey wordmarks with no names, no links, and no outcomes.

**Why it reads as AI.** It is proof-shaped filler that cannot be verified.

**Build instead.** Three named customers with one measurable outcome each, or a small honest count with place and year: "14 clinics in Bandung and Jakarta, since 2022."

## 6. Emoji confetti

**Tell.** Sparkles in the eyebrow, rocket in the feature title, lightbulb in the bullet list, fire in the CTA.

**Why it reads as AI.** Emoji substitute for editorial voice, render inconsistently across OSes, and clutter screen-reader output.

**Build instead.** Remove them. Use typographic scale, hairline rules, numbering (`01`, `02`), or one consistent icon family at a single stroke weight.

## 7. Glass card stack

**Tell.** `backdrop-filter: blur(20px)`, translucent white fills, 1px white borders stacked on every card over a coloured mesh.

**Why it reads as AI.** Applied everywhere, translucency erases elevation: nothing sits in front of anything.

**Build instead.** Solid tinted surfaces with crisp 1px rules and subtle offset shadows. Reserve `backdrop-filter: blur` for at most one functional overlay (sticky nav or modal).

## 8. Centered everything

**Tell.** Every heading, paragraph, card, and CTA is centre-aligned with identical vertical padding across every section.

**Why it reads as AI.** Centring is the fallback when no grid decision was made. It removes the left scanning edge readers depend on.

**Build instead.** Left-align body copy and tables. Use intentional asymmetry (narrow label column beside wide content column). Reserve centring for short, standalone statements.

## 9. Stranger testimonials

**Tell.** "Sarah M., CEO" with a stock portrait, five stars, and a quote about "transforming our workflow".

**Why it reads as AI.** Initial-only names, missing company names, and emotional quotes with zero specifics are generated-copy signatures.

**Build instead.** Full name, role, company, link, and a specific before/after. No quote is better than an anonymous or fake one.

## 10. Lorem scaffold

**Tell.** Latin dummy copy, "Your headline here", "Company Name", `[Insert date]`, `TODO:`, `placehold.co` images, and "© 2025 Acme Inc."

**Why it reads as AI.** Unmistakable proof that nobody read the output before shipping.

**Build instead.** Write short true copy even for unfinished products. "Launching February. Join 12 clinics testing early drafts."

## 11. Radius everything

**Tell.** `24-32px` radius (`rounded-3xl`) on cards, buttons, inputs, images, and avatars alike.

**Why it reads as AI.** One oversized radius applied everywhere removes edge hierarchy.

**Build instead.** Use a deliberate radius hierarchy: `2-8px` for surfaces and controls, up to `12px` for cards, `999px` only for compact pills/tags.

## 12. Icon roulette

**Tell.** Mixed icon styles on one page: a filled rocket beside an outline bulb beside a duotone shield.

**Why it reads as AI.** Icons were picked ad hoc per card without an icon system.

**Build instead.** One icon family, one stroke weight, one size scale (pick a single folder from [icon-system.md](icon-system.md)). When a concept lacks a clear icon, use a number or plain label.

## 13. Mystery-meat navigation

**Tell.** "Solutions", "Platform", "Resources", "Company" - labels that could belong to ten thousand unrelated sites.

**Why it reads as AI.** Category words are statistically safe and tell visitors nothing about where a click leads.

**Build instead.** Literal product labels: "Pricing", "Sample week", "Limits", "Status". Four to six links maximum.

## 14. Scroll-jacked reveal

**Tell.** Every section fades and slides up on scroll, numbers count up artificially, and `prefers-reduced-motion` is ignored.

**Why it reads as AI.** Decorative entrance motion delays reading, breaks deep anchor jumps, and adds layout jank.

**Build instead.** Animate only state changes (menu open, tab switch, form submit) at `120-240ms` ease-out, and respect `@media (prefers-reduced-motion: reduce)`.

## 15. Metric wall

**Tell.** A dark band showing "99.9% Uptime · 10x Faster · 24/7 Support · 500+ Customers" in oversized numerals.

**Why it reads as AI.** Unfalsifiable numbers detached from baselines, methodologies, or time windows.

**Build instead.** One meaningful metric with its baseline, scope, and year: "Median roster time fell from 6 hours to 20 minutes across 14 clinics (2025)."

## 16. The "we believe" manifesto

**Tell.** "We believe great teams deserve great tools." Set in 40px type with no product detail in sight.

**Why it reads as AI.** Nobody disagrees with platitudes, so they communicate nothing.

**Build instead.** State what the product does, who it serves, and a short **"What it won't do"** list.

## 17. Beige editorial clone (anti-slop slop)

**Tell.** Warm cream `#f5f2ea`, editorial serif H1, forest green pill button, monospace micro-labels - slapped onto a database CLI, gaming app, or shipping warehouse.

**Why it reads as AI.** As models learned to avoid purple SaaS gradients, warm-paper-and-serif became the *second* default uniform.

**Build instead.** Match the palette and type to the domain's real context. A freight tracker belongs in industrial slate and ochre (`Kit D`), a code tool in cool chalk and cobalt (`Kit C`), a dark audio console in graphite and amber (`Kit E`).

## 18. Bento box soup

**Tell.** A 6-to-9 tile asymmetric CSS grid where half the tiles hold filler badges, tiny decorative maps, spinning rings, or one-word labels just to keep the rectangle flush.

**Why it reads as AI.** The grid geometry drove the content instead of content driving the grid.

**Build instead.** Only use a bento grid when every tile displays a real, self-contained product capability. Otherwise use a cleaner 2-column split or vertical rhythm.

## 19. Neon-dark terminal clone

**Tell.** Pure black `#000` background, Inter Variable, hairline grey borders, fake glowing `npx` command box, and cyan/emerald blur dots behind every card (the generic "Linear clone").

**Why it reads as AI.** Dark mode + Inter + faint border glow became shorthand for "serious devtool" even when the product has nothing to do with terminals.

**Build instead.** Default to light mode unless the actual user workflow runs in low light. If dark mode fits, use tinted graphite (`#111315`, `#191c20`), crisp typography, and real contrast instead of glowing mist.

## 20. Fake trust badge strip

**Tell.** Made-up "SOC 2", "ISO 27001", "GDPR", "HIPAA", or "100% Secure SSL" pill icons copied into a footer for an app that has never completed an audit.

**Why it reads as AI.** It mimics enterprise compliance visually and creates real legal/trust liability when inaccurate.

**Build instead.** State verifiable data practices in plain language: "Hosted in Singapore. Export anytime. Deleted 30 days after cancellation." Only display certifications you can link or document.

## 21. Generic CTA twins

**Tell.** Two identical side-by-side buttons labelled "Get started free" and "Learn more" (or "Mulai sekarang" and "Pelajari lebih lanjut").

**Why it reads as AI.** Twin buttons split visual priority, and generic verbs hide what clicking actually does (signup form? PDF? pricing?).

**Build instead.** One primary button naming the concrete outcome ("Build January's roster") plus one quiet underlined text link ("See a sample week").

## 22. Floating chat bubble & popup maze

**Tell.** On first load, a newsletter modal blocks the H1, a pulsing fake-human chat bubble covers the bottom-right CTA, and a sticky announcement bar pushes the headline down.

**Why it reads as AI.** Template kits pile up conversion widgets before earning a single second of reader trust.

**Build instead.** Show the page unobstructed. Put contact email/WhatsApp or a single signup form where the reader naturally finishes reading.

---

## Fast substitutions

| Instead of | Write |
|---|---|
| Supercharge your workflow | Cut the invoice run from 3 hours to 20 minutes |
| Seamlessly integrate | Imports CSV, syncs every 15 minutes |
| Trusted by thousands | 14 clinics in Bandung, since 2022 |
| Enterprise-grade security | SOC 2 Type II, report linked |
| AI-powered insights | Flags invoices older than 60 days |
| Get started | Start January's roster |
| Learn more | See the sample week |
| World-class support | WhatsApp, answered by the developer |
| Solusi terbaik untuk bisnis Anda | Jadwal 14 klinik selesai dalam 20 menit |
| Di era digital yang serba cepat | *(delete the sentence)* |
