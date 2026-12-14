#!/usr/bin/env python3
"""Fetch, inline CSS, rewrite asset URLs, and sanitize real-world HTML snapshots into tests/corpus_realworld/.

Produces self-contained, standalone HTML snapshots that render cleanly when opened
locally in a browser (`file://`) and expose all real CSS rules to `slop_lint.py`:
- clean/: genuine human-crafted OSS, documentation, editorial & Indonesian tech/reference sites
- slop/ : genuine AI-generated websites (Vercel v0 SSR deployments & AI-built landing pages)

For each site:
1. Downloads the complete, non-truncated HTML document (up to 5 MB), with optional
   Selenium/Chromium fallback for client-rendered SPAs (`--browser`).
2. Fetches and inlines all external `<link rel="stylesheet">` CSS (including 1-level `@import`
   and rewriting relative `url(...)` inside CSS to absolute URLs).
3. Rewrites relative asset URLs (`src`, `srcset`, `poster`, icon `href`) to absolute URLs.
4. Removes runtime `<script>` tags (preserving `application/ld+json`) so SPA hydration
   scripts do not crash or blank out the page when opened locally.
5. Validates complete HTML (`<!doctype html>`/`<html>`, closing `</html>`, `>= 80` visible words)
   and runs `slop_lint.py` to record scores, grades, and triggered rules.

Usage:
    python3 scripts/fetch_realworld.py --dry-run
    python3 scripts/fetch_realworld.py --workers 4
    python3 scripts/fetch_realworld.py --url https://example.com --label clean
    python3 scripts/fetch_realworld.py --only-missing --workers 4
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime as dt
import hashlib
import json
import re
import ssl
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

try:
    from bs4 import BeautifulSoup
except ImportError:  # pragma: no cover - optional dependency guard
    BeautifulSoup = None  # type: ignore[assignment]

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import slop_lint  # noqa: E402

VERSION = "3.0.3"
SIZE_WARNING_BYTES = 750_000
USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)

DEFAULT_MANIFEST: list[dict[str, str]] = [
    # --- English Clean (14) ---
    {"slug": "en_postgresql", "lang": "en", "label": "clean", "url": "https://www.postgresql.org/", "origin": "Human-crafted OSS"},
    {"slug": "en_python", "lang": "en", "label": "clean", "url": "https://www.python.org/", "origin": "Human-crafted OSS"},
    {"slug": "en_go", "lang": "en", "label": "clean", "url": "https://go.dev/", "origin": "Human-crafted OSS"},
    {"slug": "en_rust", "lang": "en", "label": "clean", "url": "https://www.rust-lang.org/", "origin": "Human-crafted OSS"},
    {"slug": "en_zig", "lang": "en", "label": "clean", "url": "https://ziglang.org/", "origin": "Human-crafted OSS"},
    {"slug": "en_htmx", "lang": "en", "label": "clean", "url": "https://htmx.org/", "origin": "Human-crafted OSS"},
    {"slug": "en_buttondown", "lang": "en", "label": "clean", "url": "https://buttondown.com/", "origin": "Human-crafted indie SaaS"},
    {"slug": "en_plausible", "lang": "en", "label": "clean", "url": "https://plausible.io/", "origin": "Human-crafted OSS SaaS"},
    {"slug": "en_kernel", "lang": "en", "label": "clean", "url": "https://www.kernel.org/", "origin": "Human-crafted OSS"},
    {"slug": "en_debian", "lang": "en", "label": "clean", "url": "https://www.debian.org/", "origin": "Human-crafted OSS"},
    {"slug": "en_archlinux", "lang": "en", "label": "clean", "url": "https://archlinux.org/", "origin": "Human-crafted OSS"},
    {"slug": "en_nginx", "lang": "en", "label": "clean", "url": "https://nginx.org/", "origin": "Human-crafted OSS"},
    {"slug": "en_curl", "lang": "en", "label": "clean", "url": "https://curl.se/", "origin": "Human-crafted OSS"},
    {"slug": "en_jvns", "lang": "en", "label": "clean", "url": "https://jvns.ca/", "origin": "Human-crafted technical blog"},
    # --- Indonesian Clean (4) ---
    {"slug": "id_petanikode", "lang": "id", "label": "clean", "url": "https://www.petanikode.com/", "origin": "Human-crafted ID dev portal"},
    {"slug": "id_pandi", "lang": "id", "label": "clean", "url": "https://pandi.id/", "origin": "Human-crafted ID registry"},
    {"slug": "id_bmkg", "lang": "id", "label": "clean", "url": "https://www.bmkg.go.id/", "origin": "Human-crafted ID agency"},
    {"slug": "id_ugm", "lang": "id", "label": "clean", "url": "https://ugm.ac.id/", "origin": "Human-crafted ID university"},
    # --- English Genuine AI-Generated Sites (10) ---
    {"slug": "en_v0_cuterabbit", "lang": "en", "label": "slop", "url": "https://cuterabbit.vercel.app/", "origin": "Vercel v0 (AI-generated)"},
    {"slug": "en_v0_wheat", "lang": "en", "label": "slop", "url": "https://v0-modern-landing-page-design-eight-wheat.vercel.app/", "origin": "Vercel v0 (AI-generated)"},
    {"slug": "en_v0_gunx", "lang": "en", "label": "slop", "url": "https://gunx.vercel.app/", "origin": "Vercel v0 (AI-generated)"},
    {"slug": "en_v0_fawn", "lang": "en", "label": "slop", "url": "https://v0-modern-landing-page-design-eta-fawn.vercel.app/", "origin": "Vercel v0 (AI-generated)"},
    {"slug": "en_v0_saas_nine", "lang": "en", "label": "slop", "url": "https://saa-s-landing-page-nine.vercel.app/", "origin": "Vercel v0 (AI-generated)"},
    {"slug": "en_v0_pointer_ai", "lang": "en", "label": "slop", "url": "https://v0-pointer-ai-landing-page-seven-lyart-49.vercel.app/", "origin": "Vercel v0 (AI-generated)"},
    {"slug": "en_v0_legal_ai", "lang": "en", "label": "slop", "url": "https://v0-legal-ai-sooty.vercel.app/", "origin": "Vercel v0 (AI-generated)"},
    {"slug": "en_v0_mazharul", "lang": "en", "label": "slop", "url": "https://v0-mazharul.vercel.app/", "origin": "Vercel v0 (AI-generated)"},
    {"slug": "en_v0_templates", "lang": "en", "label": "slop", "url": "https://v0-premium-templates.vercel.app/", "origin": "Vercel v0 (AI-generated)"},
    {"slug": "en_ai_kronx", "lang": "en", "label": "slop", "url": "https://kronx.netlify.app/services", "origin": "AI-generated Netlify landing"},
    # --- Indonesian Genuine AI-Generated Sites (8) ---
    {"slug": "id_v0_energi_ai", "lang": "id", "label": "slop", "url": "https://v0-ai-untuk-pemanasan-global.vercel.app/", "origin": "Vercel v0 (AI-generated ID)"},
    {"slug": "id_v0_ai_learning", "lang": "id", "label": "slop", "url": "https://v0-ai-learning-app-one.vercel.app/", "origin": "Vercel v0 (AI-generated ID)"},
    {"slug": "id_v0_legalix_pro", "lang": "id", "label": "slop", "url": "https://v0-legalix-pro-platform-km.vercel.app/", "origin": "Vercel v0 (AI-generated ID)"},
    {"slug": "id_v0_aska_portfolio", "lang": "id", "label": "slop", "url": "https://website-portofolio-aska-salsabila.vercel.app/", "origin": "Vercel v0 (AI-generated ID)"},
    {"slug": "id_v0_rumah_labuh", "lang": "id", "label": "slop", "url": "https://v0-labuh-booking-design.vercel.app/", "origin": "Vercel v0 (AI-generated ID)"},
    {"slug": "id_v0_global_trustech", "lang": "id", "label": "slop", "url": "https://v0-global-trustech-website.vercel.app/", "origin": "Vercel v0 (AI-generated ID)"},
    {"slug": "id_v0_forklift_rental", "lang": "id", "label": "slop", "url": "https://v0-forklift-company-website.vercel.app/", "origin": "Vercel v0 (AI-generated ID)"},
    {"slug": "id_v0_jaya_motor", "lang": "id", "label": "slop", "url": "https://v0-jaya-motor-website.vercel.app/", "origin": "Vercel v0 (AI-generated ID)"},
]

# Backward-compatible module attribute
MANIFEST: list[dict[str, str]] = [dict(item) for item in DEFAULT_MANIFEST]

CSS_URL_RE = re.compile(r"url\(\s*(['\"]?)([^)'\"\s]+)\1\s*\)", re.IGNORECASE)
CSS_DATA_URI_RE = re.compile(r"url\(\s*(['\"]?)(data:[^)'\"\s]+)\1\s*\)", re.IGNORECASE)
CSS_IMPORT_RE = re.compile(
    r"@import\s+(?:url\(\s*['\"]?([^)'\"\s]+)['\"]?\s*\)|['\"]([^'\"]+)['\"])\s*;",
    re.IGNORECASE,
)
HTML_LANG_RE = re.compile(r"<html\b[^>]*\blang\s*=\s*['\"]?([a-zA-Z]{2,3})(?:-[a-zA-Z0-9]+)?", re.IGNORECASE)


def _make_soup(raw_html: str) -> Any:
    """Create BeautifulSoup using lxml when available, falling back to stdlib html.parser."""
    if BeautifulSoup is None:
        raise RuntimeError(
            "fetch_realworld requires beautifulsoup4 (`pip install beautifulsoup4`)."
        )
    for parser in ("lxml", "html.parser"):
        try:
            return BeautifulSoup(raw_html, parser)
        except Exception:
            continue
    return BeautifulSoup(raw_html, "html.parser")


def normalize_url(url: str) -> str:
    """Normalize a user-provided URL (auto-adding https:// if scheme is missing)."""
    cleaned = url.strip()
    if not cleaned:
        return ""
    if not re.match(r"^https?://", cleaned, re.IGNORECASE):
        cleaned = "https://" + cleaned
    return cleaned


def detect_html_lang(html: str) -> str:
    """Detect whether an HTML document is Indonesian ('id') or English ('en')."""
    match = HTML_LANG_RE.search(html[:4096])
    if match:
        code = match.group(1).lower()
        if code in ("id", "in", "ind"):
            return "id"
        if code == "en":
            return "en"
    # Heuristic fallback on visible text sample
    sample = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html[:20000], flags=re.IGNORECASE | re.DOTALL)
    sample = re.sub(r"<[^>]+>", " ", sample).lower()
    id_markers = ("beranda", "tentang kami", "hubungi kami", "selengkapnya", "layanan", "masuk", "daftar")
    hits = sum(1 for m in id_markers if m in sample)
    return "id" if hits >= 2 else "en"


def suggest_slug(url: str, lang: str = "en", existing_slugs: set[str] | None = None) -> str:
    """Generate a deterministic, filesystem-safe corpus slug from a URL."""
    norm = normalize_url(url)
    parsed = urllib.parse.urlparse(norm)
    host = (parsed.hostname or "site").lower()
    host = re.sub(r"^www\.", "", host)
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 3 and parts[-2] in ("vercel", "netlify", "github", "pages", "co", "ac", "go", "or"):
        stem = parts[0]
        if parts[-2] == "vercel":
            stem = f"v0_{stem}" if not stem.startswith("v0") else stem
    elif len(parts) >= 2:
        stem = parts[0]
    else:
        stem = host

    path_bits = [b for b in parsed.path.strip("/").split("/") if b]
    if path_bits and len(stem) < 16:
        stem = f"{stem}_{path_bits[0]}"

    stem = re.sub(r"[^a-z0-9]+", "_", stem.lower()).strip("_")[:28] or "site"
    prefix = "id" if lang == "id" else "en"
    base = f"{prefix}_{stem}"
    if not existing_slugs or base not in existing_slugs:
        return base
    idx = 2
    while f"{base}_{idx}" in existing_slugs:
        idx += 1
    return f"{base}_{idx}"


def load_manifest(out_dir: Path) -> list[dict[str, str]]:
    """Load corpus manifest from `<out_dir>/manifest.json`, falling back to DEFAULT_MANIFEST."""
    manifest_path = out_dir / "manifest.json"
    if manifest_path.is_file():
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("sites"), list):
                return [dict(item) for item in data["sites"] if isinstance(item, dict)]
            if isinstance(data, list):
                return [dict(item) for item in data if isinstance(item, dict)]
        except Exception:
            pass
    return [dict(item) for item in DEFAULT_MANIFEST]


def save_manifest(out_dir: Path, entries: list[dict[str, str]]) -> Path:
    """Persist corpus manifest to `<out_dir>/manifest.json`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"
    payload = {
        "version": VERSION,
        "updated_date": dt.date.today().isoformat(),
        "total_entries": len(entries),
        "sites": entries,
    }
    manifest_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest_path


def load_eval_log(out_dir: Path) -> dict[str, Any]:
    """Load existing EVAL_LOG.json if present."""
    log_path = out_dir / "EVAL_LOG.json"
    if log_path.is_file():
        try:
            data = json.loads(log_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {"version": VERSION, "captured_date": dt.date.today().isoformat(), "total_captured": 0, "failed": [], "sites": []}


def find_duplicate(out_dir: Path, url: str = "", sha256: str = "") -> dict[str, Any] | None:
    """Check if a URL or content sha256 already exists in EVAL_LOG.json or manifest.json."""
    norm_target = normalize_url(url).rstrip("/").lower() if url else ""
    eval_log = load_eval_log(out_dir)
    for rec in eval_log.get("sites", []):
        if sha256 and rec.get("sha256") == sha256:
            return {"reason": "sha256", "existing": rec}
        rec_url = normalize_url(str(rec.get("url", ""))).rstrip("/").lower()
        if norm_target and rec_url == norm_target:
            return {"reason": "url", "existing": rec}
    if norm_target:
        for item in load_manifest(out_dir):
            item_url = normalize_url(str(item.get("url", ""))).rstrip("/").lower()
            if item_url == norm_target:
                return {"reason": "manifest_url", "existing": item}
    return None


def fetch_bytes(url: str, timeout: int = 25, max_bytes: int = 5_000_000, accept: str = "*/*", retries: int = 2) -> tuple[int, str, str]:
    """Fetch URL with retry and return (status, final_url, decoded_text)."""
    ctx = ssl.create_default_context()
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": accept,
                    "Accept-Language": "en-US,en;q=0.8,id;q=0.7",
                },
            )
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                status = getattr(resp, "status", 200)
                final_url = resp.geturl() or url
                raw = resp.read(max_bytes)
                text = raw.decode("utf-8", errors="replace")
                return status, final_url, text
        except Exception as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(0.8)
    raise last_exc or RuntimeError(f"Failed to fetch {url}")


def fetch_html_browser(url: str, timeout: int = 25) -> tuple[int, str, str]:
    """Optional headless Chromium capture via Selenium for client-rendered SPAs."""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
    except ImportError as exc:
        raise RuntimeError(
            "Browser fallback requires `selenium` + Chromium (`pip install 'anti-slop-web[browser]'`)."
        ) from exc

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1440,900")
    opts.add_argument(f"--user-agent={USER_AGENT}")

    driver = None
    try:
        driver = webdriver.Chrome(options=opts)
        driver.set_page_load_timeout(timeout)
        driver.get(url)
        time.sleep(2.0)
        final_url = driver.current_url or url
        html = driver.page_source or ""
        return 200, final_url, html
    finally:
        if driver is not None:
            try:
                driver.quit()
            except Exception:
                pass


def strip_large_data_uris(css_text: str, max_len: int = 8192) -> tuple[str, int]:
    """Replace oversized base64 data: URIs inside CSS to keep repo snapshots lean."""
    stripped_count = 0

    def _repl(match: re.Match[str]) -> str:
        nonlocal stripped_count
        data_val = match.group(2)
        if len(data_val) > max_len:
            stripped_count += 1
            return "url(/* stripped-large-data-uri */)"
        return match.group(0)

    return CSS_DATA_URI_RE.sub(_repl, css_text), stripped_count


def rewrite_css_urls(css_text: str, css_url: str) -> str:
    def _repl(match: re.Match[str]) -> str:
        quote = match.group(1) or ""
        target = match.group(2).strip()
        if not target or target.startswith(("data:", "http://", "https://", "#", "blob:")):
            return match.group(0)
        abs_url = urllib.parse.urljoin(css_url, target)
        return f"url({quote}{abs_url}{quote})"

    return CSS_URL_RE.sub(_repl, css_text)


def inline_css_imports(css_text: str, css_url: str, timeout: int = 15, depth: int = 1) -> str:
    if depth <= 0:
        return css_text

    def _repl(match: re.Match[str]) -> str:
        imp = (match.group(1) or match.group(2) or "").strip()
        if not imp or imp.startswith("data:"):
            return match.group(0)
        abs_imp = urllib.parse.urljoin(css_url, imp)
        try:
            _, resolved_url, sub_css = fetch_bytes(
                abs_imp, timeout=timeout, max_bytes=1_500_000, accept="text/css,*/*;q=0.1", retries=1
            )
            sub_css = rewrite_css_urls(sub_css, resolved_url)
            return f"/* inlined @import {resolved_url} */\n{sub_css}\n"
        except Exception:
            return f"@import url('{abs_imp}');"

    return CSS_IMPORT_RE.sub(_repl, css_text)


def rewrite_srcset(srcset_val: str, base_url: str) -> str:
    parts = []
    for entry in srcset_val.split(","):
        entry = entry.strip()
        if not entry:
            continue
        tokens = entry.split()
        url_part = tokens[0]
        if not url_part.startswith(("data:", "http://", "https://", "blob:")):
            tokens[0] = urllib.parse.urljoin(base_url, url_part)
        parts.append(" ".join(tokens))
    return ", ".join(parts)


def make_standalone_html(
    raw_html: str,
    page_url: str,
    timeout: int = 20,
    strip_data_uris: bool = False,
) -> tuple[str, int, int]:
    """Inline external stylesheets, absolutize asset URLs, and strip runtime scripts.

    Returns (standalone_html, inlined_sheet_count, total_css_bytes).
    """
    soup = _make_soup(raw_html)

    # 1. Strip runtime <script> tags (keep JSON-LD structured data) so local file:// never crashes hydration
    for script in list(soup.find_all("script")):
        stype = (script.get("type") or "").strip().lower()
        if stype == "application/ld+json":
            continue
        script.decompose()

    # Remove script preload/modulepreload hints and noscript trackers
    for link in list(soup.find_all("link")):
        rels = [r.lower() for r in (link.get("rel") or [])]
        as_attr = (link.get("as") or "").lower()
        if "modulepreload" in rels or ("preload" in rels and as_attr == "script"):
            link.decompose()

    for ns in list(soup.find_all("noscript")):
        txt = str(ns).lower()
        if any(k in txt for k in ("googletagmanager", "facebook.com/tr", "doubleclick", "clarity.ms")):
            ns.decompose()

    # 2. Inline all external stylesheets (<link rel="stylesheet" href="...">)
    inlined_count = 0
    for link in list(soup.find_all("link")):
        rels = [r.lower() for r in (link.get("rel") or [])]
        href = (link.get("href") or "").strip()
        if not href:
            continue
        if "stylesheet" in rels:
            abs_css_url = urllib.parse.urljoin(page_url, href)
            try:
                _, resolved_css_url, css_text = fetch_bytes(
                    abs_css_url, timeout=timeout, max_bytes=2_000_000, accept="text/css,*/*;q=0.1", retries=1
                )
                css_text = inline_css_imports(css_text, resolved_css_url, timeout=timeout, depth=1)
                css_text = rewrite_css_urls(css_text, resolved_css_url)
                if strip_data_uris:
                    css_text, _ = strip_large_data_uris(css_text)
                # Prevent accidental </style> breakout
                css_text = css_text.replace("</style", "<\\/style")
                style_tag = soup.new_tag("style")
                style_tag["data-inlined-from"] = resolved_css_url
                if link.get("media"):
                    style_tag["media"] = link["media"]
                style_tag.string = css_text
                link.replace_with(style_tag)
                inlined_count += 1
            except Exception:
                # Fallback: at least absolutize href so online viewing still works
                link["href"] = abs_css_url
        elif any(r in rels for r in ("icon", "shortcut", "apple-touch-icon", "manifest", "preload")):
            if not href.startswith(("data:", "http://", "https://", "#")):
                link["href"] = urllib.parse.urljoin(page_url, href)

    # 3. Rewrite relative url(...) inside existing inline <style> blocks
    total_css_bytes = 0
    for style in soup.find_all("style"):
        if style.string:
            css_val = str(style.string)
            if not style.get("data-inlined-from"):
                css_val = rewrite_css_urls(css_val, page_url)
            if strip_data_uris:
                css_val, _ = strip_large_data_uris(css_val)
            style.string = css_val
            total_css_bytes += len(css_val.encode("utf-8"))

    # 4. Absolutize asset URLs (images, media, inline style backgrounds) while keeping #anchors intact
    for tag in soup.find_all(True):
        if tag.name in ("img", "source", "video", "audio", "iframe"):
            for attr in ("src", "poster", "data-src"):
                val = tag.get(attr)
                if isinstance(val, str) and val.strip() and not val.strip().startswith(("data:", "http://", "https://", "blob:", "#")):
                    tag[attr] = urllib.parse.urljoin(page_url, val.strip())
            srcset = tag.get("srcset")
            if isinstance(srcset, str) and srcset.strip():
                tag["srcset"] = rewrite_srcset(srcset, page_url)
        style_attr = tag.get("style")
        if isinstance(style_attr, str) and "url(" in style_attr.lower():
            tag["style"] = rewrite_css_urls(style_attr, page_url)

    out_html = str(soup)
    if not out_html.lstrip().lower().startswith("<!doctype"):
        out_html = "<!DOCTYPE html>\n" + out_html
    return out_html, inlined_count, total_css_bytes


def count_visible_words(html: str) -> int:
    txt = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", html, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<[^>]+>", " ", txt)
    return len(re.findall(r"\S+", txt))


def validate_html(html: str, min_words: int = 80) -> tuple[bool, str, int]:
    stripped = html.lstrip()
    low = stripped.lower()
    if not (low.startswith("<!doctype html") or low.startswith("<html") or "<html" in low[:512]):
        return False, "Not an HTML document (missing <!doctype html> / <html>)", 0
    if "</html>" not in low:
        return False, "Truncated or unclosed HTML (missing </html>)", 0
    if "<body" not in low:
        return False, "Missing <body> tag", 0
    if "just a moment..." in low or "cf-browser-verification" in low:
        return False, "Cloudflare bot challenge page returned", 0
    words = count_visible_words(html)
    if words < min_words:
        return False, f"Insufficient rendered text ({words} words < {min_words}; likely empty SPA shell)", words
    return True, "ok", words


def capture_single_site(
    url: str,
    *,
    slug: str = "",
    label: str = "triage",
    lang: str = "auto",
    origin: str = "",
    timeout: int = 25,
    strip_data_uris: bool = False,
    use_browser: bool = False,
    existing_slugs: set[str] | None = None,
    progress_cb: Callable[[str, str], None] | None = None,
) -> tuple[dict[str, Any], str]:
    """Fetch, sanitize, validate, and lint a single URL into memory without mutating corpus files."""
    norm_url = normalize_url(url)
    if not norm_url:
        raise ValueError("Empty URL")

    def _emit(stage: str, detail: str = "") -> None:
        if progress_cb is not None:
            progress_cb(stage, detail)

    fetch_mode = "browser" if use_browser else "http"
    _emit("fetching", f"{fetch_mode} {norm_url}")
    if use_browser:
        status, final_url, raw_html = fetch_html_browser(norm_url, timeout=timeout)
    else:
        status, final_url, raw_html = fetch_bytes(
            norm_url,
            timeout=timeout,
            max_bytes=5_000_000,
            accept="text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
            retries=2,
        )

    ok, reason, _ = validate_html(raw_html)
    if not ok:
        raise RuntimeError(reason)

    resolved_lang = detect_html_lang(raw_html) if lang in ("", "auto") else lang
    resolved_slug = slug.strip() or suggest_slug(final_url, lang=resolved_lang, existing_slugs=existing_slugs)
    resolved_origin = origin.strip() or (
        "Vercel v0 (AI-generated)" if ".vercel.app" in final_url.lower() else "External website snapshot"
    )

    _emit("inlining", "Inlining stylesheets & rewriting assets")
    standalone, inlined_sheets, css_bytes = make_standalone_html(
        raw_html,
        final_url,
        timeout=timeout,
        strip_data_uris=strip_data_uris,
    )
    ok2, reason2, words = validate_html(standalone)
    if not ok2:
        raise RuntimeError(f"Post-inline validation failed: {reason2}")

    _emit("linting", f"Running slop_lint ({inlined_sheets} sheets)")
    filename = f"{resolved_slug}.html"
    rel = f"{label}/{filename}" if label in ("clean", "slop") else filename
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=True) as tmp:
        tmp.write(standalone)
        tmp.flush()
        doc = slop_lint.Doc(Path(tmp.name), rel, skip_code=True, mode="auto")
        findings, _ = slop_lint.analyze_doc(doc, lang_setting="auto", check_contrast=True)
    total, grade, _ = slop_lint.score(findings)
    rules = sorted({f.rule for f in findings})
    size_bytes = len(standalone.encode("utf-8"))
    captured_date = dt.date.today().isoformat()

    rec: dict[str, Any] = {
        "filename": filename,
        "path": rel,
        "slug": resolved_slug,
        "lang": resolved_lang,
        "label": label,
        "origin": resolved_origin,
        "url": norm_url,
        "final_url": final_url,
        "http_status": status,
        "fetch_mode": fetch_mode,
        "captured_date": captured_date,
        "bytes": size_bytes,
        "css_bytes": css_bytes,
        "inlined_sheets": inlined_sheets,
        "visible_words": words,
        "valid_html": True,
        "closed_html": True,
        "size_warning": size_bytes > SIZE_WARNING_BYTES,
        "sha256": hashlib.sha256(standalone.encode("utf-8")).hexdigest()[:16],
        "score": round(total, 1),
        "grade": grade,
        "findings_count": len(findings),
        "critical": any(f.severity == "critical" for f in findings),
        "rules": rules,
    }
    _emit("ready", f"score={rec['score']:.1f} ({grade})")
    return rec, standalone


def render_sources_md(records: list[dict[str, Any]], captured_date: str) -> str:
    def _table(rows: list[dict[str, Any]]) -> str:
        lines = [
            "| Filename | Lang | Origin | Source URL | Bytes | Inline CSS | Words | Score | Grade | Triggered Rules |",
            "|---|---|---|---|---:|---:|---:|---:|---|---|",
        ]
        if not rows:
            lines.append("| *(none)* | | | | | | | | | |")
            return "\n".join(lines)
        for r in rows:
            rules = ", ".join(f"`{x}`" for x in r.get("rules", [])) if r.get("rules") else "-"
            lines.append(
                f"| `{r['filename']}` | `{r['lang']}` | {r.get('origin', '')} | {r['url']} | "
                f"{int(r['bytes']):,} | {int(r['css_bytes']):,} ({int(r['inlined_sheets'])} sheets) | {int(r['visible_words']):,} | "
                f"{float(r['score']):.1f} | {r['grade']} | {rules} |"
            )
        return "\n".join(lines)

    clean_rows = [r for r in records if r.get("label") == "clean"]
    slop_rows = [r for r in records if r.get("label") == "slop"]
    en_clean = sum(1 for r in clean_rows if r.get("lang") == "en")
    en_slop = sum(1 for r in slop_rows if r.get("lang") == "en")
    id_clean = sum(1 for r in clean_rows if r.get("lang") == "id")
    id_slop = sum(1 for r in slop_rows if r.get("lang") == "id")

    return f"""# Real-World Holdout Corpus Sources

This directory (`tests/corpus_realworld/clean/` and `tests/corpus_realworld/slop/`) stores **self-contained, complete, non-truncated HTML snapshots of real external websites** fetched via `scripts/fetch_realworld.py` (or interactively via `scripts/slop_tui.py --tab snapshot`). Every snapshot has:
- External `<link rel="stylesheet">` CSS fetched and **inlined** into `<style>` tags (with relative `url(...)` rewritten to absolute URLs) so pages render with their real styling when opened locally (`file://`) and expose real CSS rules to `slop_lint.py`.
- Relative image/media URLs rewritten to absolute URLs.
- Runtime `<script>` tags stripped (preserving `application/ld+json`) so SPA hydration scripts never crash or blank out local offline previews.
- Full HTML integrity verified (`<!doctype html>`/`<html>`, closing `</html>`, `>= 80` visible words).

- **`clean/`** contains genuine human-crafted OSS, documentation, editorial, and Indonesian reference websites.
- **`slop/`** contains **genuine AI-generated websites** (Vercel v0 Next.js SSR deployments and AI-built landing pages in English and Indonesian — not normal human-designed commercial SaaS sites).

> **Status (v{VERSION} · Captured {captured_date}):** Populated with **{len(records)} verified self-contained external websites** — **{en_clean + en_slop} English** (`{en_clean}` clean, `{en_slop}` AI-generated) and **{id_clean + id_slop} Indonesian** (`{id_clean}` clean, `{id_slop}` AI-generated). Full per-site rule logs are recorded below and in [`EVAL_LOG.json`](EVAL_LOG.json).

## Reproduce locally

```bash
# Re-evaluate committed snapshots offline (zero network required)
make eval-realworld

# Re-fetch fresh self-contained snapshots from manifest.json
python3 scripts/fetch_realworld.py --workers 4

# Capture and triage new websites interactively
python3 scripts/slop_tui.py --tab snapshot
```

## Clean pages (`clean/` · {len(clean_rows)} sites)

{_table(clean_rows)}

## Genuine AI-generated pages (`slop/` · {len(slop_rows)} sites)

{_table(slop_rows)}
"""



HEX_COLOR_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;{}]+)", re.IGNORECASE)
RADIUS_RE = re.compile(r"border-radius\s*:\s*([^;{}]+)", re.IGNORECASE)


def extract_reference_card(record: dict[str, Any], standalone_html: str) -> str:
    """Distill a raw HTML snapshot into a compact Markdown card compatible with references/reference-sites.md.

    Extracts observable design signals (fonts, dominant hex colors, radii, H1, landmarks,
    and lint warnings) so agents can read ~15 lines of structured decisions instead of
    raw multi-hundred-KB HTML.
    """
    from collections import Counter

    soup = _make_soup(standalone_html)
    title = (soup.title.get_text(" ", strip=True) if soup.title else "") or record.get("slug", "Site")
    title = re.sub(r"\s+", " ", title)[:72]
    h1_tag = soup.find("h1")
    h1_text = re.sub(r"\s+", " ", h1_tag.get_text(" ", strip=True))[:96] if h1_tag else "(none)"

    css_blob = "\n".join(str(st.string or "") for st in soup.find_all("style"))
    raw_colors = [c.lower() for c in HEX_COLOR_RE.findall(css_blob)]
    top_colors = [c for c, _ in Counter(raw_colors).most_common(6)]

    fonts_counter: Counter[str] = Counter()
    for match in FONT_FAMILY_RE.findall(css_blob):
        first = match.split(",")[0].strip().strip("'\"")
        if first and first.lower() not in ("inherit", "initial", "unset", "sans-serif", "serif", "monospace", "system-ui"):
            fonts_counter[first] += 1
    top_fonts = [f for f, _ in fonts_counter.most_common(4)]

    radii_counter: Counter[str] = Counter()
    for match in RADIUS_RE.findall(css_blob):
        val = re.sub(r"\s+", " ", match.strip())
        if val and len(val) <= 24:
            radii_counter[val] += 1
    top_radii = [r for r, _ in radii_counter.most_common(4)]

    landmarks = [tag for tag in ("header", "nav", "main", "section", "article", "footer") if soup.find(tag)]
    parsed = urllib.parse.urlparse(str(record.get("url", "")))
    domain = (parsed.hostname or record.get("slug", "")).removeprefix("www.")
    rules = record.get("rules", [])
    dont_take = (
        f"Avoid repeating triggered lint issues: {', '.join(f'`{r}`' for r in rules[:5])}."
        if rules
        else "Avoid copying brand-specific copy, logos, or verbatim palette+font pairings."
    )

    lines = [
        f"### {title} ({domain})",
        "",
        f"- **Source:** {record.get('url', '')} · **Captured:** {record.get('captured_date', dt.date.today().isoformat())} · **Label:** `{record.get('label', 'triage')}` (`{record.get('lang', 'en')}`)",
        f"- **Lint Score:** `{float(record.get('score', 0.0)):.1f}/100 ({record.get('grade', '-')})` · **Words:** {int(record.get('visible_words', 0))} · **HTML/CSS:** {int(record.get('bytes', 0)):,} B / {int(record.get('css_bytes', 0)):,} B",
        f"- **Hero H1:** {h1_text}",
        f"- **Landmarks:** {', '.join(f'`<{t}>`' for t in landmarks) if landmarks else '(none detected)'}",
        f"- **Detected Fonts:** {', '.join(f'`{f}`' for f in top_fonts) if top_fonts else 'system / default stack'}",
        f"- **Dominant Hex Colors:** {', '.join(f'`{c}`' for c in top_colors) if top_colors else '(no inline hex tokens)'}",
        f"- **Common Radii:** {', '.join(f'`{r}`' for r in top_radii) if top_radii else '(square / unspecified)'}",
        "",
        "**Take:** _(review & fill: structural spine, hierarchy, or proof pattern worth adapting)_.",
        f"**Don't take:** {dont_take}",
        "",
    ]
    return "\n".join(lines)


def write_corpus_metadata(
    out_dir: Path,
    records: list[dict[str, Any]],
    failures: list[dict[str, Any]] | None = None,
    captured_date: str | None = None,
) -> None:
    """Write SOURCES.md and EVAL_LOG.json consistently."""
    date_str = captured_date or dt.date.today().isoformat()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "SOURCES.md").write_text(render_sources_md(records, date_str), encoding="utf-8")
    (out_dir / "EVAL_LOG.json").write_text(
        json.dumps(
            {
                "version": VERSION,
                "captured_date": date_str,
                "total_captured": len(records),
                "failed": failures or [],
                "sites": records,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )


def commit_snapshot(
    out_dir: Path,
    record: dict[str, Any],
    standalone_html: str,
    *,
    label: str,
    slug: str | None = None,
    lang: str | None = None,
    origin: str | None = None,
) -> tuple[Path, dict[str, Any]]:
    """Save a triaged snapshot into `<out_dir>/<label>/<slug>.html` and incrementally update metadata."""
    if label not in ("clean", "slop"):
        raise ValueError(f"Invalid label {label!r}; expected 'clean' or 'slop'.")

    final_slug = re.sub(r"[^a-z0-9_]+", "_", (slug or record.get("slug") or "site").lower()).strip("_") or "site"
    final_lang = lang or record.get("lang") or "en"
    final_origin = origin if origin is not None else record.get("origin", "")
    filename = f"{final_slug}.html"
    rel = f"{label}/{filename}"

    target_dir = out_dir / label
    target_dir.mkdir(parents=True, exist_ok=True)
    # Remove from opposite label folder if moving an existing slug
    other_label = "slop" if label == "clean" else "clean"
    other_file = out_dir / other_label / filename
    if other_file.is_file():
        other_file.unlink()

    target_path = target_dir / filename
    target_path.write_text(standalone_html, encoding="utf-8")

    updated = dict(record)
    updated.update(
        {
            "filename": filename,
            "path": rel,
            "slug": final_slug,
            "lang": final_lang,
            "label": label,
            "origin": final_origin,
        }
    )

    # 1. Incremental upsert into manifest.json
    manifest_entries = load_manifest(out_dir)
    manifest_row = {
        "slug": final_slug,
        "lang": final_lang,
        "label": label,
        "url": updated["url"],
        "origin": final_origin,
    }
    replaced = False
    norm_u = normalize_url(updated["url"]).rstrip("/").lower()
    for idx, item in enumerate(manifest_entries):
        if item.get("slug") == final_slug or normalize_url(item.get("url", "")).rstrip("/").lower() == norm_u:
            manifest_entries[idx] = manifest_row
            replaced = True
            break
    if not replaced:
        manifest_entries.append(manifest_row)
    save_manifest(out_dir, manifest_entries)

    # 2. Incremental upsert into EVAL_LOG.json and SOURCES.md
    eval_log = load_eval_log(out_dir)
    sites: list[dict[str, Any]] = [dict(s) for s in eval_log.get("sites", []) if isinstance(s, dict)]
    site_replaced = False
    for idx, rec in enumerate(sites):
        if rec.get("slug") == final_slug or normalize_url(str(rec.get("url", ""))).rstrip("/").lower() == norm_u:
            sites[idx] = updated
            site_replaced = True
            break
    if not site_replaced:
        sites.append(updated)

    write_corpus_metadata(
        out_dir,
        sites,
        failures=eval_log.get("failed", []),
        captured_date=dt.date.today().isoformat(),
    )
    return target_path, updated


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass

    parser = argparse.ArgumentParser(
        description="Fetch self-contained real-world HTML snapshots into tests/corpus_realworld/."
    )
    parser.add_argument("--out", default="tests/corpus_realworld", help="Output corpus directory.")
    parser.add_argument("--timeout", type=int, default=25, help="Per-request timeout in seconds.")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent fetch workers (default: 4).")
    parser.add_argument("--dry-run", action="store_true", help="List manifest entries without making HTTP requests.")
    parser.add_argument("--keep-existing", action="store_true", help="Do not delete old .html files before fetching.")
    parser.add_argument("--only-missing", action="store_true", help="Fetch only manifest entries missing a local .html file.")
    parser.add_argument("--init-manifest", action="store_true", help="Write default manifest.json into --out and exit.")
    parser.add_argument("--url", action="append", default=[], help="Fetch one or more ad-hoc URLs incrementally.")
    parser.add_argument("--label", choices=["clean", "slop"], default="clean", help="Target label when using --url.")
    parser.add_argument("--lang", choices=["auto", "en", "id"], default="auto", help="Language hint when using --url.")
    parser.add_argument("--slug", default="", help="Custom slug when fetching a single --url.")
    parser.add_argument("--origin", default="", help="Origin description when using --url.")
    parser.add_argument("--strip-data-uris", action="store_true", help="Strip oversized (>8KB) CSS data: URIs.")
    parser.add_argument("--browser", action="store_true", help="Use Selenium headless browser fallback for SPAs.")
    parser.add_argument("--export-ref", default="", help="Optional path to append distilled Markdown reference card(s) when using --url.")
    parser.add_argument("--json", action="store_true", help="Print JSON summary to stdout.")
    args = parser.parse_args(argv)

    out_dir = Path(args.out)

    if args.init_manifest:
        mpath = save_manifest(out_dir, load_manifest(out_dir))
        if args.json:
            print(json.dumps({"manifest": str(mpath), "count": len(load_manifest(out_dir))}, indent=2))
        else:
            print(f"Wrote manifest: {mpath}")
        return 0

    manifest_entries = load_manifest(out_dir)

    if args.dry_run:
        if args.json:
            print(json.dumps({"version": VERSION, "dry_run": True, "sites": manifest_entries}, indent=2))
            return 0
        print(f"fetch_realworld {VERSION} [DRY-RUN] — {len(manifest_entries)} URL(s):")
        for item in manifest_entries:
            exists = (out_dir / item["label"] / f"{item['slug']}.html").is_file()
            mark = "✓" if exists else "○"
            print(f"  {mark} [{item['lang']}/{item['label']:5s}] {item['slug']:22s} {item['url']}")
        return 0

    # Incremental ad-hoc URL capture mode
    if args.url:
        captured: list[dict[str, Any]] = []
        errors: list[dict[str, Any]] = []
        existing_slugs = {e["slug"] for e in manifest_entries}
        for idx, raw_url in enumerate(args.url):
            slug_arg = args.slug if (len(args.url) == 1 and args.slug) else ""
            try:
                rec, html = capture_single_site(
                    raw_url,
                    slug=slug_arg,
                    label=args.label,
                    lang=args.lang,
                    origin=args.origin,
                    timeout=args.timeout,
                    strip_data_uris=args.strip_data_uris,
                    use_browser=args.browser,
                    existing_slugs=existing_slugs,
                )
                saved_path, saved_rec = commit_snapshot(out_dir, rec, html, label=args.label)
                if args.export_ref:
                    ref_path = Path(args.export_ref)
                    ref_path.parent.mkdir(parents=True, exist_ok=True)
                    card = extract_reference_card(saved_rec, html)
                    with ref_path.open("a", encoding="utf-8") as fh:
                        fh.write("\n" + card)
                    saved_rec["reference_card"] = str(ref_path)
                existing_slugs.add(saved_rec["slug"])
                captured.append(saved_rec)
                if not args.json:
                    print(
                        f"  [OK ] {saved_rec['path']:34s} bytes={saved_rec['bytes']:7d} "
                        f"words={saved_rec['visible_words']:4d} score={saved_rec['score']:5.1f} ({saved_rec['grade']}) -> {saved_path}",
                        flush=True,
                    )
            except Exception as exc:
                errors.append({"url": raw_url, "error": str(exc)})
                if not args.json:
                    print(f"  [ERR] {raw_url} -> {exc}", flush=True)
        if args.json:
            print(json.dumps({"version": VERSION, "captured": captured, "failed": errors}, indent=2, ensure_ascii=False))
        return 0 if not errors else 1

    # Full or --only-missing manifest mode
    for sub in ("clean", "slop"):
        subdir = out_dir / sub
        subdir.mkdir(parents=True, exist_ok=True)
        if not args.keep_existing and not args.only_missing:
            for old in subdir.glob("*.html"):
                old.unlink()

    to_fetch = [
        item
        for item in manifest_entries
        if not args.only_missing or not (out_dir / item["label"] / f"{item['slug']}.html").is_file()
    ]

    captured_date = dt.date.today().isoformat()
    existing_map: dict[str, dict[str, Any]] = {}
    if args.only_missing or args.keep_existing:
        for rec in load_eval_log(out_dir).get("sites", []):
            if isinstance(rec, dict) and rec.get("slug"):
                existing_map[rec["slug"]] = rec

    records_by_slug: dict[str, dict[str, Any]] = dict(existing_map)
    failures: list[dict[str, Any]] = []

    def _run_entry(item: dict[str, str]) -> tuple[dict[str, str], dict[str, Any] | None, str | None]:
        try:
            rec, html = capture_single_site(
                item["url"],
                slug=item["slug"],
                label=item["label"],
                lang=item["lang"],
                origin=item.get("origin", ""),
                timeout=args.timeout,
                strip_data_uris=args.strip_data_uris,
                use_browser=args.browser,
            )
            target = out_dir / item["label"] / f"{item['slug']}.html"
            target.write_text(html, encoding="utf-8")
            return item, rec, None
        except Exception as exc:
            return item, None, str(exc)

    workers = max(1, min(args.workers, 8))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        future_map = {pool.submit(_run_entry, item): item for item in to_fetch}
        for fut in as_completed(future_map):
            item, rec, err = fut.result()
            if rec is not None:
                records_by_slug[item["slug"]] = rec
                if not args.json:
                    print(
                        f"  [OK ] {rec['path']:34s} bytes={rec['bytes']:7d} css={rec['css_bytes']:7d} "
                        f"({rec['inlined_sheets']:2d}sh) words={rec['visible_words']:4d} score={rec['score']:5.1f} ({rec['grade']})",
                        flush=True,
                    )
            else:
                failures.append(
                    {
                        "slug": item["slug"],
                        "lang": item["lang"],
                        "label": item["label"],
                        "url": item["url"],
                        "error": err or "Unknown error",
                    }
                )
                if not args.json:
                    print(f"  [ERR] {item['slug']:24s} {item['url']} -> {err}", flush=True)

    ordered_records = [records_by_slug[e["slug"]] for e in manifest_entries if e["slug"] in records_by_slug]
    save_manifest(out_dir, manifest_entries)
    write_corpus_metadata(out_dir, ordered_records, failures=failures, captured_date=captured_date)

    if args.json:
        print(
            json.dumps(
                {
                    "version": VERSION,
                    "captured_date": captured_date,
                    "total_captured": len(ordered_records),
                    "failed": failures,
                    "sites": ordered_records,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        print(f"Captured {len(ordered_records)}/{len(manifest_entries)} self-contained sites ({len(failures)} failed).")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
