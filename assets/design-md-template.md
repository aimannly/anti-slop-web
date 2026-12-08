# DESIGN.md - [Product Name]

> Capture measurable design decisions extracted from 1-3 reference sites **adapted to this product's own brand** (borrow grammar, never copy logos, copy, or verbatim palette+font pairs from one competitor).

## 1. Visual Theme & Visitor Mode

- **Visitor mode:** `Persuade` | `Operate` | `Read` | `Experience`
- **Page spine:** `Artifact-led` | `Editorial` | `Catalogue` | `Utility` | `Narrative`
- **Atmosphere (2-3 concrete words):** e.g. *quiet ledger, high-contrast paper, crisp hairline rules*
- **Reference log (decisions, not surfaces):**
  - Structure borrowed from: `<URL>` - _(<what layout/rhythm decision>)_
  - Typography borrowed from: `<URL>` - _(<what scale/ratio/tracking decision>)_
  - Proof / component pattern borrowed from: `<URL>` - _(<what proof/table/form pattern>)_
- **How this diverges from references (blur test):** _(<palette temperature, font family, and hero change>)_

## 2. Colour Palette & Roles (WCAG 2.1 AA Verified)

Run `python3 scripts/token_contrast.py --pair "<fg>" "<bg>"` on every text token.

| Role | Token | Hex | Contrast vs `--bg` | Rule |
|---|---|---|---|---|
| Page background | `--bg` | `#______` | - | Dominant surface |
| Elevated surface | `--surface` | `#______` | - | Tables, panels, artifacts |
| Primary ink | `--ink` | `#______` | `>= 10:1` | Headings, body copy |
| Muted ink | `--muted` | `#______` | `>= 4.5:1` | Labels, metadata, captions |
| Hairline rule | `--rule` | `#______` | - | 1px borders, dividers |
| Brand accent | `--accent` | `#______` | `>= 4.5:1` | `< 10%` of surface area |
| Soft accent tint | `--accent-soft` | `#______` | - | Subtle callout / band fill |
| Text on accent | `--on-accent` | `#______` | `>= 4.5:1` | Button label contrast |

**Semantic status tokens (apps/dashboards only):**
- Success: `#______` | Warning: `#______` | Danger: `#______`

## 3. Typography Rules

- **Display family:** `<Font Name>`, fallback `<serif|sans>`
- **Body family:** `<Font Name>`, fallback `<sans|serif>`
- **Monospace family (optional):** `<Font Name>`, `ui-monospace, monospace`
- **Type scale (3-6 content sizes):**
  - `H1`: `clamp(___, ___, ___)` · weight `___` · line-height `1.0-1.15` · tracking `-0.01 to -0.04em`
  - `H2`: `clamp(___, ___, ___)` · weight `___` · line-height `1.1-1.2`
  - `Body`: `16-19px` (or `13-14px` for dense dashboards) · line-height `1.5-1.65` · measure `60-75ch`
  - `Small / Label`: `12-14px` · uppercase tracking if eyebrow (`0.08-0.14em`)
- **Numeric style:** `font-variant-numeric: tabular-nums` on all tables, prices, and metrics.

## 4. Spacing & Grid System

- **Base unit:** `4px / 8px`
- **Max container width:** `1080-1200px` (docs article: `65-72ch`)
- **Section vertical padding:** desktop `64-112px`, mobile `40-64px`
- **Grid approach:** e.g. asymmetric 2-column hero (`1.05fr 1fr`), `<dl>` spec list, alternating dense/quiet bands.

## 5. Radius, Borders & Elevation

- **Controls / inputs:** `2-6px`
- **Artifacts / panels:** `4-8px`
- **Cards (if needed):** max `12px` (never `22-40px` everywhere)
- **Pills:** `999px` strictly for compact tags/badges
- **Depth model:** flat surfaces + `1px solid var(--rule)` first; single neutral shadow only for floating elements (`0 1px 2px rgba(0,0,0,0.06)`). Zero coloured glow.

## 6. Component & Icon Language

- **Icon family:** single family, single stroke weight (or none - use plain numbering `01`, `02`).
- **Primary CTA:** solid `--accent`, `min-height: 44px`, concrete verb label.
- **Secondary CTA:** underlined text link, not a twin button.
- **Required UI states (apps/forms):** `default`, `hover`, `:focus-visible`, `disabled`, `loading`, `empty`, `error`.

## 7. Motion & Accessibility Contract

- **Transitions:** `120-240ms ease-out`, state changes only (no decorative scroll-jacking).
- **Focus ring:** `outline: 2px solid var(--accent); outline-offset: 3px;` on `:focus-visible`.
- **Reduced motion:** `@media (prefers-reduced-motion: reduce)` disables smooth scroll and animations.
- **Responsive breakpoints:** `1440px`, `768px`, `360px` (mobile navigation stays usable; never hidden without a fallback).

## 8. Copy & Register Rules

- **Language:** `en` | `id` (`Anda` formal OR `kamu` casual - never mixed)
- **Banned tropes:** no purple/glass default, no emoji bullets, no `href="#"`, no generic CTA labels, no invented metrics.

## 9. Non-Goals / Anti-Patterns for This Project

- _e.g. No dark mode on v1 marketing site._
- _e.g. No floating chat widget or newsletter popup._
- _e.g. No fabricated compliance badges or logo wall._
