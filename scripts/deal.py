#!/usr/bin/env python3
"""deal.py - Programmatic design direction dealer for anti-slop-web v3.0.0.

Breaks distributional convergence BEFORE writing HTML by dealing:
  - Business-kind rules (software, tech, gaming, product, service, place)
  - A WCAG AA + APCA verified non-slop palette (no Gen-1 purple, no Gen-2 cream/terracotta)
  - A purposeful font pairing
  - 1 of 11 tested hero layouts
  - 1-2 trade-appropriate interactive/motion moments + Dials (ENERGY, RHYTHM, MOTION)

Zero external dependencies. Python 3.11+.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

VERSION = "3.0.0"

BUSINESS_KINDS = ("software", "tech", "gaming", "product", "service", "place")

HERO_LAYOUTS: dict[str, dict[str, str]] = {
    "split": {
        "structure": "Asymmetric 55/45 split: brand + headline + CTA left, live product UI or photo right.",
        "best_for": "software,service,product",
    },
    "centred": {
        "structure": "Disciplined centered display headline over a wide, uncropped product frame below.",
        "best_for": "software,tech",
    },
    "product": {
        "structure": "Full-width interactive product surface or live data table immediately above the fold.",
        "best_for": "software,tech,product",
    },
    "photo": {
        "structure": "Full-bleed real photograph with contrast-verified scrim and crisp bottom-left typography.",
        "best_for": "place,product,service",
    },
    "place": {
        "structure": "Architectural/venue photograph paired with practical hours, address, and direct action.",
        "best_for": "place,service",
    },
    "collage": {
        "structure": "Structured 2-to-3 frame editorial photo mosaic with aligned outer edges and zero overlap.",
        "best_for": "place,product",
    },
    "editorial": {
        "structure": "Magazine-style masthead, sharp rule divider, strong lead paragraph, and right-rail spec list.",
        "best_for": "service,place,software",
    },
    "word": {
        "structure": "Oversized typographic brand mark as the hero visual anchor with tight supporting deck.",
        "best_for": "tech,gaming,product",
    },
    "film": {
        "structure": "Widescreen 16:9 media frame (video/demo reel with static poster fallback) + concise caption bar.",
        "best_for": "gaming,tech,product",
    },
    "statement": {
        "structure": "High-contrast solid canvas with one concrete positioning statement and direct spec strip.",
        "best_for": "software,service,tech",
    },
    "triptych": {
        "structure": "Three vertical visual columns showing distinct real states/materials (not 3 generic icon cards).",
        "best_for": "product,place,gaming",
    },
}

# Every palette below is pre-verified for WCAG AA (>=4.5:1) and APCA (|Lc| >= 75 body, >= 60 bold/accent)
# and deliberately avoids Gen-1 neon purple AND Gen-2 warm-paper cream + terracotta.
PALETTES: list[dict[str, object]] = [
    {
        "id": "workshop-steel-cobalt",
        "label": "Workshop Steel & Signal Cobalt",
        "kinds": ("software", "service", "product"),
        "tokens": {
            "--bg": "#f3f4f6",
            "--surface": "#ffffff",
            "--ink": "#111315",
            "--muted": "#374151",
            "--border": "#d1d5db",
            "--accent": "#1d4ed8",
            "--accent-ink": "#ffffff",
        },
    },
    {
        "id": "blueprint-chalk-navy",
        "label": "Blueprint Chalk & Maritime Navy",
        "kinds": ("software", "tech", "service"),
        "tokens": {
            "--bg": "#f8fafc",
            "--surface": "#ffffff",
            "--ink": "#0f172a",
            "--muted": "#334155",
            "--border": "#cbd5e1",
            "--accent": "#0b3d91",
            "--accent-ink": "#ffffff",
        },
    },
    {
        "id": "clinical-ice-teal",
        "label": "Clinical Ice & Deep Teal",
        "kinds": ("service", "place", "product"),
        "tokens": {
            "--bg": "#f4f8f7",
            "--surface": "#ffffff",
            "--ink": "#0f1f1f",
            "--muted": "#334e4e",
            "--border": "#cbd8d6",
            "--accent": "#0f5c5c",
            "--accent-ink": "#ffffff",
        },
    },
    {
        "id": "graphite-amber-lab",
        "label": "Graphite Lab & Signal Amber (Dark)",
        "kinds": ("software", "tech", "gaming"),
        "tokens": {
            "--bg": "#111317",
            "--surface": "#1b1f26",
            "--ink": "#f3f4f6",
            "--muted": "#cfd6e2",
            "--border": "#2e3542",
            "--accent": "#f59e0b",
            "--accent-ink": "#111317",
        },
    },
    {
        "id": "obsidian-lime-console",
        "label": "Obsidian Console & Acid Chartreuse (Dark)",
        "kinds": ("tech", "gaming", "software"),
        "tokens": {
            "--bg": "#0e1111",
            "--surface": "#171c1c",
            "--ink": "#f4f7f5",
            "--muted": "#cdd8d3",
            "--border": "#2b3535",
            "--accent": "#a3e635",
            "--accent-ink": "#0e1111",
        },
    },
    {
        "id": "gallery-white-oxblood",
        "label": "Gallery White & Deep Oxblood",
        "kinds": ("place", "product", "service"),
        "tokens": {
            "--bg": "#ffffff",
            "--surface": "#f4f4f5",
            "--ink": "#141416",
            "--muted": "#3f3f46",
            "--border": "#d4d4d8",
            "--accent": "#7f1d1d",
            "--accent-ink": "#ffffff",
        },
    },
]

FONT_PAIRINGS: list[dict[str, object]] = [
    {
        "id": "fraunces-jakarta-jetbrains",
        "kinds": ("software", "service", "product"),
        "font_display": '"Fraunces", "Bitstream Charter", Georgia, serif',
        "font_sans": '"Plus Jakarta Sans", "Carlito", system-ui, sans-serif',
        "font_mono": '"JetBrains Mono", "Liberation Mono", ui-monospace, monospace',
    },
    {
        "id": "space-plex-mono",
        "kinds": ("tech", "gaming", "software"),
        "font_display": '"Space Grotesk", "Noto Sans Display", system-ui, sans-serif',
        "font_sans": '"IBM Plex Sans", "Liberation Sans", system-ui, sans-serif',
        "font_mono": '"IBM Plex Mono", "Liberation Mono", ui-monospace, monospace',
    },
    {
        "id": "newsreader-plex-mono",
        "kinds": ("service", "place", "software"),
        "font_display": '"Newsreader", "Caladea", Georgia, serif',
        "font_sans": '"IBM Plex Sans", "Noto Sans", system-ui, sans-serif',
        "font_mono": '"IBM Plex Mono", "Liberation Mono", ui-monospace, monospace',
    },
    {
        "id": "instrument-inter-mono",
        "kinds": ("place", "product", "service"),
        "font_display": '"Instrument Serif", "C059", "Liberation Serif", Georgia, serif',
        "font_sans": '"Inter", "Noto Sans", system-ui, sans-serif',
        "font_mono": '"IBM Plex Mono", "Liberation Mono", ui-monospace, monospace',
    },
    {
        "id": "barlow-condensed-inter-fira",
        "kinds": ("tech", "gaming", "place"),
        "font_display": '"Barlow Condensed", "Liberation Sans Narrow", "Nimbus Sans Narrow", sans-serif',
        "font_sans": '"Inter", "Liberation Sans", system-ui, sans-serif',
        "font_mono": '"Fira Code", "Liberation Mono", ui-monospace, monospace',
    },
    {
        "id": "bricolage-manrope-jetbrains",
        "kinds": ("software", "product", "service"),
        "font_display": '"Bricolage Grotesque", "Noto Sans Display", system-ui, sans-serif',
        "font_sans": '"Manrope", "Carlito", system-ui, sans-serif',
        "font_mono": '"JetBrains Mono", "Liberation Mono", ui-monospace, monospace',
    },
    {
        "id": "syne-archivo-fira",
        "kinds": ("gaming", "tech", "product"),
        "font_display": '"Syne", "Nimbus Sans Narrow", system-ui, sans-serif',
        "font_sans": '"Archivo", "Liberation Sans", system-ui, sans-serif',
        "font_mono": '"Fira Code", "Liberation Mono", ui-monospace, monospace',
    },
    {
        "id": "outfit-dm-jetbrains",
        "kinds": ("product", "place", "software"),
        "font_display": '"Outfit", "Noto Sans Display", system-ui, sans-serif',
        "font_sans": '"DM Sans", "Carlito", system-ui, sans-serif',
        "font_mono": '"JetBrains Mono", "Liberation Mono", ui-monospace, monospace',
    },
]

MOMENTS_BY_KIND: dict[str, list[str]] = {
    "software": [
        "Interactive live filter/tab switcher that mutates real DOM rows in place",
        "Copyable CLI/API snippet with immediate state confirmation",
        "Interactive pricing/tier calculator with tabular-nums updates",
    ],
    "tech": [
        "Node-and-line architecture diagram with clickable stage inspector",
        "Interactive benchmark toggle comparing measured latency/throughput",
        "Subtle GPU/canvas ground capped at <=4 WebGL contexts with static mobile fallback",
    ],
    "gaming": [
        "Widescreen media frame with frame-accurate play/mute toggle and static poster",
        "Interactive build/spec switcher with crisp keyboard navigation",
        "Controlled WebGL shader ground with prefers-reduced-motion static fallback",
    ],
    "product": [
        "Material/variant switcher updating real product photo and price simultaneously",
        "Expandable specification sheet with exact dimensions and weight",
    ],
    "service": [
        "Interactive schedule/fee estimator showing transparent local pricing",
        "Step-by-step intake checklist with real validation states",
    ],
    "place": [
        "Curated multi-frame photo strip with clean aspect lock and zero overlay clutter",
        "Direct hours/location/booking drawer with crisp keyboard focus",
    ],
}

DIALS_BY_KIND: dict[str, dict[str, int]] = {
    "software": {"ENERGY": 2, "RHYTHM": 2, "MOTION": 1},
    "tech": {"ENERGY": 2, "RHYTHM": 3, "MOTION": 2},
    "gaming": {"ENERGY": 3, "RHYTHM": 3, "MOTION": 2},
    "product": {"ENERGY": 2, "RHYTHM": 2, "MOTION": 1},
    "service": {"ENERGY": 2, "RHYTHM": 2, "MOTION": 1},
    "place": {"ENERGY": 1, "RHYTHM": 2, "MOTION": 1},
}


@dataclass(frozen=True)
class DealResult:
    kind: str
    seed: int
    allow_webgl: bool
    webgl_max_contexts: int
    palette_id: str
    palette_label: str
    tokens: dict[str, str]
    font_pairing_id: str
    font_display: str
    font_sans: str
    font_mono: str
    hero_layout: str
    hero_structure: str
    moments: list[str]
    dials: dict[str, int]


def deal(kind: str, seed: int | None = None, hero_override: str | None = None) -> DealResult:
    if kind not in BUSINESS_KINDS:
        raise ValueError(f"Unsupported business kind: {kind!r}. Choose from {', '.join(BUSINESS_KINDS)}")
    actual_seed = seed if seed is not None else random.randint(1, 999_999)
    rng = random.Random(actual_seed)

    pal_candidates = [p for p in PALETTES if kind in p["kinds"]] or PALETTES
    pal = rng.choice(pal_candidates)

    font_candidates = [f for f in FONT_PAIRINGS if kind in f["kinds"]] or FONT_PAIRINGS
    fp = rng.choice(font_candidates)

    if hero_override:
        if hero_override not in HERO_LAYOUTS:
            raise ValueError(f"Unknown hero layout: {hero_override!r}")
        hero_name = hero_override
    else:
        hero_candidates = [k for k, v in HERO_LAYOUTS.items() if kind in v["best_for"].split(",")]
        hero_name = rng.choice(hero_candidates or list(HERO_LAYOUTS))

    pool = MOMENTS_BY_KIND[kind]
    count = min(2, len(pool))
    moments = rng.sample(pool, k=count)

    allow_webgl = kind in ("software", "tech", "gaming")
    return DealResult(
        kind=kind,
        seed=actual_seed,
        allow_webgl=allow_webgl,
        webgl_max_contexts=4 if allow_webgl else 0,
        palette_id=str(pal["id"]),
        palette_label=str(pal["label"]),
        tokens=dict(pal["tokens"]),  # type: ignore[arg-type]
        font_pairing_id=str(fp["id"]),
        font_display=str(fp["font_display"]),
        font_sans=str(fp["font_sans"]),
        font_mono=str(fp["font_mono"]),
        hero_layout=hero_name,
        hero_structure=HERO_LAYOUTS[hero_name]["structure"],
        moments=moments,
        dials=dict(DIALS_BY_KIND[kind]),
    )


def render_design_md(res: DealResult, project_name: str = "Project") -> str:
    token_lines = [f"  {k}: {v};" for k, v in res.tokens.items()]
    token_lines.append(f"  --font-display: {res.font_display};")
    token_lines.append(f"  --font-sans: {res.font_sans};")
    token_lines.append(f"  --font-mono: {res.font_mono};")
    token_lines.append("  --radius-sm: 6px;")
    token_lines.append("  --radius-md: 10px;")
    moments_md = "\n".join(f"- {m}" for m in res.moments)
    webgl_line = (
        f"WebGL/shaders allowed (max {res.webgl_max_contexts} contexts; static mobile & reduced-motion fallback required)."
        if res.allow_webgl
        else "ZERO WebGL/shaders for this business kind. Lead with real photographs, crisp typography, and flat surfaces."
    )
    return (
        f"# DESIGN.md — {project_name}\n\n"
        f"> Generated by `scripts/deal.py` (kind: `{res.kind}`, seed: `{res.seed}`, palette: `{res.palette_id}`).\n\n"
        "## Tokens (:root — binding CSS custom properties)\n"
        "```css\n:root {\n"
        + "\n".join(token_lines)
        + "\n}\n```\n\n"
        "## Identity & Brand Test\n"
        f"- Business kind: `{res.kind}` · Palette: {res.palette_label}.\n"
        "- Brand Test: If the navbar is removed, the first viewport must still clearly identify this brand.\n"
        "- One Signature Element: Define one recognizable visual or interactive detail unique to this product.\n\n"
        "## Hero Layout & Moments\n"
        f"- Dealt hero layout: **`{res.hero_layout}`** — {res.hero_structure}\n"
        f"- Effects policy: {webgl_line}\n"
        "### Dealt Moments (1–2 per page)\n"
        f"{moments_md}\n\n"
        "## Component Anatomy & States\n"
        "- Default: no decorative cards. Use bordered containers only for interactive controls, pricing tiers, or data tables.\n"
        "- Required interactive states: `default`, `loading`, `empty`, `error`.\n\n"
        "## Dials\n"
        f"- ENERGY: {res.dials['ENERGY']}/3\n"
        f"- RHYTHM: {res.dials['RHYTHM']}/3\n"
        f"- MOTION: {res.dials['MOTION']}/3\n\n"
        "## Do's & Don'ts\n"
        "- DO: Bind all CSS colors and primary fonts to the `:root` tokens above (`slop_lint.py --design DESIGN.md`).\n"
        "- DON'T: Avoid Gen-1 slop (purple neon gradients, frosted glass, 3-icon grids) and Gen-2 slop (unrequested cream warm-paper + serif + terracotta).\n"
    )


def main(argv: list[str] | None = None) -> int:
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            try:
                _s.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(
        prog="deal",
        description="Deal a deterministic non-slop design direction (palette, font, hero layout, moments).",
    )
    parser.add_argument(
        "--kind",
        choices=BUSINESS_KINDS,
        default="software",
        help="business kind (default: software)",
    )
    parser.add_argument("--seed", type=int, default=None, help="deterministic integer seed")
    parser.add_argument("--hero", choices=sorted(HERO_LAYOUTS), default=None, help="force a specific hero layout")
    parser.add_argument("--name", default="Project", help="project name for generated DESIGN.md")
    parser.add_argument("--write-design", metavar="PATH", help="write a binding DESIGN.md to PATH")
    parser.add_argument("--json", action="store_true", help="output JSON")
    parser.add_argument("--version", action="version", version=f"deal {VERSION}")
    args = parser.parse_args(argv)

    res = deal(args.kind, seed=args.seed, hero_override=args.hero)
    if args.write_design:
        out = Path(args.write_design)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_design_md(res, project_name=args.name), encoding="utf-8")

    if args.json:
        print(json.dumps(asdict(res), indent=2, ensure_ascii=False))
    else:
        print(f"anti-slop-web dealer ({res.kind}, seed={res.seed})")
        print(f"  Palette : {res.palette_label} ({res.palette_id})")
        print(f"  Fonts   : {res.font_display} | {res.font_sans} | {res.font_mono}")
        print(f"  Hero    : {res.hero_layout} — {res.hero_structure}")
        print(f"  WebGL   : {'allowed (max 4)' if res.allow_webgl else 'disabled (0 contexts)'}")
        print(f"  Dials   : ENERGY {res.dials['ENERGY']}/3 · RHYTHM {res.dials['RHYTHM']}/3 · MOTION {res.dials['MOTION']}/3")
        print("  Moments :")
        for m in res.moments:
            print(f"    - {m}")
        if args.write_design:
            print(f"  Wrote   : {args.write_design}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
