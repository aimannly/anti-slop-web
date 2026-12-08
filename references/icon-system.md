# Custom SVG Icon System (`assets/icons/`)

Replace decorative emoji (Pattern #6) and mismatched icon roulette (Pattern #12) with **one** consistent custom SVG family per project. Every icon in `assets/icons/` is hand-authored on a `24x24` integer-aligned optical grid using `currentColor`, `aria-hidden="true"`, and zero hardcoded brand colours or gradients.

![Custom Non-Slop SVG Icon System Specimen](../docs/icon-specimen.png)

## 1. Available icon families (48 icons + 3 brand marks + sprite)

Each family provides the exact same **12 high-utility UI icons** (`arrow-up-right`, `calendar`, `check`, `clock`, `code`, `file-text`, `filter`, `layers`, `lock`, `search`, `sliders`, `terminal`) so you can swap aesthetic voice without changing markup semantics:

| Family folder | Geometry & stroke | Visual voice | Recommended token kits |
|---|---|---|---|
| `assets/icons/mono-line/` | `1.6px` stroke, `square` cap, `miter` join | Sharp Swiss modern monochrome (Vercel / Geist / Braun feel) | Kit C (Chalk & Cobalt), Kit D (Slate & Ochre), Kit E (Graphite & Amber) |
| `assets/icons/solid-geometric/` | Pure `fill="currentColor"` + `evenodd` negative-space cutouts | Confident bold monochrome; stays crisp at `14-18px` | Kit D (Slate & Ochre), Kit B (Limestone & Terracotta), dense dashboards |
| `assets/icons/hairline-editorial/` | `1.05px` fine stroke, `butt` cap, subtle `0.35` guide lines | Magazine / architectural print restraint | Kit A (Warm Paper & Moss), Kit F (Bone & Oxblood), portfolios |
| `assets/icons/duotone-ink/` | `1.5px` stroke + `0.14` opacity geometric tint (`currentColor`) | Layered depth using **one** dynamic colour token (no hardcoded purple) | Any kit — inherits your CSS `color` property automatically |

### Additional bundled assets

- **`assets/icons/brand/`** — Three chamfered architectural logo marks for `anti-slop-web` (`anti-slop-mark-mono.svg`, `anti-slop-badge-dark.svg`, `anti-slop-badge-moss.svg`). Use as a structural reference for simple, favicon-safe monochrome wordmark symbols.
- **`assets/icons/sprite-mono-line.svg`** — Ready-to-embed `<symbol>` sprite containing all 12 `mono-line` icons (`#icon-calendar`, `#icon-terminal`, etc.) for single-asset loading.

## 2. Hard rules when using or authoring icons

1. **One family per project.** Never pair a `solid-geometric` icon with a `hairline-editorial` icon or mix rounded 2px icons next to sharp 1px icons.
2. **One size scale.** Stick to two or three fixed sizes (`16px` inline with text/buttons, `20px` navigation/inputs, `24px` section markers).
3. **Never hardcode stroke colours inside icon files.** Always use `currentColor` so light mode, dark mode, hover, and high-contrast themes work from CSS tokens alone.
4. **Skip icons when numbers or rules are clearer.** Ordered steps work better with `01`, `02`, `03` (`tabular-nums`) than three forced metaphors.
5. **Accessible semantics:**
   - Decorative icon next to visible text -> `aria-hidden="true"` (default in all 48 bundled SVGs).
   - Icon-only button -> keep `aria-hidden="true"` on the `<svg>` and put `aria-label="..."` on the `<button>`.
   - Standalone meaningful graphic -> `role="img"` plus `aria-label="..."` (see `assets/icons/brand/`).

## 3. What NOT to generate (AI icon slop tells)

Avoid generating these tropes when authoring new custom SVGs:

- Four-point **AI sparkles** (`✨`) placed above buttons, headings, or input boxes.
- **Glowing brains**, magic wands, generic lightbulbs, or cartoon rocket ships representing "speed" or "intelligence".
- **Gradient strokes** (`stroke="url(#purple-pink)"`) or neon `filter: drop-shadow(0 0 12px ...)` on tiny 24px icons.
- **Oversized rounded badge circles** (`48px` translucent purple pills) around every feature title.
- **Unaligned sub-pixel paths** exported with 400+ floating-point spline commands instead of clean geometric primitives (`<rect>`, `<circle>`, `<path>` on `0.5` / `1.0` grid increments).

## 4. Authoring a new matching SVG icon

When the project needs an icon beyond the 12 bundled references, derive it from the chosen family's exact specification:

- **Canvas:** `viewBox="0 0 24 24"`, keep all strokes inside the `3..21` safe box (`3px` optical padding).
- **Optical balance:** squares occupy ~`15x15` to `17x17`; circles expand slightly to `r="8.5"` (`17px` diameter) so they feel equal in visual mass.
- **Keep paths minimal:** aim for `1` to `6` clean primitives per icon. If a metaphor requires more than 8 tiny shapes, simplify the concept or use a text label instead.

## 5. Usage examples

### Inline SVG (zero extra requests, full CSS control)

```html
<style>
  .meta-row {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    color: var(--muted);
    font-size: 14px;
  }
  .meta-row svg {
    width: 16px;
    height: 16px;
    flex-shrink: 0;
  }
</style>

<span class="meta-row">
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="16" height="16"
       fill="none" stroke="currentColor" stroke-width="1.6"
       stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true">
    <circle cx="12" cy="12" r="8.5"/>
    <path d="M12 7V12L15.5 14"/>
  </svg>
  Draft generated in 40 seconds
</span>
```

### Shared SVG `<symbol>` sprite (`sprite-mono-line.svg`)

```html
<!-- Paste contents of assets/icons/sprite-mono-line.svg once near <body> start -->
<a href="#replay" class="inline-link">
  <svg width="16" height="16" aria-hidden="true"><use href="#icon-terminal"/></svg>
  Inspect CLI replay command
</a>
```
