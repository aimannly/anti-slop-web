#!/usr/bin/env python3
"""token_contrast.py - Deterministic WCAG 2.1 contrast auditor for CSS/HTML.

Zero dependencies. Resolves CSS custom properties (:root var(--token)), parses
hex (#rgb, #rrggbb, #rrggbbaa), rgb/rgba(), hsl/hsla(), and named colors, and
audits foreground/background declarations against WCAG AA and AAA thresholds.

Usage:
    python3 scripts/token_contrast.py examples/clean-landing.html
    python3 scripts/token_contrast.py styles.css --suggest --json
    python3 scripts/token_contrast.py --pair "#6b675c" "#f5f2ea" --suggest

Exit codes: 0 = all pairs pass AA, 1 = one or more AA failures, 2 = usage error.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

VERSION = "3.0.0"

NAMED_COLORS: dict[str, tuple[int, int, int, float]] = {
    "black": (0, 0, 0, 1.0),
    "white": (255, 255, 255, 1.0),
    "transparent": (0, 0, 0, 0.0),
    "red": (255, 0, 0, 1.0),
    "green": (0, 128, 0, 1.0),
    "blue": (0, 0, 255, 1.0),
    "gray": (128, 128, 128, 1.0),
    "grey": (128, 128, 128, 1.0),
    "silver": (192, 192, 192, 1.0),
    "navy": (0, 0, 128, 1.0),
    "teal": (0, 128, 128, 1.0),
    "maroon": (128, 0, 0, 1.0),
    "olive": (128, 128, 0, 1.0),
    "yellow": (255, 255, 0, 1.0),
    "orange": (255, 165, 0, 1.0),
    "purple": (128, 0, 128, 1.0),
    "indigo": (75, 0, 130, 1.0),
    "rebeccapurple": (102, 51, 153, 1.0),
    "ivory": (255, 255, 240, 1.0),
    "beige": (245, 245, 220, 1.0),
    "linen": (250, 240, 230, 1.0),
    "whitesmoke": (245, 245, 245, 1.0),
    "slategray": (112, 128, 144, 1.0),
    "slategrey": (112, 128, 144, 1.0),
    "dimgray": (105, 105, 105, 1.0),
    "dimgrey": (105, 105, 105, 1.0),
    "crimson": (220, 20, 60, 1.0),
}

STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S | re.I)
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
VAR_RE = re.compile(r"var\(\s*(--[\w-]+)(?:\s*,\s*([^)]+))?\s*\)")
HEX_RE = re.compile(r"^#([0-9a-f]{3}|[0-9a-f]{4}|[0-9a-f]{6}|[0-9a-f]{8})$", re.I)
RGB_RE = re.compile(
    r"^rgba?\(\s*([0-9.]+%?)\s*[,\s]\s*([0-9.]+%?)\s*[,\s]\s*([0-9.]+%?)"
    r"(?:\s*[,/]\s*([0-9.]+%?))?\s*\)$",
    re.I,
)
HSL_RE = re.compile(
    r"^hsla?\(\s*([0-9.]+)(?:deg)?\s*[,\s]\s*([0-9.]+)%\s*[,\s]\s*([0-9.]+)%"
    r"(?:\s*[,/]\s*([0-9.]+%?))?\s*\)$",
    re.I,
)
PX_RE = re.compile(r"([0-9.]+)\s*px\b", re.I)
REM_RE = re.compile(r"([0-9.]+)\s*rem\b", re.I)


def strip_css_comments(css: str) -> str:
    return CSS_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), css)


def _parse_channel(val: str, max_v: float = 255.0) -> int:
    val = val.strip()
    if val.endswith("%"):
        return max(0, min(255, round(float(val[:-1]) / 100.0 * max_v)))
    return max(0, min(255, round(float(val))))


def _parse_alpha(val: str | None) -> float:
    if val is None:
        return 1.0
    val = val.strip()
    if val.endswith("%"):
        return max(0.0, min(1.0, float(val[:-1]) / 100.0))
    return max(0.0, min(1.0, float(val)))


def parse_color(raw: str) -> tuple[int, int, int, float] | None:
    """Parse a single CSS color token into (r, g, b, a)."""
    s = re.sub(r"\s*!important\s*$", "", raw.strip(), flags=re.I).strip()
    if not s:
        return None
    low = s.lower()
    if low in NAMED_COLORS:
        return NAMED_COLORS[low]

    m = HEX_RE.match(low)
    if m:
        h = m.group(1)
        if len(h) == 3:
            return (int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16), 1.0)
        if len(h) == 4:
            return (
                int(h[0] * 2, 16),
                int(h[1] * 2, 16),
                int(h[2] * 2, 16),
                int(h[3] * 2, 16) / 255.0,
            )
        if len(h) == 6:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0)
        if len(h) == 8:
            return (
                int(h[0:2], 16),
                int(h[2:4], 16),
                int(h[4:6], 16),
                int(h[6:8], 16) / 255.0,
            )

    m = RGB_RE.match(low)
    if m:
        return (
            _parse_channel(m.group(1)),
            _parse_channel(m.group(2)),
            _parse_channel(m.group(3)),
            _parse_alpha(m.group(4)),
        )

    m = HSL_RE.match(low)
    if m:
        hue = (float(m.group(1)) % 360.0) / 360.0
        sat = max(0.0, min(1.0, float(m.group(2)) / 100.0))
        light = max(0.0, min(1.0, float(m.group(3)) / 100.0))
        r, g, b = colorsys.hls_to_rgb(hue, light, sat)
        return (round(r * 255), round(g * 255), round(b * 255), _parse_alpha(m.group(4)))

    return None


def composite_over(
    fg: tuple[int, int, int, float],
    bg: tuple[int, int, int],
) -> tuple[int, int, int]:
    """Alpha-composite fg RGBA over an opaque RGB background."""
    a = fg[3]
    if a >= 0.999:
        return (fg[0], fg[1], fg[2])
    return (
        round(fg[0] * a + bg[0] * (1.0 - a)),
        round(fg[1] * a + bg[1] * (1.0 - a)),
        round(fg[2] * a + bg[2] * (1.0 - a)),
    )


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def linearize(channel: int) -> float:
        c = channel / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = linearize(rgb[0]), linearize(rgb[1]), linearize(rgb[2])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    hi, lo = (l1, l2) if l1 >= l2 else (l2, l1)
    return (hi + 0.05) / (lo + 0.05)



def apca_luminance(rgb: tuple[int, int, int]) -> float:
    """APCA 0.0.98G-4g perceptual screen luminance Y with black soft-clamp."""
    r = (rgb[0] / 255.0) ** 2.4
    g = (rgb[1] / 255.0) ** 2.4
    b = (rgb[2] / 255.0) ** 2.4
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    if y < 0.022:
        y += (0.022 - y) ** 1.414
    return y


def apca_contrast(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    """Compute signed APCA Lc value (-108 to +106). Positive = dark on light, negative = light on dark."""
    y_txt = apca_luminance(fg)
    y_bg = apca_luminance(bg)
    if abs(y_bg - y_txt) < 0.0005:
        return 0.0
    if y_bg > y_txt:
        sapc = (y_bg ** 0.56 - y_txt ** 0.57) * 1.14
        if sapc < 0.1:
            return 0.0
        return (sapc - 0.027) * 100.0
    sapc = (y_bg ** 0.65 - y_txt ** 0.62) * 1.14
    if sapc > -0.1:
        return 0.0
    return (sapc + 0.027) * 100.0


def apca_target_lc(decls: dict[str, str], selector: str, large_text: bool) -> float:
    """Return minimum |Lc| target based on font-size/weight (Bronze Simple Mode)."""
    fw = decls.get("font-weight", "").strip().lower()
    is_bold = fw in {"bold", "bolder", "600", "700", "800", "900"} or (fw.isdigit() and int(fw) >= 600)
    if large_text:
        return 45.0 if is_bold else 60.0
    return 60.0 if is_bold else 75.0


def suggest_accessible_fg(
    fg: tuple[int, int, int],
    bg: tuple[int, int, int],
    target: float = 4.5,
) -> str:
    """Binary-search lightness in HSL keeping hue and saturation to meet target."""
    if contrast_ratio(fg, bg) >= target:
        return rgb_to_hex(fg)
    h, l, s = colorsys.rgb_to_hls(fg[0] / 255.0, fg[1] / 255.0, fg[2] / 255.0)
    bg_lum = relative_luminance(bg)
    go_darker = bg_lum > 0.179

    def to_rgb(light: float) -> tuple[int, int, int]:
        r, g, b = colorsys.hls_to_rgb(h, max(0.0, min(1.0, light)), s)
        return (round(r * 255), round(g * 255), round(b * 255))

    best = (0, 0, 0) if go_darker else (255, 255, 255)
    lo, hi = (0.0, l) if go_darker else (l, 1.0)
    for _ in range(24):
        mid = (lo + hi) / 2.0
        cand = to_rgb(mid)
        if contrast_ratio(cand, bg) >= target:
            best = cand
            if go_darker:
                lo = mid
            else:
                hi = mid
        else:
            if go_darker:
                hi = mid
            else:
                lo = mid
    if contrast_ratio(best, bg) < target:
        return "#111111" if contrast_ratio((17, 17, 17), bg) >= target else "#ffffff"
    return rgb_to_hex(best)


def resolve_vars(value: str, tokens: dict[str, str], depth: int = 0) -> str:
    if depth > 8 or "var(" not in value:
        return value.strip()

    def repl(match: re.Match) -> str:
        name = match.group(1)
        fallback = match.group(2)
        if name in tokens:
            return resolve_vars(tokens[name], tokens, depth + 1)
        return resolve_vars(fallback, tokens, depth + 1) if fallback else match.group(0)

    return VAR_RE.sub(repl, value).strip()


def _extract_bg_color(raw_bg: str, tokens: dict[str, str]) -> tuple[int, int, int, float] | None:
    resolved = resolve_vars(raw_bg, tokens)
    low = resolved.lower()
    if "gradient(" in low or "url(" in low:
        return None
    direct = parse_color(resolved)
    if direct is not None:
        return direct
    for tok in re.findall(r"rgba?\([^)]+\)|hsla?\([^)]+\)|#[0-9a-f]{3,8}\b|\b[a-z]+\b", resolved, re.I):
        c = parse_color(tok)
        if c is not None and tok.lower() != "transparent":
            return c
    return None


@dataclass
class ContrastResult:
    file: str
    line: int
    selector: str
    fg_raw: str
    bg_raw: str
    fg_hex: str
    bg_hex: str
    ratio: float
    large_text: bool
    aa_target: float
    aa_pass: bool
    aaa_pass: bool
    inherited_bg: bool
    suggestion: str | None = None
    apca_lc: float = 0.0
    apca_target: float = 75.0
    apca_pass: bool = True

    def as_dict(self) -> dict:
        data = {
            "file": self.file,
            "line": self.line,
            "selector": self.selector,
            "fg_raw": self.fg_raw,
            "bg_raw": self.bg_raw,
            "fg": self.fg_hex,
            "bg": self.bg_hex,
            "ratio": round(self.ratio, 2),
            "large_text": self.large_text,
            "aa_target": self.aa_target,
            "aa_pass": self.aa_pass,
            "aaa_pass": self.aaa_pass,
            "inherited_bg": self.inherited_bg,
            "apca_lc": round(self.apca_lc, 1),
            "apca_target": self.apca_target,
            "apca_pass": self.apca_pass,
        }
        if self.suggestion is not None:
            data["suggestion"] = self.suggestion
        return data


def _iter_css_blocks(css: str, base_line: int) -> list[tuple[str, str, int]]:
    """Extract non-nested selector { declarations } blocks preserving line numbers."""
    blocks: list[tuple[str, str, int]] = []
    i = 0
    n = len(css)
    while i < n:
        brace = css.find("{", i)
        if brace == -1:
            break
        selector = css[i:brace].strip()
        if not selector:
            i = brace + 1
            continue
        # Handle @media / @supports wrappers by descending inside them
        if selector.startswith("@"):
            lower_sel = selector.lower()
            depth = 1
            j = brace + 1
            while j < n and depth > 0:
                if css[j] == "{":
                    depth += 1
                elif css[j] == "}":
                    depth -= 1
                j += 1
            inner = css[brace + 1 : j - 1]
            inner_line = base_line + css[: brace + 1].count("\n")
            if lower_sel.startswith(("@media", "@supports", "@layer", "@container")):
                blocks.extend(_iter_css_blocks(inner, inner_line))
            i = j
            continue

        # Find matching closing brace
        depth = 1
        j = brace + 1
        while j < n and depth > 0:
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
            j += 1
        body = css[brace + 1 : j - 1]
        line = base_line + css[:brace].count("\n")
        blocks.append((re.sub(r"\s+", " ", selector), body, line))
        i = j
    return blocks


def _parse_decls(body: str) -> dict[str, str]:
    decls: dict[str, str] = {}
    for part in body.split(";"):
        if ":" not in part:
            continue
        prop, val = part.split(":", 1)
        prop = prop.strip().lower()
        val = val.strip()
        if prop and val:
            decls[prop] = val
    return decls


def _is_large_text(decls: dict[str, str], selector: str) -> bool:
    size_px: float | None = None
    fs = decls.get("font-size", "")
    if fs:
        m = PX_RE.search(fs)
        if m:
            size_px = float(m.group(1))
        else:
            m = REM_RE.search(fs)
            if m:
                size_px = float(m.group(1)) * 16.0
    fw = decls.get("font-weight", "").strip().lower()
    is_bold = fw in {"bold", "bolder", "600", "700", "800", "900"} or (
        fw.isdigit() and int(fw) >= 600
    )
    if size_px is not None:
        return size_px >= 24.0 or (is_bold and size_px >= 18.66)
    sel_low = selector.lower()
    if sel_low in {"h1", "h2"}:
        return True
    return False


def audit_css_chunks(
    chunks: list[tuple[int, str]],
    file_label: str,
    default_bg: tuple[int, int, int] = (255, 255, 255),
    include_suggestions: bool = False,
) -> list[ContrastResult]:
    """Audit CSS chunks and return WCAG 2.1 contrast results."""
    blocks: list[tuple[str, str, int]] = []
    for start_line, raw_css in chunks:
        clean = strip_css_comments(raw_css)
        blocks.extend(_iter_css_blocks(clean, start_line))

    tokens: dict[str, str] = {}
    for selector, body, _ in blocks:
        if ":root" in selector or selector in {"html", "body", ":host"}:
            for prop, val in _parse_decls(body).items():
                if prop.startswith("--"):
                    tokens[prop] = val

    # Discover page base background from body or html
    base_bg = default_bg
    base_bg_raw = rgb_to_hex(default_bg)
    for selector, body, _ in blocks:
        sel_parts = [s.strip().lower() for s in selector.split(",")]
        if "body" in sel_parts or "html" in sel_parts:
            decls = _parse_decls(body)
            raw_bg = decls.get("background-color") or decls.get("background")
            if raw_bg:
                parsed = _extract_bg_color(raw_bg, tokens)
                if parsed and parsed[3] > 0.0:
                    base_bg = composite_over(parsed, default_bg)
                    base_bg_raw = raw_bg

    # Track explicit surface backgrounds by simple class/tag prefix for direct descendants
    surface_bg: dict[str, tuple[tuple[int, int, int], str]] = {}
    for selector, body, _ in blocks:
        decls = _parse_decls(body)
        raw_bg = decls.get("background-color") or decls.get("background")
        if not raw_bg:
            continue
        parsed = _extract_bg_color(raw_bg, tokens)
        if parsed and parsed[3] > 0.0:
            eff = composite_over(parsed, base_bg)
            for s in selector.split(","):
                s = s.strip()
                if " " not in s and ":" not in s:
                    surface_bg[s] = (eff, raw_bg)

    results: list[ContrastResult] = []
    seen: set[tuple[int, str]] = set()
    for selector, body, line in blocks:
        decls = _parse_decls(body)
        raw_fg = decls.get("color")
        if not raw_fg:
            continue
        resolved_fg = resolve_vars(raw_fg, tokens)
        if resolved_fg.lower() in {"transparent", "inherit", "currentcolor", "initial", "unset"}:
            continue
        # Skip gradient-clipped text (transparent text fill)
        if "background-clip" in decls and "text" in decls["background-clip"].lower():
            continue
        if "-webkit-background-clip" in decls and "text" in decls["-webkit-background-clip"].lower():
            continue
        fg_rgba = parse_color(resolved_fg)
        if fg_rgba is None or fg_rgba[3] <= 0.0:
            continue

        raw_bg = decls.get("background-color") or decls.get("background")
        inherited = False
        if raw_bg:
            # Skip hover/rule with gradient background (cannot resolve single flat bg)
            if "gradient(" in resolve_vars(raw_bg, tokens).lower():
                continue
            bg_rgba = _extract_bg_color(raw_bg, tokens)
            if bg_rgba is not None and bg_rgba[3] > 0.0:
                bg_rgb = composite_over(bg_rgba, base_bg)
                bg_label = raw_bg
            else:
                bg_rgb = base_bg
                bg_label = f"{base_bg_raw} (inherited)"
                inherited = True
        else:
            # Check if selector is descendant of a known flat surface (e.g. ".cta-inner p")
            first_tok = selector.split(",")[0].strip().split()[0].split(":")[0]
            if first_tok in surface_bg and first_tok != selector.strip():
                bg_rgb, parent_raw = surface_bg[first_tok]
                bg_label = f"{parent_raw} (via {first_tok})"
                inherited = True
            else:
                # For :hover states with no bg declared, inherit base element bg if known
                base_sel = selector.split(":")[0].strip()
                if ":" in selector and base_sel in surface_bg:
                    bg_rgb, parent_raw = surface_bg[base_sel]
                    bg_label = f"{parent_raw} (via {base_sel})"
                    inherited = True
                else:
                    bg_rgb = base_bg
                    bg_label = f"{base_bg_raw} (inherited)"
                    inherited = True

        # Avoid double-reporting identical selector+line
        key = (line, selector)
        if key in seen:
            continue
        seen.add(key)

        fg_rgb = composite_over(fg_rgba, bg_rgb)
        r = contrast_ratio(fg_rgb, bg_rgb)
        large = _is_large_text(decls, selector)
        aa_target = 3.0 if large else 4.5
        aa_pass = r >= aa_target
        aaa_pass = r >= (4.5 if large else 7.0)
        lc = apca_contrast(fg_rgb, bg_rgb)
        lc_target = apca_target_lc(decls, selector, large)
        lc_pass = abs(lc) >= lc_target
        suggestion = None
        if include_suggestions and not aa_pass:
            suggestion = suggest_accessible_fg(fg_rgb, bg_rgb, target=aa_target)

        results.append(
            ContrastResult(
                file=file_label,
                line=line,
                selector=selector,
                fg_raw=raw_fg,
                bg_raw=bg_label,
                fg_hex=rgb_to_hex(fg_rgb),
                bg_hex=rgb_to_hex(bg_rgb),
                ratio=r,
                large_text=large,
                aa_target=aa_target,
                aa_pass=aa_pass,
                aaa_pass=aaa_pass,
                inherited_bg=inherited,
                suggestion=suggestion,
                apca_lc=lc,
                apca_target=lc_target,
                apca_pass=lc_pass,
            )
        )
    return results


def audit_file(path: Path, include_suggestions: bool = False) -> list[ContrastResult]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    ext = path.suffix.lower()
    if ext in {".css", ".scss", ".sass", ".less"}:
        chunks = [(1, raw)]
    else:
        chunks = [
            (raw[: m.start(1)].count("\n") + 1, m.group(1))
            for m in STYLE_BLOCK_RE.finditer(raw)
        ]
    return audit_css_chunks(chunks, str(path), include_suggestions=include_suggestions)


def main(argv: list[str] | None = None) -> int:
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            try:
                _s.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(
        prog="token_contrast",
        description="Audit CSS/HTML color contrast against WCAG 2.1 AA/AAA.",
    )
    parser.add_argument("paths", nargs="*", help="HTML or CSS files to audit")
    parser.add_argument(
        "--pair",
        nargs=2,
        metavar=("FG", "BG"),
        help="Check a single foreground/background color pair directly",
    )
    parser.add_argument(
        "--suggest",
        action="store_true",
        help="Compute the nearest accessible foreground hex for failing pairs",
    )
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    parser.add_argument("--failures-only", action="store_true", help="Show only failing pairs")
    parser.add_argument("--version", action="version", version=f"token_contrast {VERSION}")
    args = parser.parse_args(argv)

    if args.pair:
        fg_c = parse_color(args.pair[0])
        bg_c = parse_color(args.pair[1])
        if fg_c is None or bg_c is None:
            print("token_contrast: invalid color format", file=sys.stderr)
            return 2
        bg_rgb = composite_over(bg_c, (255, 255, 255))
        fg_rgb = composite_over(fg_c, bg_rgb)
        r = contrast_ratio(fg_rgb, bg_rgb)
        aa = r >= 4.5
        aaa = r >= 7.0
        sug = suggest_accessible_fg(fg_rgb, bg_rgb, 4.5) if (args.suggest and not aa) else None
        payload = {
            "fg": rgb_to_hex(fg_rgb),
            "bg": rgb_to_hex(bg_rgb),
            "ratio": round(r, 2),
            "aa_normal": aa,
            "aa_large": r >= 3.0,
            "aaa_normal": aaa,
        }
        if sug:
            payload["suggestion"] = sug
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            status = "PASS AA" if aa else ("AA-LARGE ONLY" if r >= 3.0 else "FAIL")
            extra = f" -> try {sug}" if sug else ""
            print(f"{payload['fg']} on {payload['bg']}  {payload['ratio']:.2f}:1  [{status}]{extra}")
        return 0 if aa else 1

    if not args.paths:
        parser.print_help(sys.stderr)
        return 2

    all_results: list[ContrastResult] = []
    for p_str in args.paths:
        p = Path(p_str)
        if not p.exists():
            print(f"token_contrast: not found: {p_str}", file=sys.stderr)
            return 2
        all_results.extend(audit_file(p, include_suggestions=args.suggest))

    failures = [r for r in all_results if not r.aa_pass]
    shown = failures if args.failures_only else all_results

    if args.json:
        print(
            json.dumps(
                {
                    "tool": "token_contrast",
                    "version": VERSION,
                    "checked": len(all_results),
                    "failures": len(failures),
                    "passed": len(failures) == 0,
                    "results": [r.as_dict() for r in shown],
                },
                indent=2,
            )
        )
    else:
        for r in shown:
            tag = "PASS" if r.aa_pass else "FAIL"
            note = " (large)" if r.large_text else ""
            sug = f" -> try {r.suggestion}" if r.suggestion else ""
            print(
                f"  {tag}  {r.ratio:5.2f}:1{note:<8} {r.file}:{r.line:<4} "
                f"{r.selector:<24} {r.fg_hex} on {r.bg_hex}{sug}"
            )
        print("-" * 68)
        verdict = "PASS" if not failures else "FAIL"
        print(f"{verdict}  checked {len(all_results)} pair(s), {len(failures)} AA failure(s)")

    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
