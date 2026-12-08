# Anti-Slop Design Tokens

Telling an agent "do not use purple gradients or default Inter" without offering verified alternatives causes **rebound slop**: every page turns into warm cream (`#f5f2ea`), Palatino serif, and forest green.

Pick **one** token kit below that fits the product's physical world, then customize it to match any existing brand asset. Every text/surface pair below has been verified with `scripts/token_contrast.py` to exceed WCAG 2.1 AA (4.5:1 normal text).

## 1. Six verified colour kits

### Kit A: Warm Paper & Moss (editorial, healthcare, local services)

| Token | Value | Use | Contrast vs base |
|---|---|---|---|
| `--bg` | `#f5f2ea` | Page field | - |
| `--surface` | `#fffdf7` | Elevated table / artifact | - |
| `--ink` | `#1a1916` | Primary text | 15.71:1 |
| `--muted` | `#575349` | Secondary copy, labels | 6.85:1 |
| `--rule` | `#d8d2c4` | 1px dividers, borders | - |
| `--accent` | `#1f5c45` | Primary CTA, key state (<10% area) | 7.02:1 (white on accent: 7.85:1) |
| `--accent-soft` | `#e6ede7` | Subtle highlight band | - |

### Kit B: Limestone & Terracotta (hospitality, craft, Indonesian F&B / workshop)

| Token | Value | Use | Contrast vs base |
|---|---|---|---|
| `--bg` | `#f6f3ee` | Page field | - |
| `--surface` | `#ffffff` | Cards, spec tables | - |
| `--ink` | `#1f1a17` | Primary text | 15.57:1 |
| `--muted` | `#5c524b` | Metadata, captions | 6.87:1 |
| `--rule` | `#dfd7cd` | Hairline rules | - |
| `--accent` | `#a63d20` | Primary CTA, active indicator | 5.73:1 (white on accent: 6.34:1) |
| `--accent-soft` | `#f4e7e2` | Callout band | - |

### Kit C: Cool Chalk & Cobalt (developer tools, infrastructure, technical SaaS)

| Token | Value | Use | Contrast vs base |
|---|---|---|---|
| `--bg` | `#f7f8fa` | Page field | - |
| `--surface` | `#ffffff` | Code panels, consoles | - |
| `--ink` | `#0f172a` | Primary text | 16.80:1 |
| `--muted` | `#475569` | Secondary labels, meta | 7.13:1 |
| `--rule` | `#d8dee9` | Panel borders | - |
| `--accent` | `#1d4ed8` | Links, primary action | 6.31:1 (white on accent: 6.70:1) |
| `--accent-soft` | `#e8effd` | Inline callout surface | - |

### Kit D: Industrial Slate & Ochre (logistics, manufacturing, hardware, ops)

| Token | Value | Use | Contrast vs base |
|---|---|---|---|
| `--bg` | `#eef0f2` | Page field | - |
| `--surface` | `#f9fafb` | Data tables, schedules | - |
| `--ink` | `#14181f` | Primary text | 15.58:1 |
| `--muted` | `#464e59` | Field labels, timestamps | 7.37:1 |
| `--rule` | `#cdd3db` | Grid rules | - |
| `--accent` | `#8f4a00` | Primary CTA, key status | 5.84:1 (white on accent: 6.67:1) |
| `--accent-soft` | `#f6ecdf` | Notice banner | - |

### Kit E: Graphite & Warm Amber (dark-mode utility, audio/video, CLI dashboards)

| Token | Value | Use | Contrast vs base |
|---|---|---|---|
| `--bg` | `#111315` | Page field (not pure `#000` or violet `#0b0618`) | - |
| `--surface` | `#191c20` | Elevated panel | - |
| `--ink` | `#f1f3f5` | Primary text | 16.74:1 |
| `--muted` | `#9ca3af` | Secondary copy, timestamps | 7.33:1 |
| `--rule` | `#2b3036` | Subtle 1px divider | - |
| `--accent` | `#e09f3e` | Highlights, active CTA fill (with `#111315` text) | 8.16:1 (`#111315` on accent) |
| `--accent-soft` | `#262117` | Subtle amber row tint | - |

### Kit F: Bone & Oxblood (legal, publishing, finance, research reports)

| Token | Value | Use | Contrast vs base |
|---|---|---|---|
| `--bg` | `#f8f6f2` | Page field | - |
| `--surface` | `#ffffff` | Tables, callouts | - |
| `--ink` | `#1c1917` | Primary text | 16.20:1 |
| `--muted` | `#57534e` | Footnotes, bylines | 7.07:1 |
| `--rule` | `#ded8cf` | Editorial rules | - |
| `--accent` | `#7f1d2d` | Primary CTA, section markers | 9.19:1 (white on accent: 9.92:1) |
| `--accent-soft` | `#f3e6e8` | Highlight block | - |

*(Verify any modification immediately with `python3 scripts/token_contrast.py <file> --suggest`.)*

## 2. Six typeface pairings (open-source + offline fallbacks)

Avoid shipping bare `Inter, system-ui` as both display and body on every site unless the layout has extreme typographic precision.

| Domain | Display font | Body font | Mono (optional) |
|---|---|---|---|
| Editorial / healthcare | `Instrument Serif` or `Newsreader` | `Plus Jakarta Sans` or `DM Sans` | `JetBrains Mono` |
| Developer tool / API | `Space Grotesk` or `IBM Plex Sans` | `IBM Plex Sans` | `IBM Plex Mono` |
| Indonesian local service | `Fraunces` or `Lora` | `Source Sans 3` or `Work Sans` | `Fira Code` |
| Industrial / logistics | `Archivo` or `Barlow` | `Public Sans` | `IBM Plex Mono` |
| Finance / publishing | `Source Serif 4` or `EB Garamond` | `Inter` or `IBM Plex Sans` | `Roboto Mono` |
| Zero-network local stack | `"Iowan Old Style", "Palatino Linotype", Georgia, serif` | `ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif` | `ui-monospace, "SFMono-Regular", Menlo, monospace` |

## 3. Consistent radius, spacing, and motion scales

```css
:root {
  /* Type scale: 5 sizes cover 95% of pages */
  --text-xs: 0.75rem;     /* 12px - table headers, eyebrow */
  --text-sm: 0.875rem;    /* 14px - nav, captions, fine print */
  --text-base: 1.0625rem; /* 17px - body copy */
  --text-lg: 1.25rem;     /* 20px - lede, card titles */
  --text-h2: clamp(1.75rem, 3vw, 2.5rem);
  --text-h1: clamp(2.5rem, 5vw, 4rem);

  /* Spacing: 4/8px grid */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-6: 24px;
  --space-8: 32px;
  --space-12: 48px;
  --space-16: 64px;
  --space-24: 96px;

  /* Radii: never 24-32px on everything */
  --radius-sm: 2px;       /* buttons, inputs */
  --radius-md: 6px;       /* artifacts, panels */
  --radius-lg: 10px;      /* cards (max 12px) */
  --radius-pill: 999px;   /* small tags/badges only */

  /* Shadows: elevation, never glow */
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.06);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.08);

  /* Motion: state changes only */
  --dur-fast: 140ms;
  --dur-base: 200ms;
  --ease-out: cubic-bezier(0.2, 0.8, 0.2, 1);
}
```

## 4. Tailwind v4 `@theme` starter

Drop this into `app.css` so components use semantic tokens (`bg-surface`, `text-muted`, `border-rule`, `bg-accent`) instead of scattered `bg-purple-600 rounded-3xl shadow-2xl`.

```css
@import "tailwindcss";

@theme {
  --color-bg: #f7f8fa;
  --color-surface: #ffffff;
  --color-ink: #0f172a;
  --color-muted: #475569;
  --color-rule: #d8dee9;
  --color-accent: #1d4ed8;
  --color-accent-soft: #e8effd;

  --radius-control: 6px;
  --radius-panel: 8px;

  --font-display: "IBM Plex Sans", ui-sans-serif, system-ui, sans-serif;
  --font-body: "IBM Plex Sans", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, monospace;
}
```
