#!/usr/bin/env python3
"""web_checker.py — Audit terstruktur hasil website buatan AI agent.

Menampilkan:
1. Apa yang SUDAH ADA di website (struktur, navigasi, interaksi, a11y, copyright, ukuran aset).
2. Apa yang MASIH DILEWATI / berlebih (elemen hilang, duplikasi CTA lintas section, dll.).
3. Opsional (--live-audit): Audit langsung UX/Aksesibilitas + Performa/Core Web Vitals
   (mobile 390px & desktop 1440px) via npm (Playwright/Lighthouse) atau Chromium CDP.
   WAJIB izin eksplisit user (--approved atau konfirmasi interaktif) sebelum membuka browser.

Exit codes:
  0 = PASS (audit selesai tanpa temuan kritis)
  1 = FAIL (ada temuan kritis)
  2 = Argumen / file tidak valid
  3 = Dependensi npm/browser belum terpasang
  4 = Menunggu izin user sebelum menjalankan audit live di browser
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

PERMISSION_EXIT_CODE = 4
DEPENDENCY_EXIT_CODE = 3


class _SiteInspector(HTMLParser):
    """Lightweight stdlib HTML structural & interactive auditor."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: Counter[str] = Counter()
        self.lang: str = ""
        self.has_viewport: bool = False
        self.has_description: bool = False
        self.has_title: bool = False
        self.has_skip_link: bool = False
        self.has_breadcrumb: bool = False
        self.has_search: bool = False
        self.has_filter_group: bool = False
        self.has_aria_live: bool = False
        self.has_noscript: bool = False
        self.images: list[dict[str, str]] = []
        self.cta_links: list[tuple[str, str, str]] = []  # (section, href, text)
        self.footer_text: list[str] = []
        self.script_bytes: int = 0
        self.style_bytes: int = 0

        self._section_stack: list[str] = []
        self._in_title: bool = False
        self._in_footer: bool = False
        self._in_script: bool = False
        self._in_style: bool = False
        self._current_a: dict[str, str] | None = None
        self._current_a_text: list[str] = []

    def _cur_section(self) -> str:
        for s in reversed(self._section_stack):
            if s in ("header", "footer", "aside", "main", "nav"):
                return s
        return "body"

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        a = {k.lower(): (v or "") for k, v in attrs}
        self.tags[t] += 1

        if t in ("header", "footer", "aside", "main", "nav", "section"):
            self._section_stack.append(t)
        if t == "html":
            self.lang = a.get("lang", "").strip()
        elif t == "title":
            self._in_title = True
        elif t == "footer":
            self._in_footer = True
        elif t == "script":
            self._in_script = True
        elif t == "style":
            self._in_style = True
        elif t == "noscript":
            self.has_noscript = True
        elif t == "meta":
            name = a.get("name", "").lower()
            if name == "viewport":
                self.has_viewport = True
            elif name == "description" and a.get("content", "").strip():
                self.has_description = True
        elif t == "nav":
            aria = a.get("aria-label", "").lower()
            cls = a.get("class", "").lower()
            if "breadcrumb" in aria or "breadcrumb" in cls:
                self.has_breadcrumb = True
        elif t == "input":
            itype = a.get("type", "").lower()
            iid = a.get("id", "").lower()
            if itype == "search" or "search" in iid or "cari" in iid:
                self.has_search = True
        elif t == "img":
            self.images.append({"src": a.get("src", ""), "alt": a.get("alt", "")})
        elif t == "a":
            cls = a.get("class", "").lower()
            if "skip" in cls:
                self.has_skip_link = True
            self._current_a = {"href": a.get("href", ""), "class": cls}
            self._current_a_text = []

        if a.get("aria-live"):
            self.has_aria_live = True
        if a.get("role") == "group" and ("filter" in a.get("aria-label", "").lower() or "filter" in a.get("class", "").lower()):
            self.has_filter_group = True

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("header", "footer", "aside", "main", "nav", "section"):
            if self._section_stack and self._section_stack[-1] == t:
                self._section_stack.pop()
        if t == "title":
            self._in_title = False
        elif t == "footer":
            self._in_footer = False
        elif t == "script":
            self._in_script = False
        elif t == "style":
            self._in_style = False
        elif t == "a" and self._current_a is not None:
            cls = self._current_a["class"]
            href = self._current_a["href"]
            txt = " ".join("".join(self._current_a_text).split())
            if any(k in cls for k in ("btn", "cta")) and txt:
                self.cta_links.append((self._cur_section(), href, txt))
            self._current_a = None
            self._current_a_text = []

    def handle_data(self, data: str) -> None:
        if self._in_title and data.strip():
            self.has_title = True
        if self._in_footer:
            self.footer_text.append(data)
        if self._in_script:
            self.script_bytes += len(data.encode("utf-8"))
        if self._in_style:
            self.style_bytes += len(data.encode("utf-8"))
        if self._current_a is not None:
            self._current_a_text.append(data)


def audit_static(html_path: Path) -> dict[str, Any]:
    """Inspect static HTML file and return present items, missing items, warnings, and asset sizes."""
    raw = html_path.read_text(encoding="utf-8", errors="replace")
    parser = _SiteInspector()
    parser.feed(raw)

    footer_joined = " ".join(" ".join(parser.footer_text).split())
    has_copyright = bool(re.search(r"(©|\bcopyright\b|\bhak cipta\b)", footer_joined, re.IGNORECASE))

    # Measure local image sizes
    local_img_bytes = 0
    missing_alt = 0
    for img in parser.images:
        if not img["alt"].strip():
            missing_alt += 1
        src = img["src"].strip()
        if src and not src.startswith(("http://", "https://", "data:")):
            cand = (html_path.parent / src).resolve()
            if cand.is_file():
                local_img_bytes += cand.stat().st_size

    # Detect duplicate CTA destinations across multiple sections
    cta_by_href: dict[str, list[tuple[str, str]]] = {}
    for sec, href, txt in parser.cta_links:
        if href.startswith("#") and len(href) > 1:
            cta_by_href.setdefault(href, []).append((sec, txt))
    duplicate_ctas = [
        {"href": href, "instances": items}
        for href, items in cta_by_href.items()
        if len(items) > 1
    ]

    checks = [
        ("header", parser.tags["header"] > 0, "Struktur <header>"),
        ("nav", parser.tags["nav"] > 0, "Menu navigasi (<nav>)"),
        ("breadcrumb", parser.has_breadcrumb, "Navigasi breadcrumb"),
        ("hero_h1", parser.tags["h1"] == 1, "Heading utama tunggal (<h1>)"),
        ("main", parser.tags["main"] > 0, "Konten utama (<main>)"),
        ("sidebar", parser.tags["aside"] > 0, "Sidebar (<aside>)"),
        ("footer", parser.tags["footer"] > 0, "Struktur <footer>"),
        ("copyright", has_copyright, "Keterangan copyright di footer"),
        ("search", parser.has_search, "Input pencarian"),
        ("filters", parser.has_filter_group, "Filter interaktif"),
        ("form", parser.tags["form"] > 0, "Formulir interaktif (<form>)"),
        ("viewport", parser.has_viewport, "Meta viewport responsif"),
        ("lang", bool(parser.lang), f"Atribut bahasa (<html lang=\"{parser.lang or '?'}\">)"),
        ("title", parser.has_title, "Tag <title>"),
        ("meta_description", parser.has_description, "Meta description"),
        ("skip_link", parser.has_skip_link, "Skip-to-content link aksesibilitas"),
        ("noscript", parser.has_noscript, "Fallback <noscript>"),
    ]

    present = [label for _, ok, label in checks if ok]
    missing = [label for _, ok, label in checks if not ok]

    warnings: list[str] = []
    if duplicate_ctas:
        for d in duplicate_ctas:
            locs = ", ".join(f"{sec}: '{txt}'" for sec, txt in d["instances"])
            warnings.append(f"Duplikasi tombol CTA ke {d['href']} ({locs})")
    if missing_alt > 0:
        warnings.append(f"{missing_alt} gambar tanpa atribut alt")
    if parser.tags["h1"] > 1:
        warnings.append(f"Ditemukan {parser.tags['h1']} tag <h1> (sebaiknya tepat 1)")

    # Detect excessive repetition of identical rule/metric snippets (>= 3x across page)
    plain_text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.IGNORECASE | re.DOTALL)
    plain_text = re.sub(r"<[^>]+>", " ", plain_text)
    for pat, label in (
        (r"rp\s?1\.000\s*/\s*hari", "Nominal denda (Rp1.000/hari)"),
        (r"\b14\s+hari\b", "Durasi standar (14 hari)"),
    ):
        hits = len(re.findall(pat, plain_text, re.IGNORECASE))
        if hits >= 3:
            warnings.append(f"Pengulangan informasi: {label} muncul {hits}x di halaman (hindari duplikasi ke hero/sidebar/footer sekaligus)")

    html_bytes = len(raw.encode("utf-8"))
    return {
        "file": str(html_path),
        "present": present,
        "missing": missing,
        "warnings": warnings,
        "assets": {
            "html_kb": round(html_bytes / 1024, 2),
            "inline_css_kb": round(parser.style_bytes / 1024, 2),
            "inline_js_kb": round(parser.script_bytes / 1024, 2),
            "image_count": len(parser.images),
            "local_images_kb": round(local_img_bytes / 1024, 2),
        },
        "cta_count": len(parser.cta_links),
        "duplicate_ctas": duplicate_ctas,
    }


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


def _start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(_QuietHandler, directory=str(directory))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


_NODE_AUDIT_JS = r"""
const targetUrl = process.argv[2];
let playwright;
try {
  playwright = require('playwright');
} catch {
  try {
    playwright = require('playwright-core');
  } catch {
    console.error('MISSING_PLAYWRIGHT');
    process.exit(3);
  }
}

async function auditViewport(browser, name, viewport, isMobile) {
  const ctx = await browser.newContext({ viewport, isMobile });
  const page = await ctx.newPage();
  const consoleErrors = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });

  await page.addInitScript(() => {
    window.__cwv = { fcp: null, lcp: null, cls: 0, tbt: 0 };
    try {
      new PerformanceObserver((list) => {
        for (const e of list.getEntries()) {
          if (e.name === 'first-contentful-paint') window.__cwv.fcp = Math.round(e.startTime);
        }
      }).observe({ type: 'paint', buffered: true });
      new PerformanceObserver((list) => {
        const entries = list.getEntries();
        if (entries.length) window.__cwv.lcp = Math.round(entries[entries.length - 1].startTime);
      }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver((list) => {
        for (const e of list.getEntries()) {
          if (!e.hadRecentInput) window.__cwv.cls += e.value;
        }
      }).observe({ type: 'layout-shift', buffered: true });
      new PerformanceObserver((list) => {
        for (const e of list.getEntries()) {
          if (e.duration > 50) window.__cwv.tbt += (e.duration - 50);
        }
      }).observe({ type: 'longtask', buffered: true });
    } catch {}
  });

  const t0 = Date.now();
  await page.goto(targetUrl, { waitUntil: 'networkidle' });
  await page.waitForTimeout(300);
  const loadMs = Date.now() - t0;

  const metrics = await page.evaluate(() => {
    const nav = performance.getEntriesByType('navigation')[0];
    const docOverflow = document.documentElement.scrollWidth > window.innerWidth + 1;
    const headerNav = document.querySelector('header nav');
    const navClipped = headerNav ? headerNav.scrollWidth > headerNav.clientWidth + 1 : false;
    const bodyStyle = getComputedStyle(document.body);
    const bodyFontPx = parseFloat(bodyStyle.fontSize) || 0;
    const bodyLineH = bodyStyle.lineHeight === 'normal' ? bodyFontPx * 1.2 : (parseFloat(bodyStyle.lineHeight) || 0);
    const interactives = [...document.querySelectorAll('a, button, input, select')].filter(el => {
      const s = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      return s.display !== 'none' && s.visibility !== 'hidden' && r.width > 0 && r.height > 0;
    });
    const smallTargets = interactives.filter(el => el.getBoundingClientRect().height < 36).length;
    const textEls = [...document.querySelectorAll('p, li, td, th, dt, dd, label, a, span')].filter(el => {
      const s = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      return el.children.length === 0 && (el.textContent || '').trim().length > 0 && s.display !== 'none' && r.width > 0 && r.height > 0;
    });
    const sub12pxCount = textEls.filter(el => (parseFloat(getComputedStyle(el).fontSize) || 0) < 12).length;
    const resources = performance.getEntriesByType('resource').map(r => ({
      name: r.name, type: r.initiatorType, size: r.transferSize || 0
    }));
    return {
      overflow: docOverflow,
      navClipped,
      bodyFontPx,
      lineHeightRatio: bodyFontPx ? Number((bodyLineH / bodyFontPx).toFixed(2)) : 0,
      interactiveCount: interactives.length,
      smallTargets,
      sub12pxCount,
      dclMs: nav ? Math.round(nav.domContentLoadedEventEnd) : null,
      loadEventMs: nav ? Math.round(nav.loadEventEnd) : null,
      cwv: {
        fcp_ms: window.__cwv.fcp,
        lcp_ms: window.__cwv.lcp,
        cls: Number(window.__cwv.cls.toFixed(4)),
        tbt_ms: Math.round(window.__cwv.tbt),
      },
      externalResources: resources.length,
    };
  });

  await ctx.close();
  return { viewport: name, wallLoadMs: loadMs, consoleErrors: consoleErrors.length, ...metrics };
}

(async () => {
  const browser = await playwright.chromium.launch({ headless: true, args: ['--no-proxy-server'] });
  try {
    const desktop = await auditViewport(browser, 'desktop_1440x900', { width: 1440, height: 900 }, false);
    const mobile = await auditViewport(browser, 'mobile_390x844', { width: 390, height: 844 }, true);
    console.log(JSON.stringify({ runner: 'npm/playwright', desktop, mobile }));
  } finally {
    await browser.close();
  }
})();
"""


def _audit_live_via_cdp(url: str) -> dict[str, Any]:
    """Fallback live browser audit using local Selenium + Chromium CDP when npm playwright is absent."""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
    except ImportError as exc:
        raise RuntimeError("MISSING_BROWSER_RUNTIME") from exc

    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-proxy-server")

    driver = webdriver.Chrome(options=opts)
    try:
        out: dict[str, Any] = {"runner": "chromium-cdp-fallback"}
        for key, width, height, mobile in (
            ("desktop", 1440, 900, False),
            ("mobile", 390, 844, True),
        ):
            driver.execute_cdp_cmd(
                "Emulation.setDeviceMetricsOverride",
                {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": mobile},
            )
            driver.execute_cdp_cmd(
                "Page.addScriptToEvaluateOnNewDocument",
                {
                    "source": (
                        "window.__cwv={fcp:null,lcp:null,cls:0,tbt:0};"
                        "try{"
                        "new PerformanceObserver(l=>{for(const e of l.getEntries())if(e.name==='first-contentful-paint')window.__cwv.fcp=Math.round(e.startTime);}).observe({type:'paint',buffered:true});"
                        "new PerformanceObserver(l=>{const a=l.getEntries();if(a.length)window.__cwv.lcp=Math.round(a[a.length-1].startTime);}).observe({type:'largest-contentful-paint',buffered:true});"
                        "new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cwv.cls+=e.value;}).observe({type:'layout-shift',buffered:true});"
                        "}catch(e){}"
                    )
                },
            )
            t0 = time.perf_counter()
            driver.get(url)
            time.sleep(0.35)
            wall_ms = round((time.perf_counter() - t0) * 1000)
            metrics = driver.execute_script(
                """
                const nav = performance.getEntriesByType('navigation')[0];
                const headerNav = document.querySelector('header nav');
                const bs = getComputedStyle(document.body);
                const fontPx = parseFloat(bs.fontSize) || 0;
                const rawLh = bs.lineHeight;
                const lineH = rawLh === 'normal' ? fontPx * 1.2 : (parseFloat(rawLh) || 0);
                const inter = [...document.querySelectorAll('a, button, input, select')].filter(el => {
                  const s = getComputedStyle(el);
                  const r = el.getBoundingClientRect();
                  return s.display !== 'none' && s.visibility !== 'hidden' && r.width > 0 && r.height > 0;
                });
                const smallTargets = inter.filter(el => {
                  const r = el.getBoundingClientRect();
                  return r.height < 36;
                }).length;
                const textEls = [...document.querySelectorAll('p, li, td, th, dt, dd, label, a, span')].filter(el => {
                  const s = getComputedStyle(el);
                  const r = el.getBoundingClientRect();
                  return el.children.length === 0 && (el.textContent || '').trim().length > 0 && s.display !== 'none' && r.width > 0 && r.height > 0;
                });
                const sub12pxCount = textEls.filter(el => (parseFloat(getComputedStyle(el).fontSize) || 0) < 12).length;
                return {
                  title: document.title,
                  overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
                  navClipped: headerNav ? headerNav.scrollWidth > headerNav.clientWidth + 1 : false,
                  bodyFontPx: fontPx,
                  lineHeightRatio: fontPx ? Number((lineH / fontPx).toFixed(2)) : 0,
                  interactiveCount: inter.length,
                  smallTargets,
                  sub12pxCount,
                  dclMs: nav ? Math.round(nav.domContentLoadedEventEnd) : null,
                  loadEventMs: nav ? Math.round(nav.loadEventEnd) : null,
                  cwv: {
                    fcp_ms: window.__cwv.fcp,
                    lcp_ms: window.__cwv.lcp,
                    cls: Number((window.__cwv.cls || 0).toFixed(4)),
                    tbt_ms: Math.round(window.__cwv.tbt || 0),
                  },
                };
                """
            )
            out[key] = {"viewport": f"{key}_{width}x{height}", "wallLoadMs": wall_ms, **metrics}
        return out
    finally:
        driver.quit()


def run_live_audit(html_path: Path, runner: str = "auto") -> dict[str, Any]:
    """Load the target HTML via file:// URI and audit UX/Accessibility + Performance/Core Web Vitals (Mobile & Desktop)."""
    url = html_path.resolve().as_uri()
    try:
        node = shutil.which("node")
        if runner in ("auto", "npm") and node:
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
                tf.write(_NODE_AUDIT_JS)
                script_path = tf.name
            try:
                proc = subprocess.run(
                    [node, script_path, url],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    check=False,
                )
                if proc.returncode == 0 and proc.stdout.strip():
                    return json.loads(proc.stdout.strip())
                if runner == "npm":
                    raise RuntimeError(
                        "Audit via npm/Playwright butuh paket playwright. "
                        "Install lewat: npm install -D playwright && npx playwright install chromium"
                    )
            finally:
                try:
                    os.unlink(script_path)
                except OSError:
                    pass

        if runner in ("auto", "cdp"):
            return _audit_live_via_cdp(url)

        raise RuntimeError(
            "Runner npm/browser tidak tersedia. Install Playwright (npm install -D playwright) "
            "atau Selenium + Chromium."
        )
    finally:
        pass


def _request_permission(html_path: Path, interactive: bool) -> bool:
    prompt_msg = (
        f"[IZIN DIPERLUKAN] web_checker.py akan membuka browser untuk mengaudit '{html_path.name}' "
        "secara langsung:\n"
        "  1. UX & Aksesibilitas (responsif 390px/1440px, keterbacaan teks, navigasi & touch target)\n"
        "  2. Performa & Kecepatan (waktu muat, ukuran aset, Core Web Vitals: FCP/LCP/CLS/TBT)\n"
    )
    if not interactive:
        print(prompt_msg, file=sys.stderr)
        print(
            "Tanyakan izin ke user terlebih dahulu, lalu jalankan ulang dengan flag --approved.",
            file=sys.stderr,
        )
        return False

    print(prompt_msg)
    try:
        ans = input("Izinkan audit langsung di browser sekarang? [y/N]: ").strip().lower()
    except EOFError:
        return False
    return ans in ("y", "ya", "yes")


def _print_compact_report(static_res: dict[str, Any], live_res: dict[str, Any] | None) -> None:
    print(f"web_checker · {Path(static_res['file']).name}")
    a = static_res["assets"]
    print(
        f"Aset: HTML {a['html_kb']} KB | CSS {a['inline_css_kb']} KB | "
        f"JS {a['inline_js_kb']} KB | Gambar {a['image_count']} ({a['local_images_kb']} KB)"
    )
    print(f"Sudah ada ({len(static_res['present'])}): " + ", ".join(static_res["present"]))
    if static_res["missing"]:
        print(f"Masih dilewati ({len(static_res['missing'])}): " + ", ".join(static_res["missing"]))
    else:
        print("Masih dilewati (0): tidak ada elemen wajib yang hilang.")
    if static_res["warnings"]:
        print("Peringatan:")
        for w in static_res["warnings"]:
            print(f"  - {w}")
    if live_res:
        print(f"Audit Browser ({live_res.get('runner', 'live')}):")
        for k in ("desktop", "mobile"):
            v = live_res.get(k)
            if not v:
                continue
            cwv = v.get("cwv", {})
            print(
                f"  {v['viewport']}: overflow={v['overflow']} navClip={v['navClipped']} "
                f"font={v['bodyFontPx']}px(lh {v['lineHeightRatio']}) smallTarget={v['smallTargets']} | "
                f"load={v['wallLoadMs']}ms FCP={cwv.get('fcp_ms')}ms LCP={cwv.get('lcp_ms')}ms CLS={cwv.get('cls')}"
            )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit website hasil AI agent (statis + live browser opsional via npm).")
    ap.add_argument("target", help="Path file HTML target (mis. index.html)")
    ap.add_argument("--live-audit", action="store_true", help="Jalankan audit UX/Aksesibilitas & Performa/CWV langsung di browser")
    ap.add_argument("--approved", action="store_true", help="Konfirmasi bahwa user sudah memberi izin audit langsung di browser")
    ap.add_argument("--no-prompt", action="store_true", help="Jangan tunggu input TTY saat izin belum diberikan (exit 4)")
    ap.add_argument("--runner", choices=("auto", "npm", "cdp"), default="auto", help="Engine audit browser: auto (npm->cdp), npm, atau cdp")
    ap.add_argument("--json", action="store_true", help="Keluarkan laporan dalam format JSON ringkas")
    args = ap.parse_args(argv)

    html_path = Path(args.target).resolve()
    if not html_path.is_file():
        print(f"Error: file tidak ditemukan: {html_path}", file=sys.stderr)
        return 2

    static_res = audit_static(html_path)
    live_res: dict[str, Any] | None = None

    if args.live_audit:
        if not args.approved:
            interactive = sys.stdin.isatty() and not args.no_prompt
            if not _request_permission(html_path, interactive=interactive):
                if args.json:
                    print(json.dumps({"status": "permission_required", "static": static_res}, ensure_ascii=False))
                return PERMISSION_EXIT_CODE
        try:
            live_res = run_live_audit(html_path, runner=args.runner)
        except RuntimeError as exc:
            print(f"Error dependensi: {exc}", file=sys.stderr)
            return DEPENDENCY_EXIT_CODE

    payload = {"status": "ok", "static": static_res, "live": live_res}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        _print_compact_report(static_res, live_res)

    has_live_fail = False
    if live_res:
        for k in ("desktop", "mobile"):
            v = live_res.get(k, {})
            if v.get("overflow") or v.get("navClipped"):
                has_live_fail = True
    if static_res["missing"] or static_res["duplicate_ctas"] or has_live_fail:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
