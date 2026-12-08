# Inspiration & Learning Websites for AI Agents

When a brief asks for a distinctive site and you have web browsing or fetch access, study real-world websites before writing CSS. **Do not stop at "looks nice."** Visit 1 to 3 targeted URLs from the categories below, extract concrete decisions into a local `DESIGN.md` (template in [assets/design-md-template.md](../assets/design-md-template.md)), and adapt those structural decisions to the user's own brand, copy, and palette.

> **Clone rule (ethics & originality):** Copy the **grammar** (section rhythm, information order, type scale ratio, grid proportions, proof placement, control states). **Never** copy proprietary logos, trademarks, copyrighted copy, illustrations, or verbatim colour+font pairs from a single brand.

## 1. Agent-ready `DESIGN.md` directories (fastest for AI)

Read these first when you want concrete design tokens, typography scales, spacing habits, and component rules already translated into Markdown:

| Site | URL | Best for | What to study |
|---|---|---|---|
| **getdesign.md** | https://getdesign.md/ | Reading structured `DESIGN.md` files for well-known sites | Color roles, type hierarchy, border/radius ratios, dark vs light surface steps across analyzed web brands (Vercel, Linear, Stripe, Notion, Supabase, PostHog, Raycast, Resend, PlanetScale, Square, Tailwind CSS). |
| **Impeccable** | https://impeccable.style/ | Anti-slop critique & design vocabulary | Before/after slop transformations, P0-P3 severity framing, and rebound-slop checks ("AI beige + italic serif"). |

## 2. Curated website & section galleries

Browse these to pick **one reference per job** (structure, typography, or specific section anatomy):

| Site | URL | Best for | What to inspect |
|---|---|---|---|
| **Minimal Gallery** | https://minimal.gallery/ | Clean, content-first websites | Whitespace ratios, left-aligned grids, restrained colour accents, quiet navigation bars. |
| **One Page Love** | https://onepagelove.com/inspiration | Single-page marketing & portfolio sites | Filter by industry, style (`minimal`, `editorial`, `typographic`, `brutalism`), and stack (`Tailwind CSS`, `Next.js`, `Astro`, `shadcn/ui`). |
| **Unsection** | https://www.unsection.com/ | Section-level anatomy (`section-first`) | Zoom into a single problem: Hero, Navbar, Pricing table, Testimonial row, FAQ, or Footer without copying a whole page. |
| **Land-book** | https://land-book.com/ | Commercial landing pages by niche | Filter by niche (SaaS, finance, local business, food, health) and visual trait (`big type`, `flat design`, `visible borders`, `light colors`). |
| **Godly** | https://godly.design/ | High-craft interaction & motion | Editorial art direction, scroll pacing, and micro-interactions (note: legacy `godly.website` redirects to `recent.design`). Skip heavy WebGL unless the brief fits. |
| **siteInspire** | https://www.siteinspire.com/ | Broad style/subject directory | Compare how agencies, publishers, museums, and studios arrange unconventional grids. |
| **Awwwards** | https://www.awwwards.com/ | Experimental art direction & case studies | Typography scale contrast and editorial storytelling. Treat scroll-jacking as a warning, not a default. |
| **Refero** | https://refero.design/ | Real product UI & web app screens | Large archive of live screens for logged-in flows: dashboards, onboarding, paywalls, settings, modals, empty states. |
| **21st.dev** | https://21st.dev/ | React + Tailwind + shadcn/ui components | Component composition and interaction patterns (also offers CLI & MCP at https://21st.dev/mcp). Always strip hardcoded purple/glass defaults into your own tokens. |
| **The Component Gallery** | https://component.gallery/ | Cross-system UI component comparison | Compare how mature design systems build the same control (accordion, table, tabs, badge, banner, breadcrumb) with accessibility notes. |

## 3. Public design systems (for web apps, forms, tables & dashboards)

When building operational UI rather than marketing pages, open a mature public design system to verify spacing density, states, and accessibility:

| Design system | URL | Strongest area to learn |
|---|---|---|
| **GOV.UK Design System** | https://design-system.service.gov.uk/ | Plain-language labels, accessible forms, link conventions (https://design-system.service.gov.uk/styles/links/), unmistakable keyboard focus, zero decorative fluff. |
| **GitHub Primer** | https://primer.style/ | 8px spacing scale, high-density technical UI, semantic neutral/status colour tokens (source repos at https://github.com/primer). |
| **Shopify Polaris** | https://shopify.dev/docs/api/polaris | Merchant/admin dashboards, complex data tables with bulk actions, inline error recovery, voice & tone, and empty states. |
| **IBM Carbon** | https://www.carbondesignsystem.com/ | Enterprise token naming, data-visualization & chart anatomy, dense grid alignment, accessibility checklists. |

## 4. Typography, CSS layout, UX & free font references

Use these when setting tokens in Step 4 instead of guessing magic numbers:

| Resource | URL | Use it for |
|---|---|---|
| **Butterick's Practical Typography** | https://practicaltypography.com/ | Line length (measure), line height, heading restraint, punctuation hygiene, and web typography essay (https://practicaltypography.com/websites.html). |
| **Utopia** | https://utopia.fyi/ | Generating fluid responsive `clamp()` type and spacing scales without brittle breakpoint jumps. |
| **Every Layout** | https://every-layout.dev/ | Intrinsic algorithmic CSS layouts (Stack, Cluster, Sidebar, Switcher, Grid) that stay intact across viewport widths. |
| **Inclusive Components** | https://inclusive-components.design/ | Production-grade accessible HTML/ARIA recipes for cards, data tables, collapsible sections, tabs, notifications, and menus. |
| **Laws of UX** | https://lawsofux.com/ | Backing layout decisions with UX heuristics (Fitts's Law, Hick's Law, Jakob's Law, Law of Proximity, Chunking, Von Restorff). |
| **Fontshare** | https://www.fontshare.com/ | Free commercial-grade typefaces and curated font pairings from Indian Type Foundry - quick escape from default `Inter`. |

## 5. Study -> Extract -> Adapt protocol (for AI agents)

When asked to *"study site X and build something inspired by it"* or when browsing galleries above, follow this four-step loop instead of copying HTML/CSS blindly:

1. **Pick 1-3 URLs with assigned jobs.**
   - Example: *Structure* from a SaaS site on One Page Love, *Table & form craft* from GOV.UK Design System, *Pricing section rhythm* from Unsection.
2. **Inspect measurable facts, not adjectives.**
   - Record base/surface/ink/accent roles, display vs body size ratio (`H1 / body`), tracking, font pairing category (serif + sans, neo-grotesk + mono, etc.), border radius hierarchy, section count, hero focal point, mobile nav strategy, and proof format.
3. **Write a local `DESIGN.md` using [assets/design-md-template.md](../assets/design-md-template.md).**
   - Swap in the user's domain colour kit (from [design-tokens.md](design-tokens.md) or real brand hex codes) and a distinct font family so the surface belongs to the user, not the reference brand.
4. **Verify divergence + lint.**
   - Apply the **blur test**: if your page and a single reference look interchangeable when blurred, change at least two axes (palette temperature, typography voice, or hero composition).
   - Run `python3 scripts/slop_lint.py <output> --min-score 85 --check-contrast`.
