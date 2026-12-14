#!/usr/bin/env python3
"""cleanroom_study.py - Clean-Room Website Design & Motion Blueprint Extractor.

Inspired by clean-room reverse-engineering workflows (Study -> Build -> Check -> Ready)
tailored strictly for websites inside anti-slop-web:

1. Study (`--url` or `--file`): Renders the target page in Headless Chromium across
   three responsive viewports (1440x900, 768x1024, 390x844) and extracts ONLY
   observable visual evidence — section geometry, responsive grid/flex structure,
   computed typography scale, color roles with WCAG/APCA contrast, border radii,
   CSS transitions, @keyframes parameters, live :hover deltas, and viewport screenshots.
   Raw HTML, CSS, JS, logos, and proprietary copy are NEVER written to the blueprint.
2. Output: Produces an agent-ready clean-room bundle:
   - `cleanroom_spec.json` (structured evidence + coverage & unknowns)
   - `DESIGN_BLUEPRINT.md` (concise ~80-line contract for coding agents)
   - `desktop_1440.png`, `tablet_768.png`, `mobile_390.png`
3. Check (`--compare <build.html> --against <cleanroom_spec.json>`): Audits a newly
   rebuilt website against the clean-room blueprint for layout/typography/motion
   alignment, zero horizontal overflow, WCAG AA contrast, and slop_lint >= 85.

Optional dependency:
    pip install 'anti-slop-web[browser]'   (selenium + local Chromium + chromedriver)

Usage:
    python3 scripts/cleanroom_study.py https://example.com --out references/cleanroom/example
    python3 scripts/cleanroom_study.py --file examples/v3/api-provider-kirimhook/index.html --out references/cleanroom/kirimhook
    python3 scripts/cleanroom_study.py --compare my-site/index.html --against references/cleanroom/kirimhook/cleanroom_spec.json
"""

from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
import functools
import http.server
import json
import re
import shutil
import socketserver
import sys
import threading
import time
import urllib.parse
from pathlib import Path
from typing import Any

VERSION = "3.0.4"
MISSING_DEPENDENCY_EXIT_CODE = 3
STUDY_VIEWPORTS = [
    ("desktop", 1440, 900),
    ("tablet", 768, 1024),
    ("mobile", 390, 844),
]
DEPENDENCY_INSTALL_HINT = (
    "cleanroom_study requires optional dependency 'selenium' plus local Chromium and chromedriver. "
    "Install via: pip install 'anti-slop-web[browser]' (or pip install selenium) "
    "and install Chromium + chromedriver."
)

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import slop_lint  # noqa: E402
import token_contrast  # noqa: E402

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.action_chains import ActionChains
    from selenium.webdriver.common.by import By

    _SELENIUM_IMPORT_ERROR: ImportError | None = None
except ImportError as _exc:  # pragma: no cover - optional dependency guard
    webdriver = None  # type: ignore[assignment]
    Options = None  # type: ignore[assignment]
    Service = None  # type: ignore[assignment]
    ActionChains = None  # type: ignore[assignment]
    By = None  # type: ignore[assignment]
    _SELENIUM_IMPORT_ERROR = _exc


class CleanRoomDependencyError(RuntimeError):
    """Raised when selenium, Chromium, or chromedriver is missing."""


RGB_RE = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([0-9.]+))?\s*\)")


def rgba_to_hex(css_val: str) -> str | None:
    """Convert computed CSS `rgb(...)` / `rgba(...)` into `#rrggbb` (returns None if transparent)."""
    if not css_val:
        return None
    m = RGB_RE.match(css_val.strip())
    if not m:
        return None
    r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
    a = float(m.group(4)) if m.group(4) is not None else 1.0
    if a <= 0.05:
        return None
    return f"#{r:02x}{g:02x}{b:02x}"


def parse_px(val: str | float | int | None) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    if not val:
        return 0.0
    m = re.match(r"(-?\d+(?:\.\d+)?)", str(val).strip())
    return float(m.group(1)) if m else 0.0


def slugify_target(target: str) -> str:
    if re.match(r"^https?://", target, re.IGNORECASE):
        host = (urllib.parse.urlparse(target).hostname or "site").lower().removeprefix("www.")
        stem = host.split(".")[0] if "." in host else host
    else:
        p = Path(target)
        stem = p.parent.name if p.stem.lower() == "index" and p.parent.name else p.stem
    return re.sub(r"[^a-z0-9]+", "_", stem.lower()).strip("_")[:32] or "site"


def _resolve_browser_binaries() -> tuple[str, str]:
    if _SELENIUM_IMPORT_ERROR is not None or webdriver is None:
        raise CleanRoomDependencyError(DEPENDENCY_INSTALL_HINT)
    chromium = (
        shutil.which("chromium")
        or shutil.which("chromium-browser")
        or shutil.which("google-chrome")
        or ("/usr/bin/chromium" if Path("/usr/bin/chromium").is_file() else None)
    )
    chromedriver = (
        shutil.which("chromedriver")
        or ("/usr/bin/chromedriver" if Path("/usr/bin/chromedriver").is_file() else None)
    )
    if not chromium or not chromedriver:
        missing = []
        if not chromium:
            missing.append("Chromium/Chrome binary")
        if not chromedriver:
            missing.append("chromedriver binary")
        raise CleanRoomDependencyError(f"Missing {', '.join(missing)}. {DEPENDENCY_INSTALL_HINT}")
    return chromium, chromedriver


def _make_driver() -> Any:
    chromium, chromedriver = _resolve_browser_binaries()
    opts = Options()
    opts.binary_location = chromium
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--force-device-scale-factor=1")
    opts.add_argument("--window-size=1440,900")
    opts.add_argument(
        "--user-agent=Mozilla/5.0 (compatible; Google-Agent; "
        "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
    )
    service = Service(chromedriver)
    return webdriver.Chrome(service=service, options=opts)


def _start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    class QuietServer(socketserver.TCPServer):
        allow_reuse_address = True

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, directory=str(directory), **kwargs)

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

    srv = QuietServer(("127.0.0.1", 0), QuietHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, port


def _is_chrome_error_page(driver: Any) -> bool:
    cur = (driver.current_url or "").lower()
    if cur.startswith("chrome-error://"):
        return True
    try:
        body_txt = driver.execute_script("return (document.body && document.body.innerText) || '';") or ""
    except Exception:
        body_txt = ""
    markers = (
        "This site can’t be reached",
        "This site can't be reached",
        "This page is blocked",
        "Your connection is not private",
        "NET::ERR_",
        "ERR_NAME_NOT_RESOLVED",
        "ERR_INTERNET_DISCONNECTED",
        "ERR_CONNECTION_REFUSED",
        "ERR_PROXY_CONNECTION_FAILED",
    )
    return any(m in body_txt for m in markers) or (driver.title or "").strip() in ("127.0.0.1", "Privacy error")


def _inject_html_cdp(driver: Any, html_text: str) -> None:
    driver.get("about:blank")
    frame_id = driver.execute_cdp_cmd("Page.getFrameTree", {})["frameTree"]["frame"]["id"]
    driver.execute_cdp_cmd("Page.setDocumentContent", {"frameId": frame_id, "html": html_text})
    time.sleep(0.45)


def _load_target_in_driver(driver: Any, url: str, local_html: str | None = None, wait_s: float = 0.8) -> str:
    """Load URL in Chromium; transparently falls back to in-memory standalone fetch + CDP if blocked."""
    load_method = "chromium_direct"
    try:
        driver.get(url)
        time.sleep(wait_s)
    except Exception:
        load_method = "cdp_fallback"

    if local_html is not None:
        if load_method == "cdp_fallback" or _is_chrome_error_page(driver):
            _inject_html_cdp(driver, local_html)
            return "cdp_local_html"
        return load_method

    if load_method == "cdp_fallback" or _is_chrome_error_page(driver):
        import fetch_realworld  # noqa: E402

        _, final_url, raw_html = fetch_realworld.fetch_bytes(
            url,
            timeout=25,
            max_bytes=5_000_000,
            accept="text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
            retries=2,
        )
        standalone, _, _ = fetch_realworld.make_standalone_html(raw_html, final_url, timeout=20, strip_data_uris=False)
        _inject_html_cdp(driver, standalone)
        return "in_memory_standalone_cdp"
    return load_method


# Clean-room DOM probe: collects ONLY measured visual geometry, computed tokens, and motion parameters.
# Intentionally omits raw HTML, class names, text copy, and image URLs.
CLEANROOM_PROBE_JS = r"""
const isVis = (el) => {
  if (!el) return false;
  const st = getComputedStyle(el);
  if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity || '1') <= 0.02) return false;
  const r = el.getBoundingClientRect();
  return r.width > 1 && r.height > 1;
};

const pickStyle = (el) => {
  if (!el) return null;
  const st = getComputedStyle(el);
  return {
    fontFamily: st.fontFamily,
    fontSize: st.fontSize,
    fontWeight: st.fontWeight,
    lineHeight: st.lineHeight,
    letterSpacing: st.letterSpacing,
    textTransform: st.textTransform,
    color: st.color,
    backgroundColor: st.backgroundColor,
    borderRadius: st.borderRadius,
    borderColor: st.borderColor,
    boxShadow: st.boxShadow,
    paddingTop: st.paddingTop,
    paddingBottom: st.paddingBottom,
    paddingLeft: st.paddingLeft,
    paddingRight: st.paddingRight,
  };
};

const bodySt = getComputedStyle(document.body || document.documentElement);
const htmlSt = getComputedStyle(document.documentElement);

// 1. Viewport layout & section geometry (no text or class names copied)
const sectionEls = [];
const seen = new Set();
let candidates = Array.from(document.querySelectorAll('header, nav, main > section, main > article, main > div, body > section, footer'));
if (candidates.filter(el => isVis(el) && el.getBoundingClientRect().height >= 36).length < 2) {
  candidates = Array.from(document.querySelectorAll('header, nav, body > div, body > div > div, body > main, footer'));
}
for (const el of candidates) {
  if (!isVis(el)) continue;
  const r = el.getBoundingClientRect();
  if (r.height < 36 || r.width < 120) continue;
  // Skip tiny nested wrappers if an immediate parent is already captured with near-identical height
  if (el.parentElement && seen.has(el.parentElement)) {
    const pr = el.parentElement.getBoundingClientRect();
    if (Math.abs(pr.height - r.height) < 16 && Math.abs(pr.width - r.width) < 32) continue;
  }
  seen.add(el);
  const st = getComputedStyle(el);
  const gridCols = st.display.includes('grid')
    ? (st.gridTemplateColumns && st.gridTemplateColumns !== 'none' ? st.gridTemplateColumns.split(/\s+/).length : 1)
    : (st.display.includes('flex') && st.flexDirection.startsWith('row') ? Math.min(el.children.length, 6) : 1);
  // Count direct grid/flex card-like children inside section or its primary inner container
  let container = el;
  let maxGridCols = gridCols;
  let cardCount = 0;
  let containerMaxW = st.maxWidth;
  for (const child of el.querySelectorAll(':scope > div, :scope > ul, :scope > section')) {
    const cs = getComputedStyle(child);
    if (cs.maxWidth && cs.maxWidth !== 'none' && containerMaxW === 'none') containerMaxW = cs.maxWidth;
    if (cs.display.includes('grid') && cs.gridTemplateColumns && cs.gridTemplateColumns !== 'none') {
      const cols = cs.gridTemplateColumns.split(/\s+/).length;
      if (cols > maxGridCols) {
        maxGridCols = cols;
        cardCount = child.children.length;
      }
    } else if (cs.display.includes('flex') && cs.flexDirection.startsWith('row') && child.children.length >= 2) {
      if (child.children.length > cardCount) cardCount = child.children.length;
    }
  }
  sectionEls.push({
    role: el.tagName.toLowerCase(),
    y: Math.round(r.top + window.scrollY),
    width: Math.round(r.width),
    height: Math.round(r.height),
    display: st.display,
    columns: maxGridCols,
    cardCount: Math.min(cardCount, 24),
    maxWidth: containerMaxW,
    gap: st.gap || st.columnGap || 'normal',
    paddingTop: st.paddingTop,
    paddingBottom: st.paddingBottom,
    bg: st.backgroundColor,
    borderRadius: st.borderRadius,
  });
  if (sectionEls.length >= 16) break;
}

const headerEl = document.querySelector('header, nav');
const navLinks = Array.from(document.querySelectorAll('header a, nav a')).filter(isVis);
const h1El = Array.from(document.querySelectorAll('h1')).find(isVis);
const h2El = Array.from(document.querySelectorAll('h2')).find(isVis);
const h3El = Array.from(document.querySelectorAll('h3')).find(isVis);
const allPs = Array.from(document.querySelectorAll('main p, section p, article p, p')).filter(el => isVis(el) && (el.innerText || '').trim().length >= 40);
const pEl = allPs.find(el => parseInt(getComputedStyle(el).fontWeight || '400', 10) <= 500) || allPs[0] || null;
const ctaEl = Array.from(document.querySelectorAll('main a, main button, section a, section button, button, a.btn, a[class*="button"]')).find(el => {
  if (!isVis(el)) return false;
  const st = getComputedStyle(el);
  const bg = st.backgroundColor || '';
  return el.tagName === 'BUTTON' || (bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent');
});
const codeEl = Array.from(document.querySelectorAll('pre, code')).find(isVis);

// 2. Surface colors, borders, radii, shadows, transitions across visible elements
const bgColors = [];
const textColors = [];
const accentColors = [];
const borderColors = [];
const radii = [];
const shadows = [];
const transitions = [];
let hasBackdropBlur = false;

const sampleEls = Array.from(document.querySelectorAll('body, header, nav, main, section, article, aside, footer, div, a, button, input, h1, h2, p, li')).slice(0, 260);
for (const el of sampleEls) {
  if (!isVis(el)) continue;
  const st = getComputedStyle(el);
  if (st.backgroundColor && st.backgroundColor !== 'rgba(0, 0, 0, 0)' && st.backgroundColor !== 'transparent') {
    bgColors.push(st.backgroundColor);
    if (el.tagName === 'BUTTON' || (el.tagName === 'A' && parseFloat(st.paddingLeft || '0') >= 8)) {
      accentColors.push(st.backgroundColor);
    }
  }
  if (st.color) textColors.push(st.color);
  if (st.borderTopWidth && parseFloat(st.borderTopWidth) > 0 && st.borderTopColor) {
    borderColors.push(st.borderTopColor);
  }
  if (st.borderRadius && st.borderRadius !== '0px') radii.push(st.borderRadius);
  if (st.boxShadow && st.boxShadow !== 'none') shadows.push(st.boxShadow);
  if ((st.backdropFilter && st.backdropFilter !== 'none') || (st.webkitBackdropFilter && st.webkitBackdropFilter !== 'none')) {
    hasBackdropBlur = true;
  }
  const dur = st.transitionDuration || '0s';
  if (dur !== '0s' && dur !== '0ms') {
    transitions.push({
      property: st.transitionProperty || 'all',
      duration: dur,
      timing: st.transitionTimingFunction || 'ease',
    });
  }
}

// 3. CSS @keyframes and prefers-reduced-motion inspection (graceful on CORS sheets)
const keyframes = [];
let reducedMotionRule = false;
let corsBlockedSheets = 0;
let readableSheets = 0;

for (const sheet of Array.from(document.styleSheets || [])) {
  try {
    const rules = Array.from(sheet.cssRules || []);
    readableSheets += 1;
    for (const rule of rules) {
      if (rule.type === CSSRule.KEYFRAMES_RULE) {
        const props = new Set();
        for (const kf of Array.from(rule.cssRules || [])) {
          for (let i = 0; i < kf.style.length; i++) props.add(kf.style[i]);
        }
        keyframes.push({
          name: rule.name,
          properties: Array.from(props).slice(0, 6),
        });
      } else if (rule.type === CSSRule.MEDIA_RULE && /prefers-reduced-motion/i.test(rule.conditionText || '')) {
        reducedMotionRule = true;
      }
    }
  } catch (e) {
    corsBlockedSheets += 1;
  }
}

// Check active CSS animations on visible elements
const activeAnimations = [];
for (const el of sampleEls) {
  const st = getComputedStyle(el);
  if (st.animationName && st.animationName !== 'none') {
    activeAnimations.push({
      name: st.animationName,
      duration: st.animationDuration,
      timing: st.animationTimingFunction,
      iterationCount: st.animationIterationCount,
    });
  }
}

return {
  viewport: { width: window.innerWidth, height: window.innerHeight },
  scrollWidth: document.documentElement.scrollWidth,
  scrollHeight: document.documentElement.scrollHeight,
  horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth + 1,
  headerHeight: headerEl && isVis(headerEl) ? Math.round(headerEl.getBoundingClientRect().height) : 0,
  navLinkCount: navLinks.length,
  canvasBg: bodySt.backgroundColor !== 'rgba(0, 0, 0, 0)' ? bodySt.backgroundColor : htmlSt.backgroundColor,
  sections: sectionEls,
  typography: {
    display_h1: pickStyle(h1El),
    heading_h2: pickStyle(h2El),
    heading_h3: pickStyle(h3El),
    body: pickStyle(pEl) || pickStyle(document.body),
    nav_link: pickStyle(navLinks[0] || null),
    button_cta: pickStyle(ctaEl),
    mono_code: pickStyle(codeEl),
  },
  rawSamples: {
    bgColors,
    textColors,
    accentColors,
    borderColors,
    radii,
    shadows: shadows.slice(0, 20),
    hasBackdropBlur,
  },
  motion: {
    transitions: transitions.slice(0, 60),
    keyframes: keyframes.slice(0, 20),
    activeAnimations: activeAnimations.slice(0, 20),
    reducedMotionRule,
  },
  coverage: {
    readableSheets,
    corsBlockedSheets,
    hasCanvasOrWebGL: document.querySelectorAll('canvas').length > 0,
    hasSvgCount: document.querySelectorAll('svg').length,
  },
};
"""


def _probe_hover_delta(driver: Any) -> list[dict[str, Any]]:
    """Measure live :hover style transitions on primary CTA & nav link without copying source code."""
    deltas: list[dict[str, Any]] = []
    selectors = [
        ("button_cta", "main a, main button, section a, section button, button"),
        ("nav_link", "header a, nav a"),
    ]
    props_js = """
    const st = getComputedStyle(arguments[0]);
    return {
      bg: st.backgroundColor,
      color: st.color,
      transform: st.transform,
      boxShadow: st.boxShadow,
      borderColor: st.borderColor,
      opacity: st.opacity,
      textDecoration: st.textDecorationLine
    };
    """
    for role, sel in selectors:
        try:
            els = driver.find_elements(By.CSS_SELECTOR, sel)
            target = None
            for el in els[:12]:
                if el.is_displayed() and el.size.get("width", 0) > 16 and el.size.get("height", 0) > 12:
                    target = el
                    break
            if target is None:
                continue
            before = driver.execute_script(props_js, target)
            ActionChains(driver).move_to_element(target).perform()
            time.sleep(0.22)
            after = driver.execute_script(props_js, target)
            changed: dict[str, dict[str, str]] = {}
            for k in before:
                if before[k] != after[k]:
                    b_val = rgba_to_hex(before[k]) or str(before[k])
                    a_val = rgba_to_hex(after[k]) or str(after[k])
                    if b_val != a_val:
                        changed[k] = {"before": b_val, "hover": a_val}
            if changed:
                deltas.append({"role": role, "changes": changed})
        except Exception:
            continue
    return deltas


def _summarize_typography(raw_typo: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for role, st in raw_typo.items():
        if not st:
            continue
        fam_raw = str(st.get("fontFamily", ""))
        primary_fam = fam_raw.split(",")[0].strip().strip("'\"") if fam_raw else ""
        size_px = round(parse_px(st.get("fontSize")), 1)
        lh_px = round(parse_px(st.get("lineHeight")), 1)
        lh_ratio = round(lh_px / size_px, 2) if size_px > 0 and lh_px > 0 else 0.0
        ls_raw = str(st.get("letterSpacing", "normal"))
        ls_px = 0.0 if ls_raw == "normal" else round(parse_px(ls_raw), 2)
        out[role] = {
            "primary_family": primary_fam,
            "stack": fam_raw[:96],
            "size_px": size_px,
            "weight": str(st.get("fontWeight", "400")),
            "line_height_px": lh_px,
            "line_height_ratio": lh_ratio,
            "letter_spacing_px": ls_px,
            "color_hex": rgba_to_hex(str(st.get("color", ""))) or "",
            "bg_hex": rgba_to_hex(str(st.get("backgroundColor", ""))) or "",
            "border_radius": str(st.get("borderRadius", "0px")),
        }

    h1_px = out.get("display_h1", {}).get("size_px", 0.0)
    body_px = out.get("body", {}).get("size_px", 0.0)
    out["_scale_ratio_h1_to_body"] = round(h1_px / body_px, 2) if h1_px > 0 and body_px > 0 else 0.0
    return out


def _contrast_pair(fg_hex: str, bg_hex: str) -> dict[str, Any] | None:
    if not fg_hex or not bg_hex:
        return None
    fg = token_contrast.parse_color(fg_hex)
    bg = token_contrast.parse_color(bg_hex)
    if fg is None or bg is None:
        return None
    ratio = token_contrast.contrast_ratio(fg, bg)
    apca = token_contrast.apca_contrast(fg, bg)
    return {
        "fg": fg_hex,
        "bg": bg_hex,
        "wcag_ratio": round(ratio, 2),
        "aa_normal": ratio >= 4.5,
        "aa_large": ratio >= 3.0,
        "apca_lc": round(apca, 1),
    }


def _summarize_palette(desktop_probe: dict[str, Any], typo: dict[str, Any]) -> dict[str, Any]:
    raw = desktop_probe.get("rawSamples", {})
    canvas = rgba_to_hex(desktop_probe.get("canvasBg", "")) or "#ffffff"

    def _top_hex(vals: list[str], limit: int = 6, exclude: set[str] | None = None) -> list[str]:
        ex = exclude or set()
        counts = Counter(h for v in vals if (h := rgba_to_hex(v)) and h not in ex)
        return [c for c, _ in counts.most_common(limit)]

    surfaces = _top_hex(raw.get("bgColors", []), limit=5, exclude={canvas})
    inks = _top_hex(raw.get("textColors", []), limit=5)
    accents = _top_hex(raw.get("accentColors", []), limit=4, exclude={canvas})
    borders = _top_hex(raw.get("borderColors", []), limit=4)

    primary_ink = typo.get("body", {}).get("color_hex") or (inks[0] if inks else "#111111")
    muted_candidates = [c for c in inks if c != primary_ink]
    muted_ink = muted_candidates[0] if muted_candidates else primary_ink
    cta_bg = typo.get("button_cta", {}).get("bg_hex") or (accents[0] if accents else "")
    cta_fg = typo.get("button_cta", {}).get("color_hex") or ""

    contrast_checks = {}
    if c1 := _contrast_pair(primary_ink, canvas):
        contrast_checks["body_on_canvas"] = c1
    if muted_ink != primary_ink:
        if c2 := _contrast_pair(muted_ink, canvas):
            contrast_checks["muted_on_canvas"] = c2
    if cta_fg and cta_bg:
        if c3 := _contrast_pair(cta_fg, cta_bg):
            contrast_checks["cta_text_on_bg"] = c3

    return {
        "canvas_bg": canvas,
        "surfaces": surfaces,
        "primary_ink": primary_ink,
        "muted_ink": muted_ink,
        "accents": accents,
        "borders": borders,
        "contrast_checks": contrast_checks,
    }


def _summarize_motion(desktop_probe: dict[str, Any], hover_deltas: list[dict[str, Any]]) -> dict[str, Any]:
    mot = desktop_probe.get("motion", {})
    trans_counter: Counter[tuple[str, str, str]] = Counter()
    def _first_css_item(val: str) -> str:
        parts = re.split(r",\s*(?![^()]*\))", val.strip())
        return parts[0].strip() if parts else val.strip()

    for t in mot.get("transitions", []):
        prop = _first_css_item(str(t.get("property", "all")))
        dur = _first_css_item(str(t.get("duration", "0s")))
        timing = _first_css_item(str(t.get("timing", "ease")))
        trans_counter[(prop, dur, timing)] += 1

    top_transitions = [
        {"property": p, "duration": d, "timing": tm, "count": cnt}
        for (p, d, tm), cnt in trans_counter.most_common(8)
    ]

    seen_kf: set[str] = set()
    uniq_kf: list[dict[str, Any]] = []
    for kf in mot.get("keyframes", []):
        name = str(kf.get("name", ""))
        if name and name not in seen_kf:
            seen_kf.add(name)
            uniq_kf.append({"name": name, "properties": kf.get("properties", [])})

    return {
        "transitions": top_transitions,
        "keyframes": uniq_kf[:10],
        "active_animations": mot.get("activeAnimations", [])[:8],
        "hover_deltas": hover_deltas,
        "reduced_motion_rule": bool(mot.get("reducedMotionRule", False)),
    }


def run_cleanroom_study(
    target: str,
    *,
    out_dir: Path,
    is_file: bool = False,
    capture_screenshots: bool = True,
) -> dict[str, Any]:
    """Render target across 1440/768/390 viewports and write a clean-room design blueprint bundle."""
    out_dir.mkdir(parents=True, exist_ok=True)

    srv = None
    local_html: str | None = None
    if is_file:
        src_path = Path(target).resolve()
        if not src_path.is_file():
            raise FileNotFoundError(f"Local file not found: {src_path}")
        local_html = src_path.read_text(encoding="utf-8", errors="replace")
        srv, port = _start_static_server(src_path.parent)
        load_url = f"http://127.0.0.1:{port}/{src_path.name}"
        display_target = src_path.name
        domain = src_path.parent.name or "local"
    else:
        load_url = target if re.match(r"^https?://", target, re.IGNORECASE) else f"https://{target}"
        display_target = load_url
        domain = (urllib.parse.urlparse(load_url).hostname or "website").removeprefix("www.")

    driver = _make_driver()
    probes: dict[str, dict[str, Any]] = {}
    screenshots: dict[str, str] = {}
    hover_deltas: list[dict[str, Any]] = []
    load_method = "chromium_direct"

    try:
        driver.set_page_load_timeout(30)
        for vp_name, width, height in STUDY_VIEWPORTS:
            driver.set_window_size(width, height)
            if vp_name == "desktop":
                load_method = _load_target_in_driver(driver, load_url, local_html=local_html, wait_s=1.0)
            else:
                time.sleep(0.35)

            probe = driver.execute_script(CLEANROOM_PROBE_JS)
            probes[vp_name] = probe

            if vp_name == "desktop":
                hover_deltas = _probe_hover_delta(driver)
                # Move cursor away before taking clean screenshot
                try:
                    ActionChains(driver).move_by_offset(-200, -200).perform()
                except Exception:
                    pass

            if capture_screenshots:
                shot_name = f"{vp_name}_{width}.png"
                driver.save_screenshot(str(out_dir / shot_name))
                screenshots[vp_name] = shot_name
    finally:
        try:
            driver.quit()
        except Exception:
            pass
        if srv is not None:
            srv.shutdown()
            srv.server_close()

    desktop = probes["desktop"]
    typography = _summarize_typography(desktop.get("typography", {}))
    palette = _summarize_palette(desktop, typography)
    motion = _summarize_motion(desktop, hover_deltas)

    radii_counts = Counter(desktop.get("rawSamples", {}).get("radii", []))
    top_radii = [r for r, _ in radii_counts.most_common(6)]
    shadow_samples = list(dict.fromkeys(desktop.get("rawSamples", {}).get("shadows", [])))[:4]

    viewport_summary: dict[str, Any] = {}
    for vp_name, width, height in STUDY_VIEWPORTS:
        pr = probes[vp_name]
        secs = []
        for s in pr.get("sections", []):
            secs.append(
                {
                    "role": s["role"],
                    "y": s["y"],
                    "width": s["width"],
                    "height": s["height"],
                    "display": s["display"],
                    "columns": s["columns"],
                    "card_count": s["cardCount"],
                    "max_width": s["maxWidth"],
                    "gap": s["gap"],
                    "padding_y": f"{s['paddingTop']} / {s['paddingBottom']}",
                    "bg_hex": rgba_to_hex(s.get("bg", "")) or "transparent",
                    "border_radius": s.get("borderRadius", "0px"),
                }
            )
        viewport_summary[vp_name] = {
            "width": width,
            "height": height,
            "scroll_width": pr["scrollWidth"],
            "scroll_height": pr["scrollHeight"],
            "horizontal_overflow": pr["horizontalOverflow"],
            "header_height": pr["headerHeight"],
            "nav_link_count": pr["navLinkCount"],
            "section_count": len(secs),
            "sections": secs,
        }

    cov = desktop.get("coverage", {})
    unknowns: list[str] = [
        "Clean-room isolation: source HTML, CSS files, JS logic, logos, and brand copy were intentionally omitted.",
        "Scroll-triggered JS animations below the initial fold require manual review if desired.",
    ]
    if cov.get("corsBlockedSheets", 0) > 0:
        unknowns.append(
            f"{cov['corsBlockedSheets']} cross-origin stylesheet(s) blocked @keyframes introspection via CORS; computed transitions were still measured."
        )
    if cov.get("hasCanvasOrWebGL"):
        unknowns.append("Canvas/WebGL element detected; internal shaders/textures are outside clean-room scope.")

    spec: dict[str, Any] = {
        "version": VERSION,
        "mode": "clean-room-website",
        "load_method": load_method,
        "captured_date": dt.date.today().isoformat(),
        "target": display_target,
        "domain": domain,
        "cleanroom_policy": (
            "Measured visual geometry, computed typography/colors, motion parameters, and viewport screenshots only. "
            "No source HTML/CSS/JS or proprietary brand assets stored."
        ),
        "screenshots": screenshots,
        "viewports": viewport_summary,
        "typography": typography,
        "palette": palette,
        "surfaces": {
            "radii_ladder": top_radii,
            "shadows": shadow_samples,
            "has_backdrop_blur": bool(desktop.get("rawSamples", {}).get("hasBackdropBlur", False)),
        },
        "motion": motion,
        "coverage": cov,
        "unknowns": unknowns,
    }

    (out_dir / "cleanroom_spec.json").write_text(
        json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    blueprint_md = render_blueprint_md(spec)
    (out_dir / "DESIGN_BLUEPRINT.md").write_text(blueprint_md, encoding="utf-8")
    return spec


def render_blueprint_md(spec: dict[str, Any]) -> str:
    """Render an agent-ready, token-efficient Clean-Room Design & Motion Blueprint."""
    vp_d = spec["viewports"]["desktop"]
    vp_t = spec["viewports"]["tablet"]
    vp_m = spec["viewports"]["mobile"]
    typo = spec["typography"]
    pal = spec["palette"]
    surf = spec["surfaces"]
    mot = spec["motion"]

    lines = [
        f"# Clean-Room Design Blueprint — {spec['domain']}",
        "",
        f"> **Mode:** Clean-Room Website Study (`v{spec['version']}` · {spec['captured_date']})  ",
        f"> **Reference:** `{spec['target']}`  ",
        f"> **Isolation Rule:** Build 100% original semantic HTML/CSS/components from these measured specs. Never copy source code, logos, imagery, or brand copy.",
        "",
        "## 1. Responsive Viewport Summary",
        "",
        "| Viewport | Width × Scroll Height | Header | Nav Links | Sections | Overflow |",
        "|---|---:|---:|---:|---:|---|",
        f"| Desktop | `1440 × {vp_d['scroll_height']}px` | `{vp_d['header_height']}px` | {vp_d['nav_link_count']} | {vp_d['section_count']} | {'FAIL' if vp_d['horizontal_overflow'] else '0px'} |",
        f"| Tablet | `768 × {vp_t['scroll_height']}px` | `{vp_t['header_height']}px` | {vp_t['nav_link_count']} | {vp_t['section_count']} | {'FAIL' if vp_t['horizontal_overflow'] else '0px'} |",
        f"| Mobile | `390 × {vp_m['scroll_height']}px` | `{vp_m['header_height']}px` | {vp_m['nav_link_count']} | {vp_m['section_count']} | {'FAIL' if vp_m['horizontal_overflow'] else '0px'} |",
        "",
        "## 2. Desktop Section Cadence & Grid Geometry",
        "",
        "| # | Role | Height | Display / Cols | Cards | Max Width | Padding Y | Surface |",
        "|---:|---|---:|---|---:|---|---|---|",
    ]
    for idx, s in enumerate(vp_d["sections"][:10], 1):
        lines.append(
            f"| {idx} | `{s['role']}` | `{s['height']}px` | `{s['display']}` ({s['columns']}c) | "
            f"{s['card_count']} | `{s['max_width']}` | `{s['padding_y']}` | `{s['bg_hex']}` |"
        )
    if not vp_d["sections"]:
        lines.append("| - | *(no distinct landmark blocks measured)* | - | - | - | - | - | - |")

    lines.extend(
        [
            "",
            f"## 3. Computed Typography Scale (H1/Body Ratio: `{typo.get('_scale_ratio_h1_to_body', 0):.2f}x`)",
            "",
            "| Role | Primary Font | Size | Weight | Line Height | Tracking | Ink |",
            "|---|---|---:|---:|---:|---:|---|",
        ]
    )
    for role in ("display_h1", "heading_h2", "heading_h3", "body", "nav_link", "button_cta", "mono_code"):
        t = typo.get(role)
        if not t:
            continue
        lines.append(
            f"| `{role}` | `{t['primary_family'] or 'system'}` | `{t['size_px']}px` | `{t['weight']}` | "
            f"`{t['line_height_px']}px` ({t['line_height_ratio']}x) | `{t['letter_spacing_px']}px` | `{t['color_hex']}` |"
        )

    lines.extend(
        [
            "",
            "## 4. Color Roles, Contrast & Surface Ladder",
            "",
            f"- **Canvas:** `{pal['canvas_bg']}` · **Surfaces:** {', '.join(f'`{c}`' for c in pal['surfaces']) or '(same as canvas)'}",
            f"- **Ink:** Primary `{pal['primary_ink']}` · Muted `{pal['muted_ink']}` · **Accents:** {', '.join(f'`{c}`' for c in pal['accents']) or '(none)'}",
            f"- **Borders:** {', '.join(f'`{c}`' for c in pal['borders']) or '(none)'}",
            f"- **Border Radii Ladder:** {', '.join(f'`{r}`' for r in surf['radii_ladder']) or '`0px` (sharp)'} · **Backdrop Blur:** `{surf['has_backdrop_blur']}`",
        ]
    )
    for ck_name, ck in pal.get("contrast_checks", {}).items():
        status = "PASS AA" if ck["aa_normal"] else ("LARGE ONLY" if ck["aa_large"] else "FAIL AA")
        lines.append(
            f"- **Contrast (`{ck_name}`):** `{ck['fg']}` on `{ck['bg']}` -> `{ck['wcag_ratio']}:1` ({status}, APCA `Lc {ck['apca_lc']}`)"
        )

    lines.extend(["", "## 5. Motion, Transitions & Hover Interactions", ""])
    if mot["transitions"]:
        t_items = ", ".join(f"`{t['property']} {t['duration']} {t['timing']}`" for t in mot["transitions"][:6])
        lines.append(f"- **Transitions:** {t_items}")
    else:
        lines.append("- **Transitions:** None detected (static or instant state changes)")
    if mot["keyframes"]:
        kf_items = ", ".join(
            f"`{k['name']}` ({'/'.join(k['properties'][:3])})" for k in mot["keyframes"][:6]
        )
        lines.append(f"- **Keyframes:** {kf_items}")
    if mot["hover_deltas"]:
        for hd in mot["hover_deltas"]:
            ch = ", ".join(f"{k}: `{v['before']}` -> `{v['hover']}`" for k, v in hd["changes"].items())
            lines.append(f"- **Live Hover (`{hd['role']}`):** {ch}")
    lines.append(f"- **`prefers-reduced-motion` guard:** `{'present' if mot['reduced_motion_rule'] else 'missing (add in rebuild!)'}`")

    lines.extend(["", "## 6. Coverage, Unknowns & Clean-Room Rebuild Gate", ""])
    for u in spec.get("unknowns", []):
        lines.append(f"- {u}")
    lines.extend(
        [
            "- **Verification command after building your original version:**",
            "  ```bash",
            "  python3 scripts/slop_lint.py <your_site>/index.html --min-score 85 --check-contrast",
            "  python3 scripts/cleanroom_study.py --compare <your_site>/index.html --against <this_dir>/cleanroom_spec.json",
            "  ```",
            "",
        ]
    )
    return "\n".join(lines)


def compare_build_against_spec(build_file: Path, spec_path: Path) -> dict[str, Any]:
    """Stage 3 (Check -> Refine): compare a rebuilt HTML page against a cleanroom_spec.json."""
    ref_spec = json.loads(spec_path.read_text(encoding="utf-8"))
    import tempfile

    with tempfile.TemporaryDirectory(prefix="cleanroom_cmp_") as tmp:
        actual_spec = run_cleanroom_study(
            str(build_file),
            out_dir=Path(tmp),
            is_file=True,
            capture_screenshots=False,
        )

    # Also run deterministic slop_lint on the rebuilt file
    doc = slop_lint.Doc(build_file, build_file.name, skip_code=True, mode="auto")
    findings, _ = slop_lint.analyze_doc(doc, lang_setting="auto", check_contrast=True)
    lint_score, lint_grade, _ = slop_lint.score(findings)
    critical = any(f.severity == "critical" for f in findings)

    checks: list[dict[str, Any]] = []

    def _add(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": passed, "detail": detail})

    # 1. Zero horizontal overflow across 1440 / 768 / 390
    overflow_vps = [
        vp for vp, data in actual_spec["viewports"].items() if data.get("horizontal_overflow")
    ]
    _add(
        "responsive.no_overflow",
        len(overflow_vps) == 0,
        "0 horizontal overflow across 1440/768/390"
        if not overflow_vps
        else f"Horizontal overflow on: {', '.join(overflow_vps)}",
    )

    # 2. Body font size parity (within +-3px)
    ref_body = float(ref_spec.get("typography", {}).get("body", {}).get("size_px", 16.0))
    act_body = float(actual_spec.get("typography", {}).get("body", {}).get("size_px", 16.0))
    _add(
        "typography.body_size",
        abs(act_body - ref_body) <= 3.0,
        f"Build {act_body:.1f}px vs ref {ref_body:.1f}px (tol ±3px)",
    )

    # 3. H1/body hierarchy ratio parity (within +-0.9x)
    ref_ratio = float(ref_spec.get("typography", {}).get("_scale_ratio_h1_to_body", 0.0))
    act_ratio = float(actual_spec.get("typography", {}).get("_scale_ratio_h1_to_body", 0.0))
    if ref_ratio > 0:
        _add(
            "typography.scale_ratio",
            abs(act_ratio - ref_ratio) <= 0.9,
            f"H1/body ratio {act_ratio:.2f}x vs ref {ref_ratio:.2f}x (tol ±0.9x)",
        )

    # 4. Section cadence parity
    ref_secs = int(ref_spec["viewports"]["desktop"]["section_count"])
    act_secs = int(actual_spec["viewports"]["desktop"]["section_count"])
    _add(
        "layout.section_cadence",
        act_secs >= max(2, ref_secs - 3) and act_secs <= ref_secs + 4,
        f"Desktop sections: {act_secs} vs ref {ref_secs}",
    )

    # 5. Contrast WCAG AA on body/canvas
    body_ck = actual_spec.get("palette", {}).get("contrast_checks", {}).get("body_on_canvas")
    if body_ck:
        _add(
            "palette.wcag_aa_body",
            bool(body_ck["aa_normal"]),
            f"Body on canvas {body_ck['wcag_ratio']}:1 ({body_ck['fg']} on {body_ck['bg']})",
        )

    # 6. Motion parity if reference uses transitions/animations
    ref_has_motion = bool(ref_spec.get("motion", {}).get("transitions") or ref_spec.get("motion", {}).get("keyframes"))
    act_has_motion = bool(actual_spec.get("motion", {}).get("transitions") or actual_spec.get("motion", {}).get("keyframes"))
    if ref_has_motion:
        _add(
            "motion.transitions_present",
            act_has_motion,
            "CSS transitions/animations present" if act_has_motion else "Reference uses transitions/motion, but build has none",
        )

    # 7. Anti-slop cleanliness gate (>= 85, 0 critical)
    _add(
        "quality.anti_slop_gate",
        lint_score >= 85.0 and not critical,
        f"slop_lint {lint_score:.1f}/100 ({lint_grade}), {len(findings)} findings",
    )

    passed_n = sum(1 for c in checks if c["passed"])
    parity_pct = round((passed_n / len(checks)) * 100.0, 1) if checks else 100.0
    return {
        "version": VERSION,
        "build": str(build_file),
        "reference_spec": str(spec_path),
        "passed": all(c["passed"] for c in checks),
        "parity_score": parity_pct,
        "checks": checks,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cleanroom_study",
        description="Clean-Room Website Design & Motion Blueprint Extractor (Study -> Build -> Check).",
    )
    parser.add_argument("target", nargs="?", default="", help="Target website URL to study in clean-room mode.")
    parser.add_argument("--file", default="", help="Study a local HTML file instead of a remote URL.")
    parser.add_argument("--out", default="", help="Output directory for cleanroom_spec.json, DESIGN_BLUEPRINT.md, and screenshots.")
    parser.add_argument("--no-screenshots", action="store_true", help="Skip saving 1440/768/390 viewport PNG screenshots.")
    parser.add_argument("--compare", default="", help="Check mode: local rebuilt HTML file to evaluate against --against spec.")
    parser.add_argument("--against", default="", help="Path to cleanroom_spec.json for --compare mode.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output to stdout.")
    parser.add_argument("--version", action="version", version=f"cleanroom_study {VERSION}")
    args = parser.parse_args(argv)

    try:
        if args.compare:
            if not args.against:
                print("Error: --compare requires --against <cleanroom_spec.json>.", file=sys.stderr)
                return 2
            report = compare_build_against_spec(Path(args.compare), Path(args.against))
            if args.json:
                print(json.dumps(report, indent=2, ensure_ascii=False))
            else:
                verdict = "PASS" if report["passed"] else "NEEDS REFINEMENT"
                print(f"cleanroom_study {VERSION} [CHECK: {verdict}] — Parity {report['parity_score']:.1f}%")
                for ck in report["checks"]:
                    mark = "✓" if ck["passed"] else "✗"
                    print(f"  [{mark}] {ck['check']:26s} {ck['detail']}")
            return 0 if report["passed"] else 1

        is_file = bool(args.file)
        raw_target = args.file or args.target
        if not raw_target:
            parser.print_help()
            return 2

        slug = slugify_target(raw_target)
        out_dir = Path(args.out) if args.out else Path("references/cleanroom") / slug
        spec = run_cleanroom_study(
            raw_target,
            out_dir=out_dir,
            is_file=is_file,
            capture_screenshots=not args.no_screenshots,
        )
        if args.json:
            print(json.dumps({"out_dir": str(out_dir), "spec": spec}, indent=2, ensure_ascii=False))
        else:
            vp_d = spec["viewports"]["desktop"]
            typo = spec["typography"]
            mot = spec["motion"]
            print(
                f"cleanroom_study {VERSION} [READY] -> {out_dir}\n"
                f"  Domain     : {spec['domain']}\n"
                f"  Sections   : desktop={vp_d['section_count']}, tablet={spec['viewports']['tablet']['section_count']}, mobile={spec['viewports']['mobile']['section_count']}\n"
                f"  Typography : H1={typo.get('display_h1', {}).get('size_px', '-')}px / Body={typo.get('body', {}).get('size_px', '-')}px "
                f"(ratio {typo.get('_scale_ratio_h1_to_body', 0):.2f}x, font={typo.get('body', {}).get('primary_family', '-')})\n"
                f"  Motion     : {len(mot['transitions'])} transition pattern(s), {len(mot['keyframes'])} @keyframes, {len(mot['hover_deltas'])} live hover delta(s)\n"
                f"  Outputs    : {out_dir / 'DESIGN_BLUEPRINT.md'} | {out_dir / 'cleanroom_spec.json'}"
            )
        return 0
    except CleanRoomDependencyError as exc:
        print(str(exc), file=sys.stderr)
        return MISSING_DEPENDENCY_EXIT_CODE


if __name__ == "__main__":
    raise SystemExit(main())
