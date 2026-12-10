#!/usr/bin/env python3
"""browser_gate.py - Real Headless Chromium Layer 1 & Temporal Interaction Gate.

Uses local Chromium + chromedriver (Selenium) over a local HTTP server to audit:
  1. 5 viewports (1440, 1024, 820, 768, 390): HTTP load, 0 SEVERE console errors,
     0 horizontal overflow (scrollWidth <= innerWidth).
  2. Live DOM accessibility checks (lang, h1, img alt, unlabelled inputs, empty controls).
  3. Live computed-style WCAG 2.2 + APCA contrast on rendered visible text elements.
  4. Temporal 3-step interaction capture (Before / During / After) verifying real DOM
     state mutation when clicking controls or submitting forms.

Zero external network calls.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import re
import shutil
import socketserver
import sys
import threading
import time
from pathlib import Path
from typing import Any

VERSION = "3.0.1"
MISSING_DEPENDENCY_EXIT_CODE = 3
DEPENDENCY_INSTALL_HINT = (
    "browser_gate requires optional dependency 'selenium' plus local Chromium and chromedriver. "
    "Install via: pip install 'anti-slop-web[browser]' (or pip install selenium) "
    "and install Chromium + chromedriver (e.g., apt install chromium chromium-driver)."
)


class BrowserGateDependencyError(RuntimeError):
    """Raised when selenium, Chromium, or chromedriver is missing."""


try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    _SELENIUM_IMPORT_ERROR: ImportError | None = None
except ImportError as _exc:
    webdriver = None  # type: ignore[assignment]
    Options = None  # type: ignore[assignment]
    Service = None  # type: ignore[assignment]
    By = None  # type: ignore[assignment]
    _SELENIUM_IMPORT_ERROR = _exc

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import token_contrast  # noqa: E402

VIEWPORTS = [
    (1440, 900),
    (1024, 768),
    (820, 1024),
    (768, 1024),
    (390, 844),
]

RGB_RE = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([0-9.]+))?\s*\)")


def _parse_computed_rgba(s: str) -> tuple[int, int, int, float] | None:
    m = RGB_RE.match(s.strip())
    if not m:
        return None
    a = float(m.group(4)) if m.group(4) is not None else 1.0
    return int(m.group(1)), int(m.group(2)), int(m.group(3)), a


def _start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))

    class QuietServer(socketserver.TCPServer):
        allow_reuse_address = True

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def log_message(self, format, *args):  # noqa: A002
            pass

    srv = QuietServer(("127.0.0.1", 0), QuietHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, port


def _resolve_browser_binaries() -> tuple[str, str]:
    if _SELENIUM_IMPORT_ERROR is not None or webdriver is None:
        raise BrowserGateDependencyError(DEPENDENCY_INSTALL_HINT)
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
        raise BrowserGateDependencyError(
            f"Missing {', '.join(missing)}. {DEPENDENCY_INSTALL_HINT}"
        )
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
    opts.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    service = Service(chromedriver)
    return webdriver.Chrome(service=service, options=opts)


def _load_html(driver: Any, url: str, html_text: str) -> None:
    driver.get(url)
    time.sleep(0.15)
    body_txt = driver.execute_script("return (document.body && document.body.innerText) || '';")
    if "This page is blocked" in body_txt or driver.title.strip() == "127.0.0.1":
        driver.get("about:blank")
        frame_id = driver.execute_cdp_cmd("Page.getFrameTree", {})["frameTree"]["frame"]["id"]
        driver.execute_cdp_cmd("Page.setDocumentContent", {"frameId": frame_id, "html": html_text})
        time.sleep(0.2)


DOM_AUDIT_JS = """
const out = {
  scrollWidth: document.documentElement.scrollWidth,
  innerWidth: window.innerWidth,
  overflow: document.documentElement.scrollWidth > window.innerWidth,
  lang: document.documentElement.getAttribute('lang') || '',
  h1Count: document.querySelectorAll('h1').length,
  missingAlt: [],
  unlabelledInputs: [],
  emptyControls: [],
  contrastSamples: [],
  edgeClipped: [],
  clippedContainers: [],
  bloatedSticky: [],
  wrappedMobileNav: [],
  badgeButtonCollisions: []
};

document.querySelectorAll('img').forEach(img => {
  if (!img.hasAttribute('alt')) out.missingAlt.push(img.getAttribute('src') || 'img');
});

document.querySelectorAll('input, select, textarea').forEach(el => {
  if (el.type === 'hidden') return;
  const id = el.id;
  const hasLabel = (id && document.querySelector(`label[for="${id}"]`)) || el.closest('label') || el.getAttribute('aria-label');
  if (!hasLabel) out.unlabelledInputs.push(el.name || el.id || el.tagName);
});

document.querySelectorAll('button, a').forEach(el => {
  const txt = (el.innerText || el.getAttribute('aria-label') || '').trim();
  if (!txt) out.emptyControls.push(el.tagName + (el.className ? '.' + el.className : ''));
});

function effectiveBg(el) {
  let cur = el;
  while (cur && cur.nodeType === 1) {
    const bg = getComputedStyle(cur).backgroundColor;
    if (bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent') return bg;
    cur = cur.parentElement;
  }
  return 'rgb(255, 255, 255)';
}

const seen = new Set();
document.querySelectorAll('h1, h2, h3, p, a, button, th, td, label, span').forEach(el => {
  const rect = el.getBoundingClientRect();
  if (rect.width === 0 || rect.height === 0) return;
  const txt = (el.innerText || '').trim();
  if (!txt) return;
  const cs = getComputedStyle(el);
  const fg = cs.color;
  const bg = effectiveBg(el);
  const fs = parseFloat(cs.fontSize) || 16;
  const fw = parseInt(cs.fontWeight, 10) || 400;
  const key = `${el.tagName}|${fg}|${bg}|${Math.round(fs)}|${fw}`;
  if (seen.has(key)) return;
  seen.add(key);
  out.contrastSamples.push({
    tag: el.tagName.toLowerCase(),
    sample: txt.slice(0, 32),
    fg, bg, fontSize: fs, fontWeight: fw
  });
});

if (window.innerWidth <= 480) {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  document.querySelectorAll('header a, header button, header .brand, main h1, main h2, main a, main button, main input, main select, footer a').forEach(el => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    if (r.left < 4 || r.right > vw - 4) {
      const label = (el.innerText || el.getAttribute('aria-label') || el.name || el.tagName).trim().slice(0, 32);
      out.edgeClipped.push({tag: el.tagName.toLowerCase(), label, left: Math.round(r.left), right: Math.round(r.right), vw});
    }
  });
  document.querySelectorAll('table, .ledger-wrap, nav').forEach(el => {
    if (el.closest('pre, code')) return;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return;
    if (el.scrollWidth > el.clientWidth + 4) {
      out.clippedContainers.push({tag: el.tagName.toLowerCase(), className: (el.className || '').toString().slice(0, 32), scrollWidth: el.scrollWidth, clientWidth: el.clientWidth});
    }
  });
  document.querySelectorAll('header, nav').forEach(el => {
    const cs = getComputedStyle(el);
    if (cs.position === 'sticky' || cs.position === 'fixed') {
      const r = el.getBoundingClientRect();
      if (r.height > vh * 0.14) {
        out.bloatedSticky.push({tag: el.tagName.toLowerCase(), height: Math.round(r.height), maxAllowed: Math.round(vh * 0.14)});
      }
    }
  });
  document.querySelectorAll('header nav').forEach(nav => {
    const links = Array.from(nav.querySelectorAll('a, button')).filter(el => {
      const cs = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 2 && r.height > 2;
    });
    if (links.length >= 2) {
      const tops = [];
      links.forEach(el => {
        const t = Math.round(el.getBoundingClientRect().top);
        if (!tops.some(x => Math.abs(x - t) <= 10)) tops.push(t);
      });
      if (tops.length > 1) {
        out.wrappedMobileNav.push({rows: tops.length, count: links.length, firstLabel: (links[0].innerText || '').trim().slice(0, 24)});
      }
    }
  });
}

if (window.innerWidth >= 1024) {
  document.querySelectorAll('tr, .row, .card').forEach(row => {
    const btns = Array.from(row.querySelectorAll('button')).filter(b => getComputedStyle(b).display !== 'none');
    const badges = Array.from(row.querySelectorAll('[class*="badge"], [class*="status"], [class*="pill"]')).filter(b => {
      if (b.closest('button, a')) return false;
      const cs = getComputedStyle(b);
      return cs.display !== 'none' && parseFloat(cs.borderTopWidth) >= 1 && cs.borderTopStyle !== 'none';
    });
    if (!btns.length || !badges.length) return;
    badges.forEach(bd => {
      const bcs = getComputedStyle(bd);
      btns.forEach(bt => {
        const tcs = getComputedStyle(bt);
        if (
          parseFloat(tcs.borderTopWidth) >= 1 &&
          bcs.borderTopColor === tcs.borderTopColor &&
          bcs.backgroundColor === tcs.backgroundColor
        ) {
          out.badgeButtonCollisions.push({
            badge: (bd.innerText || '').trim().slice(0, 24),
            button: (bt.innerText || '').trim().slice(0, 24),
          });
        }
      });
    });
  });
}

return out;
"""


def run_browser_gate(
    html_file: Path,
    screenshots_dir: Path | None = None,
    interaction_clicks: list[str] | None = None,
) -> dict:
    _resolve_browser_binaries()
    srv, port = _start_static_server(html_file.parent)
    url = f"http://127.0.0.1:{port}/{html_file.name}"
    html_text = html_file.read_text(encoding="utf-8", errors="replace")
    driver = _make_driver()
    report: dict = {
        "file": str(html_file),
        "viewports": [],
        "console_errors": [],
        "a11y_issues": [],
        "computed_contrast": {"checked": 0, "wcag_failures": 0, "apca_failures": 0, "failures": []},
        "interactions": {"tested": False, "before_hash": "", "after_hash": "", "mutated": False, "steps": []},
        "screenshots": [],
        "passed": True,
        "fail_reasons": [],
    }
    try:
        if screenshots_dir:
            screenshots_dir.mkdir(parents=True, exist_ok=True)

        for w, h in VIEWPORTS:
            driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": False})
            _load_html(driver, url, html_text)

            audit = driver.execute_script(DOM_AUDIT_JS)
            logs = driver.get_log("browser")
            severe = [entry["message"] for entry in logs if entry.get("level") == "SEVERE"]
            report["console_errors"].extend(severe)

            vp_rec = {
                "viewport": f"{w}x{h}",
                "scrollWidth": audit["scrollWidth"],
                "innerWidth": audit["innerWidth"],
                "overflow": audit["overflow"],
                "severe_errors": len(severe),
            }
            report["viewports"].append(vp_rec)

            if audit["overflow"]:
                report["fail_reasons"].append(f"Horizontal overflow at {w}x{h} ({audit['scrollWidth']} > {audit['innerWidth']})")
            if w <= 480:
                vp_rec["edge_clipped"] = audit.get("edgeClipped", [])
                vp_rec["clipped_containers"] = audit.get("clippedContainers", [])
                vp_rec["bloated_sticky"] = audit.get("bloatedSticky", [])
                if vp_rec["edge_clipped"]:
                    sample = vp_rec["edge_clipped"][0]
                    report["fail_reasons"].append(
                        f"{len(vp_rec['edge_clipped'])} mobile edge-clipped element(s) at {w}x{h} "
                        f"(first: <{sample['tag']}> '{sample['label']}' left={sample['left']}px right={sample['right']}px)"
                    )
                if vp_rec["clipped_containers"]:
                    c0 = vp_rec["clipped_containers"][0]
                    report["fail_reasons"].append(
                        f"{len(vp_rec['clipped_containers'])} clipped/overflowing container(s) at {w}x{h} "
                        f"(first: <{c0['tag']}> scrollWidth={c0['scrollWidth']} > clientWidth={c0['clientWidth']})"
                    )
                if vp_rec["bloated_sticky"]:
                    s0 = vp_rec["bloated_sticky"][0]
                    report["fail_reasons"].append(
                        f"Bloated sticky/fixed <{s0['tag']}> on mobile {w}x{h} ({s0['height']}px > {s0['maxAllowed']}px)"
                    )
                if audit.get("wrappedMobileNav"):
                    wn = audit["wrappedMobileNav"][0]
                    report["fail_reasons"].append(
                        f"Mobile <nav> wrapped onto {wn['rows']} rows at {w}x{h} ({wn['count']} items); keep single-row or use horizontal scroll/toggle"
                    )
            if severe:
                report["fail_reasons"].append(f"{len(severe)} console SEVERE error(s) at {w}x{h}")

            if w == 1440:
                if audit.get("badgeButtonCollisions"):
                    c0 = audit["badgeButtonCollisions"][0]
                    report["fail_reasons"].append(
                        f"Status badge '{c0['badge']}' mimics adjacent <button> '{c0['button']}' border/fill silhouette; use borderless tint or dot indicator"
                    )
                if not audit["lang"]:
                    report["a11y_issues"].append("Missing <html lang>")
                if audit["h1Count"] != 1:
                    report["a11y_issues"].append(f"Expected 1 <h1>, found {audit['h1Count']}")
                for m in audit["missingAlt"]:
                    report["a11y_issues"].append(f"Missing alt on img: {m}")
                for u in audit["unlabelledInputs"]:
                    report["a11y_issues"].append(f"Unlabelled input: {u}")
                for e in audit["emptyControls"]:
                    report["a11y_issues"].append(f"Empty control: {e}")

                # Computed-style WCAG + APCA contrast check on live DOM
                for s in audit["contrastSamples"]:
                    fg = _parse_computed_rgba(s["fg"])
                    bg = _parse_computed_rgba(s["bg"])
                    if not fg or not bg or bg[3] < 0.99:
                        continue
                    fg_rgb = token_contrast.composite_over(fg, (bg[0], bg[1], bg[2]))
                    bg_rgb = (bg[0], bg[1], bg[2])
                    ratio = token_contrast.contrast_ratio(fg_rgb, bg_rgb)
                    lc = token_contrast.apca_contrast(fg_rgb, bg_rgb)
                    large = s["fontSize"] >= 24.0 or (s["fontWeight"] >= 600 and s["fontSize"] >= 18.66)
                    wcag_min = 3.0 if large else 4.5
                    apca_min = 45.0 if (large and s["fontWeight"] >= 600) else (60.0 if (large or s["fontWeight"] >= 600) else 75.0)
                    report["computed_contrast"]["checked"] += 1
                    if ratio < wcag_min:
                        report["computed_contrast"]["wcag_failures"] += 1
                        report["computed_contrast"]["failures"].append(
                            {**s, "ratio": round(ratio, 2), "wcag_min": wcag_min, "apca_lc": round(lc, 1), "apca_min": apca_min}
                        )
                    if abs(lc) < apca_min:
                        report["computed_contrast"]["apca_failures"] += 1
                        if ratio >= wcag_min:
                            report["computed_contrast"]["failures"].append(
                                {**s, "ratio": round(ratio, 2), "wcag_min": wcag_min, "apca_lc": round(lc, 1), "apca_min": apca_min}
                            )

                if screenshots_dir:
                    p = screenshots_dir / "01_before_desktop_1440.png"
                    driver.save_screenshot(str(p))
                    report["screenshots"].append(str(p))

            if w == 390 and screenshots_dir:
                p = screenshots_dir / "02_before_mobile_390.png"
                driver.save_screenshot(str(p))
                report["screenshots"].append(str(p))

        # Temporal 3-step interaction verification at 1440x900
        if interaction_clicks:
            driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 900, "deviceScaleFactor": 1, "mobile": False})
            _load_html(driver, url, html_text)
            before_txt = driver.execute_script("return document.body.innerText;")
            report["interactions"]["tested"] = True
            report["interactions"]["before_hash"] = str(hash(before_txt))

            for idx, selector in enumerate(interaction_clicks, start=1):
                el = driver.find_element(By.CSS_SELECTOR, selector)
                driver.execute_script(
                    "arguments[0].scrollIntoView({block: 'center', inline: 'nearest', behavior: 'instant'});",
                    el,
                )
                time.sleep(0.05)
                el.click()
                time.sleep(0.2)
                report["interactions"]["steps"].append(f"clicked {selector}")
                if screenshots_dir and idx == 1:
                    p = screenshots_dir / "03_during_interaction.png"
                    driver.save_screenshot(str(p))
                    report["screenshots"].append(str(p))

            after_txt = driver.execute_script("return document.body.innerText;")
            report["interactions"]["after_hash"] = str(hash(after_txt))
            report["interactions"]["mutated"] = before_txt != after_txt
            if screenshots_dir:
                p = screenshots_dir / "04_after_interaction.png"
                driver.save_screenshot(str(p))
                report["screenshots"].append(str(p))

            if not report["interactions"]["mutated"]:
                report["fail_reasons"].append("Interactive controls clicked but DOM text did not mutate")

        if report["a11y_issues"]:
            report["fail_reasons"].append(f"{len(report['a11y_issues'])} DOM accessibility issue(s)")
        if report["computed_contrast"]["wcag_failures"] > 0:
            report["fail_reasons"].append(f"{report['computed_contrast']['wcag_failures']} live WCAG contrast failure(s)")
        if report["computed_contrast"]["apca_failures"] > 0:
            report["fail_reasons"].append(f"{report['computed_contrast']['apca_failures']} live APCA contrast failure(s)")

        report["passed"] = len(report["fail_reasons"]) == 0
        return report
    finally:
        driver.quit()
        srv.shutdown()
        srv.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Real Headless Chromium 5-viewport + APCA + temporal interaction gate.")
    parser.add_argument("html_file", help="Path to HTML file to test")
    parser.add_argument("--screenshots", help="Directory to save Before/During/After PNG screenshots")
    parser.add_argument("--click", action="append", default=[], help="CSS selector to click during interaction test (repeatable)")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args(argv)

    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass
    try:
        res = run_browser_gate(
            Path(args.html_file).resolve(),
            screenshots_dir=Path(args.screenshots).resolve() if args.screenshots else None,
            interaction_clicks=args.click,
        )
    except BrowserGateDependencyError as exc:
        if args.json:
            print(json.dumps({
                "passed": False,
                "error": str(exc),
                "exit_code": MISSING_DEPENDENCY_EXIT_CODE,
            }, indent=2, ensure_ascii=False))
        else:
            print(f"browser_gate: ERROR (exit {MISSING_DEPENDENCY_EXIT_CODE}): {exc}", file=sys.stderr)
        return MISSING_DEPENDENCY_EXIT_CODE
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if res["passed"] else "FAIL"
        print(f"browser_gate: {status} ({res['file']})")
        for vp in res["viewports"]:
            print(f"  {vp['viewport']:10s} overflow={vp['overflow']} severe_errors={vp['severe_errors']}")
        cc = res["computed_contrast"]
        print(f"  Live contrast: checked={cc['checked']} wcag_fail={cc['wcag_failures']} apca_fail={cc['apca_failures']}")
        if res["interactions"]["tested"]:
            print(f"  Interaction  : mutated={res['interactions']['mutated']} steps={res['interactions']['steps']}")
        for r in res["fail_reasons"]:
            print(f"  FAIL REASON  : {r}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
