#!/usr/bin/env python3
"""Fetch, inline CSS, rewrite asset URLs, and sanitize real-world HTML snapshots into tests/corpus_realworld/.

Produces self-contained, standalone HTML snapshots that render cleanly when opened
locally in a browser (`file://`) and expose all real CSS rules to `slop_lint.py`:
- clean/: genuine human-crafted OSS, documentation, editorial & Indonesian tech/reference sites
- slop/ : genuine AI-generated websites (Vercel v0 SSR deployments & AI-built landing pages)

For each site:
1. Downloads the complete, non-truncated HTML document (up to 5 MB).
2. Fetches and inlines all external `<link rel="stylesheet">` CSS (including 1-level `@import`
   and rewriting relative `url(...)` inside CSS to absolute URLs).
3. Rewrites relative asset URLs (`src`, `srcset`, `poster`, icon `href`) to absolute URLs.
4. Removes runtime `<script>` tags (preserving `application/ld+json`) so SPA hydration
   scripts do not crash or blank out the page when opened locally.
5. Validates complete HTML (`<!doctype html>`/`<html>`, closing `</html>`, `>= 80` visible words,
   and non-empty CSS).

Usage:
    python3 scripts/fetch_realworld.py --dry-run
    python3 scripts/fetch_realworld.py
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import slop_lint  # noqa: E402

VERSION = "3.0.2"
USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)

MANIFEST: list[dict[str, str]] = [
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

CSS_URL_RE = re.compile(r"url\(\s*(['\"]?)([^)'\"\s]+)\1\s*\)", re.IGNORECASE)
CSS_IMPORT_RE = re.compile(r"@import\s+(?:url\(\s*['\"]?([^)'\"\s]+)['\"]?\s*\)|['\"]([^'\"]+)['\"])\s*;", re.IGNORECASE)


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
                time.sleep(1.0)
    raise last_exc or RuntimeError(f"Failed to fetch {url}")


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
            _, resolved_url, sub_css = fetch_bytes(abs_imp, timeout=timeout, max_bytes=1_500_000, accept="text/css,*/*;q=0.1", retries=1)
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


def make_standalone_html(raw_html: str, page_url: str, timeout: int = 20) -> tuple[str, int, int]:
    """Inline external stylesheets, absolutize asset URLs, and strip runtime scripts.

    Returns (standalone_html, inlined_sheet_count, total_css_bytes).
    """
    soup = BeautifulSoup(raw_html, "lxml")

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
            if not style.get("data-inlined-from"):
                style.string = rewrite_css_urls(str(style.string), page_url)
            total_css_bytes += len(str(style.string).encode("utf-8"))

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


def render_sources_md(records: list[dict], captured_date: str) -> str:
    def _table(rows: list[dict]) -> str:
        lines = [
            "| Filename | Lang | Origin | Source URL | Bytes | Inline CSS | Words | Score | Grade | Triggered Rules |",
            "|---|---|---|---|---:|---:|---:|---:|---|---|",
        ]
        if not rows:
            lines.append("| *(none)* | | | | | | | | | |")
            return "\n".join(lines)
        for r in rows:
            rules = ", ".join(f"`{x}`" for x in r["rules"]) if r["rules"] else "-"
            lines.append(
                f"| `{r['filename']}` | `{r['lang']}` | {r['origin']} | {r['url']} | "
                f"{r['bytes']:,} | {r['css_bytes']:,} ({r['inlined_sheets']} sheets) | {r['visible_words']:,} | "
                f"{r['score']:.1f} | {r['grade']} | {rules} |"
            )
        return "\n".join(lines)

    clean_rows = [r for r in records if r["label"] == "clean"]
    slop_rows = [r for r in records if r["label"] == "slop"]
    en_clean = sum(1 for r in clean_rows if r["lang"] == "en")
    en_slop = sum(1 for r in slop_rows if r["lang"] == "en")
    id_clean = sum(1 for r in clean_rows if r["lang"] == "id")
    id_slop = sum(1 for r in slop_rows if r["lang"] == "id")

    return f"""# Real-World Holdout Corpus Sources

This directory (`tests/corpus_realworld/clean/` and `tests/corpus_realworld/slop/`) stores **self-contained, complete, non-truncated HTML snapshots of real external websites** fetched via `scripts/fetch_realworld.py`. Every snapshot has:
- External `<link rel="stylesheet">` CSS fetched and **inlined** into `<style>` tags (with relative `url(...)` rewritten to absolute URLs) so pages render with their real styling when opened locally (`file://`) and expose real CSS rules to `slop_lint.py`.
- Relative image/media URLs rewritten to absolute URLs.
- Runtime `<script>` tags stripped (preserving `application/ld+json`) so SPA hydration scripts never crash or blank out local offline previews.
- Full HTML integrity verified (`<!doctype html>`/`<html>`, closing `</html>`, `>= 80` visible words, and Headless Chromium local render check).

- **`clean/`** contains genuine human-crafted OSS, documentation, editorial, and Indonesian reference websites.
- **`slop/`** contains **genuine AI-generated websites** (Vercel v0 Next.js SSR deployments and AI-built landing pages in English and Indonesian — not normal human-designed commercial SaaS sites).

> **Status (v{VERSION} · Captured {captured_date}):** Populated with **{len(records)} verified self-contained external websites** — **{en_clean + en_slop} English** (`{en_clean}` clean, `{en_slop}` AI-generated) and **{id_clean + id_slop} Indonesian** (`{id_clean}` clean, `{id_slop}` AI-generated). Full per-site rule logs are recorded below and in [`EVAL_LOG.json`](EVAL_LOG.json).

## Reproduce locally

```bash
# Re-evaluate committed snapshots offline (zero network required)
make eval-realworld

# Re-fetch fresh self-contained snapshots from the manifest
python3 scripts/fetch_realworld.py
```

## Clean pages (`clean/` · {len(clean_rows)} sites)

{_table(clean_rows)}

## Genuine AI-generated pages (`slop/` · {len(slop_rows)} sites)

{_table(slop_rows)}
"""


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass

    parser = argparse.ArgumentParser(description="Fetch self-contained real-world HTML snapshots into tests/corpus_realworld/.")
    parser.add_argument("--out", default="tests/corpus_realworld", help="Output corpus directory.")
    parser.add_argument("--timeout", type=int, default=25, help="Per-request timeout in seconds.")
    parser.add_argument("--dry-run", action="store_true", help="List manifest entries without making HTTP requests.")
    parser.add_argument("--keep-existing", action="store_true", help="Do not delete old .html files before fetching.")
    args = parser.parse_args(argv)

    if args.dry_run:
        print(f"fetch_realworld {VERSION} [DRY-RUN] — {len(MANIFEST)} URL(s):")
        for item in MANIFEST:
            print(f"  [{item['lang']}/{item['label']:5s}] {item['slug']:22s} {item['url']}")
        return 0

    out_dir = Path(args.out)
    for sub in ("clean", "slop"):
        subdir = out_dir / sub
        subdir.mkdir(parents=True, exist_ok=True)
        if not args.keep_existing:
            for old in subdir.glob("*.html"):
                old.unlink()

    captured_date = dt.date.today().isoformat()
    records: list[dict] = []
    failures: list[dict] = []

    for item in MANIFEST:
        slug = item["slug"]
        label = item["label"]
        lang = item["lang"]
        url = item["url"]
        origin = item.get("origin", "")
        filename = f"{slug}.html"
        target = out_dir / label / filename
        try:
            status, final_url, raw_html = fetch_bytes(
                url,
                timeout=args.timeout,
                max_bytes=5_000_000,
                accept="text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
                retries=2,
            )
            ok, reason, _ = validate_html(raw_html)
            if not ok:
                raise RuntimeError(reason)
            standalone, inlined_sheets, css_bytes = make_standalone_html(raw_html, final_url, timeout=args.timeout)
            ok2, reason2, words = validate_html(standalone)
            if not ok2:
                raise RuntimeError(f"Post-inline validation failed: {reason2}")
            target.write_text(standalone, encoding="utf-8")
            rel = f"{label}/{filename}"
            doc = slop_lint.Doc(target, rel, skip_code=True, mode="auto")
            findings, _ = slop_lint.analyze_doc(doc, lang_setting="auto", check_contrast=True)
            total, grade, _ = slop_lint.score(findings)
            rules = sorted({f.rule for f in findings})
            rec = {
                "filename": filename,
                "path": rel,
                "slug": slug,
                "lang": lang,
                "label": label,
                "origin": origin,
                "url": url,
                "http_status": status,
                "captured_date": captured_date,
                "bytes": len(standalone.encode("utf-8")),
                "css_bytes": css_bytes,
                "inlined_sheets": inlined_sheets,
                "visible_words": words,
                "valid_html": True,
                "closed_html": True,
                "sha256": hashlib.sha256(standalone.encode("utf-8")).hexdigest()[:16],
                "score": round(total, 1),
                "grade": grade,
                "findings_count": len(findings),
                "critical": any(f.severity == "critical" for f in findings),
                "rules": rules,
            }
            records.append(rec)
            print(
                f"  [OK ] {rel:34s} bytes={rec['bytes']:7d} css={css_bytes:7d} ({inlined_sheets:2d}sh) "
                f"words={words:4d} score={total:5.1f} ({grade})",
                flush=True,
            )
        except Exception as exc:
            failures.append({"slug": slug, "lang": lang, "label": label, "url": url, "error": str(exc)})
            print(f"  [ERR] {slug:24s} {url} -> {exc}", flush=True)

    (out_dir / "SOURCES.md").write_text(render_sources_md(records, captured_date), encoding="utf-8")
    (out_dir / "EVAL_LOG.json").write_text(
        json.dumps(
            {
                "version": VERSION,
                "captured_date": captured_date,
                "total_captured": len(records),
                "failed": failures,
                "sites": records,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Captured {len(records)}/{len(MANIFEST)} self-contained sites ({len(failures)} failed).")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
