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

## 5. Header, Footer Craft, & Status-vs-Button Clarity
- **Single-Row Mobile `<nav>` (`<= 480px`):** Never let header `<nav>` links wrap onto an orphan 2nd/3rd row on `390px` mobile. Keep nav labels concise (`1-2` words) on a single horizontal row (`flex-wrap: nowrap; overflow-x: auto;`) or use a clean mobile menu toggle.
- **Clean Brand Lockup:** Keep the brand mark/title clean in the top bar without gluing small unstyled metadata (`Sirkulasi · 2026/2027`) onto its baseline; move term/location metadata into the hero eyebrow or spec strip.
- **Status Badge vs. Action Button Distinction:** Never style read-only status badges (`Dipinjam`, `Dikembalikan`) with the same outlined border + background silhouette as adjacent `<button>` actions (`Perpanjang +7 hari`, `Selesai`). Use a borderless soft-tinted pill + `6px` status dot for read-only status, and reserve crisp borders or solid fills exclusively for clickable buttons.
- **Avoid Barebones 2000s Chrome (Header & Footer Craft Floor):** Eliminating AI slop must not degrade into sterile, unstyled text-only navigation bars or sparse white-box footers. Unless the user explicitly asks for a minimal text-only aesthetic, anchor `<header>` with a crisp geometric inline SVG brand mark, subtle pill/surface active and hover states on nav links, and a compact primary CTA on desktop (remaining single-row and unclipped at `390px`); anchor `<footer>` with a distinct high-contrast band (e.g., `var(--ink)` surface with high-contrast light tokens), structured navigation/service columns, a clear action or service summary, and a hairline-separated bottom bar.

## 6. Layout Density, Readability, Hierarchy & Anti-Repetition
1. **Hero Spec Block Breathing Room:** Never stack dense key-value specs (`<dl>` / meta blocks) tightly without visual separation. Use clear vertical spacing (`gap >= 12px`), hairline dividers between rows, and `>= 4px` separation between label (`dt`) and value (`dd`) so the block scans cleanly.
2. **Desktop Table Column Budgets:** Prevent cramped 3-4 line title wraps and broken dates (`16 Des / 2026`). Keep code and date columns `white-space: nowrap`, give primary title columns generous width, and merge secondary metadata (e.g., NIM under borrower name) instead of squeezing 6+ narrow columns inside a split layout.
3. **Clean Search & Form Labels (No Truncated Placeholders):** Keep search `<label>` concise on a single line and size `<input>` + placeholder text so placeholders never clip mid-word on desktop or `390px` mobile.
4. **Minimum Readable Font Floor (`>= 12px`):** Never shrink monospace labels, table headers, breadcrumbs, or helper text below `12px` (`10-11px` hurts real-world legibility on small screens even when WCAG contrast passes). Keep body copy `>= 15px`.
5. **Consistent Semantic Status System:** Keep all status indicators in one cohesive visual grammar (e.g., dot + label). Use controlled semantic warning/danger colors (amber/red) for overdue or alert states—never an isolated solid black pill next to borderless dot labels.
6. **Balanced Column Heights & Footer Breathing Room:** Avoid lopsided 2-column layouts where a short sidebar leaves a large empty void beside a tall main column (use sticky sidebar, balanced grouping, or full-width lower sections), and keep generous spacing (`>= 48px`) above `<footer>`.
7. **Distinct Button Hierarchy:** Visually separate primary actions (solid `--accent`), secondary actions (crisp outline), and disabled/passive states (low-emphasis muted fill without heavy border) so actionable vs. non-actionable buttons never look identical.
8. **Zero Redundant Navigation / CTA Overlap:** Avoid overlapping same-intent buttons across navbar, hero, and body (e.g., navbar `"Ajukan Pinjaman"` + hero `"Lihat Daftar Aktif"` when both table and form are already visible on the same page).
9. **Proportionate, Non-Repetitive Footer:** Never inflate a heavy footer by repeating identical rules/specs already displayed 2-3 times in hero/sidebar; keep footer copy concise and unique (identity, quick links, copyright).
10. **Proportional Mobile `<h1>` Scale (`390px`):** Cap mobile `<h1>` sizing (e.g., `clamp(24px, 3.2vw, 38px)`) so headlines stay balanced relative to a `390px` viewport instead of towering over above-the-fold content.
