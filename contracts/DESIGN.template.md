# DESIGN.md — <Product or Company Name>

> Visual direction contract for AI agents and `slop_lint.py --design DESIGN.md`.
> Without this file, any generated UI must be labeled "draft without direction".

## Tokens (:root — binding CSS custom properties)
```css
:root {
  --bg: #f3f4f6;
  --surface: #ffffff;
  --ink: #111315;
  --muted: #4b5563;
  --border: #d1d5db;
  --accent: #1d4ed8;
  --accent-ink: #ffffff;
  --font-sans: "Plus Jakarta Sans", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;
  --radius-sm: 6px;
  --radius-md: 10px;
}
```

## Identity & Brand Test
- Character: <2 sentences on what the product feels like and why>
- Brand Test: If the navbar is removed, the first viewport must still clearly belong to this brand.
- One Signature Element: <A recognizable layout, diagram style, or component detail>

## Palette Usage Rules
- `--bg` for page canvas; `--surface` only for interactive panels/tables.
- `--accent` reserved for primary CTA and active state only.

## Typography & Density
- Display & body typeface: `<Primary Font>`; monospace for codes/numbers (`tabular-nums`).
- Density: <low | medium | high> — specify what concrete data/UI appears above the fold.

## Component Anatomy & States
- Hero composition: <One dominant visual + brand + 1 headline + 1 short supporting sentence + 1 CTA group; zero floating badges>
- Cards: default no cards; allow only when acting as an interactive container.
- Required interactive states: `default`, `loading`, `empty`, `error`.

## Dials
- ENERGY: <1-3>/3
- RHYTHM: <1-3>/3
- MOTION: <1-3>/3

## Do's & Don'ts
- DO: <Project-specific craft rule>
- DON'T: Avoid Gen-1 slop (purple neon gradients, frosted glass, 3-icon grids) and Gen-2 slop (unrequested warm-paper cream + serif + terracotta).
