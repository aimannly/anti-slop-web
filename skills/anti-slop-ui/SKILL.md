---
name: anti-slop-ui
description: Visual direction, programmatic dealing (6 business kinds, 11 hero layouts), mobile polish, ARIA/touch-target discipline, and component locking for websites and web apps.
compatibility: Requires Python 3.11+ (scripts/deal.py, scripts/token_contrast.py) and pairs with anti-slop-core.
---

# anti-slop-ui

Load together with `anti-slop-core` whenever building or redesigning visual interfaces.

## 1. Break Distributional Convergence Before Coding
- If no `DESIGN.md` exists, deal a direction first:
  ```bash
  python3 scripts/deal.py --kind <software|tech|gaming|product|service|place> --write-design DESIGN.md
  ```
- Avoid **both** Gen-1 slop (neon purple gradients, frosted glass, 3-icon grids, Inter everywhere) **and** Gen-2 slop (unrequested warm-paper cream + serif + terracotta).
- **Replace Hero Tropes:** Drop uppercase monospace eyebrows and generic 3-stat rows under the hero; replace them with a product-specific artifact (e.g., a 3-step delivery/failover route, live SPK board, or target inspector) that passes the Swap Test.

## 2. Fonts, Dark Mode, & Scrollbar Polish
- **Font Honesty:** Either self-host web fonts (`@font-face` + `.woff2` + `font-display: swap`, verified in browser Network tab) OR remove the web font name and use a clean system font stack. Never declare unhosted external font names in CSS.
- **Dark Mode Scrollbars:** Always set `color-scheme: dark;` on `:root` for dark themes, and style horizontally scrollable code/tab containers with `scrollbar-width: thin; scrollbar-color: var(--border) transparent;`.

## 3. Mobile Code Blocks, Tabs, & Touch Targets (`320px`-`390px`)
- **Code Blocks (`pre`/`code`):** Use `white-space: pre; overflow-x: auto; max-width: 100%;` so URLs and CLI flags never break mid-token. Add `tabindex="0"` and a descriptive `aria-label` so keyboard users can focus and scroll the block without causing page-level horizontal overflow.
- **Scrollable Tab Bars (`.pill-row`):** Never let tab rows wrap awkwardly or strand a "Copy" button alone. Keep tab bars single-row (`flex-wrap: nowrap; overflow-x: auto;`), place "Copy" in the header above the code block, and add a non-blocking right-edge fade hint (`pointer-events: none`) that disappears when scrolled to the right end (while remaining scrollable without JS).
- **Touch Targets (`>=44px`):** Every nav link (`.nav-links a` via `display: inline-flex; align-items: center; min-height: 44px;`), tab button, `+/-` control, and CTA MUST be at least `44px` tall without bloating the desktop header or overflowing at `320px`.

## 4. Responsive Tables, ARIA Semantics, & Progressive Enhancement
- **Stacked Mobile Tables (`<=600px`):** Convert multi-column tables into stacked cards (`display: block` + `data-label` above value), hide the redundant first-cell label (`td:first-child::before { display: none; }`), and use concise labels (e.g., `"Tarif"` instead of `"TARIF / BATAS"`).
- **Preserve Screen-Reader Table Semantics:** Keep explicit static ARIA roles (`role="table"`, `role="rowgroup"`, `role="row"`, `role="columnheader"`, `role="cell"`) in HTML so VoiceOver/NVDA still announces the table even when `display: block` is active and JavaScript is disabled.
- **Valid ARIA Roles:** Never put `aria-label` on a plain `<div>` without a role: add `role="group"` or bind to a heading. Sandbox tabs must implement `role="tab"`, `aria-selected`, `aria-controls`, and `ArrowLeft`/`ArrowRight` navigation.
- **No-JS & Reduced Motion:** Every interactive widget (sandbox, pricing calculator) must include a `<noscript>` static fallback and respect `@media (prefers-reduced-motion: reduce)`.
- **Component Locking & States:** Compose from existing codebase primitives when present; ship `default`, `loading`, `empty`, and `error` states. Zero WebGL/shaders for `place`, `service`, and physical `product` sites.

## Typographic Contrast (Anti-Monotony Rule)
- Never set an entire page in one monotonous default sans font. Bind display headings (`h1`, `h2`, primary brand title) to `var(--font-display)`, body copy to `var(--font-sans)`, and tabular numbers/data/code to `var(--font-mono)` (`font-variant-numeric: tabular-nums`) as dealt in `DESIGN.md`.
- Always include character-matched local fallback families after the primary webfont (and self-host `.woff2` in production) so typography keeps a distinct editorial or technical voice even offline.
