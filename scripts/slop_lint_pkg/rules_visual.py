"""Visual, CSS, Tailwind, structural, accessibility, and redesign rules."""

from __future__ import annotations

import re

from .models import Rule

VISUAL_CSS_RULES: list[Rule] = [
    # ---------------- visual (CSS) ----------------
    Rule(
        "css.gradient-text",
        "visual",
        "medium",
        "Gradient-filled text (background-clip: text).",
        "Set the headline in a solid colour. Let scale and weight do the work.",
        r"(?:-webkit-)?background-clip\s*:\s*text\b",
        scope="css",
        max_points=6,
        lang="any",
        dedupe_adjacent=True,
    ),
    Rule(
        "css.purple",
        "visual",
        "high",
        "The default AI palette: violet / purple / indigo / fuchsia / neon pink.",
        "Pick an accent from the product's world (ink, clay, moss, rust, cobalt) and use it on under 10% of the surface.",
        r"#(7c3aed|8b5cf6|a855f7|9333ea|6366f1|4f46e5|4338ca|6d28d9|7e22ce|c026d3|d946ef|e879f9|ec4899|f472b6|db2777)\b"
        r"|rgba?\(\s*(?:124\s*,\s*58\s*,\s*237|139\s*,\s*92\s*,\s*246|168\s*,\s*85\s*,\s*247|147\s*,\s*51\s*,\s*234|99\s*,\s*102\s*,\s*241|217\s*,\s*70\s*,\s*239|192\s*,\s*38\s*,\s*211|236\s*,\s*72\s*,\s*153|219\s*,\s*39\s*,\s*119)\b"
        r"|\b(violet|purple|indigo|fuchsia|pink)[- ]?(400|500|600|700)\b",
        scope="css",
        max_points=12,
        cap_findings=3,
        lang="any",
    ),
    Rule(
        "css.glass",
        "visual",
        "low",
        "Repeated frosted-glass surfaces (backdrop-filter: blur, triggers above 1 occurrence).",
        "Use solid surfaces and a 1px border. One subtle overlay/nav blur is fine; stacking glass cards erases elevation.",
        r"(?:-webkit-)?backdrop-filter\s*:\s*[^;]*blur",
        scope="css",
        count_over=1,
        max_points=6,
        lang="any",
        dedupe_adjacent=True,
    ),
    Rule(
        "css.glow",
        "visual",
        "low",
        "Diffuse neon glow shadow (0 0 >=10px blur).",
        "Shadows should describe elevation, not emit light. Use 0 1px 2px rgba(0,0,0,.08).",
        r"(?:box-shadow\s*:\s*(?!inset)[^;]*?\b0(?:px)?\s+0(?:px)?\s+(?:[1-9]\d|[1-9]\d{2,})px|drop-shadow\(\s*0(?:px)?\s+0(?:px)?\s+(?:[1-9]\d|[1-9]\d{2,})px)",
        scope="css",
        max_points=4.5,
        cap_findings=2,
        lang="any",
    ),
    Rule(
        "css.blob",
        "visual",
        "low",
        "Decorative blob / aurora / floating orb keyframes.",
        "Motion should signal state change, not decorate the background.",
        r"@keyframes\s+[\w-]*(blob|aurora|float-?orb|mesh-?bg)[\w-]*",
        scope="css",
        max_points=3,
        lang="any",
    ),
]

# Unified metadata for computed / structural / Tailwind rules so --list-rules is always complete.
COMPUTED_RULES: dict[str, tuple[str, str, str, str]] = {
    # id: (category, severity, message, hint)
    "css.radius": (
        "visual",
        "low",
        "Everything is a heavily rounded card (22-40px / rounded-3xl, triggers above 3 occurrences).",
        "Pick a radius system: 2-8px for surfaces/controls, up to 12px for cards, 999px only for small pills.",
    ),
    "css.center": (
        "visual",
        "medium",
        "Centered everything: text-align:center / text-center repeated (triggers above 5 occurrences).",
        "Left-align body copy. Centre only short standalone statements.",
    ),
    "css.outline-none": (
        "a11y",
        "medium",
        "Focus outline removed (outline: none/0) without a :focus-visible replacement.",
        "Restore keyboard visibility with :focus-visible { outline: 2px solid currentColor; outline-offset: 2px; }.",
    ),
    "css.no-reduced-motion": (
        "a11y",
        "low",
        "Motion or smooth scrolling declared without @media (prefers-reduced-motion: reduce).",
        "Wrap animations/transitions or reset them inside @media (prefers-reduced-motion: reduce).",
    ),
    "structure.h1": (
        "structure",
        "low",
        "A page needs exactly one <h1>.",
        "One <h1> states the page's job. Demote secondary display titles to <h2>.",
    ),
    "structure.title": (
        "structure",
        "high",
        "Missing or placeholder <title>.",
        "Write the title like a search result: product + outcome, under 60 characters.",
    ),
    "structure.dead-links": (
        "structure",
        "medium",
        'Dead links (href="#", empty href="", or javascript:void(0)).',
        "Link to real routes or use a <button> for JS actions. Dead links are the skeleton of a template.",
    ),
    "structure.broken-anchor": (
        "structure",
        "medium",
        "In-page anchor link points to an #id that does not exist in this document.",
        "Add the matching id attribute on the target section or fix the href typo.",
    ),
    "structure.heading-skip": (
        "structure",
        "low",
        "Heading level skipped (e.g. <h1> directly to <h3>).",
        "Step headings sequentially (h1 -> h2 -> h3) so outlines and screen readers stay clear.",
    ),
    "structure.missing-main": (
        "structure",
        "low",
        "Full HTML document lacks a <main> landmark.",
        "Wrap primary page content in <main> so assistive technologies can skip chrome.",
    ),
    "structure.missing-viewport": (
        "structure",
        "medium",
        'Full HTML document lacks <meta name="viewport">.',
        'Add <meta name="viewport" content="width=device-width, initial-scale=1"> for mobile scaling.',
    ),
    "copy.emoji": (
        "copy",
        "medium",
        "Emoji used as interface decoration.",
        "Remove emoji from headings and bullets, or use one icon family at one stroke weight.",
    ),
    "copy.question-headline": (
        "copy",
        "medium",
        "Rhetorical-question headline.",
        '"Tired of X?" or "Ready to transform?" is a template. State the outcome instead.',
    ),
    "copy.generic-cta": (
        "copy",
        "low",
        'Generic CTA label ("Get started", "Learn more", "Click here", "Submit").',
        'Name the next concrete step instead (e.g. "Build January\'s roster", "See a sample week").',
    ),
    "copy.id.generic-cta": (
        "copy",
        "low",
        'Label tombol CTA generik ("Mulai sekarang", "Pelajari lebih lanjut", "Hubungi kami").',
        'Sebutkan langkah konkretnya (mis. "Kirim jadwal bulan Januari", "Lihat contoh laporan").',
    ),
    "copy.id.mixed-register": (
        "copy",
        "high",
        'Sapaan tidak konsisten: mencampur "Anda" (formal) dan "kamu" (kasual) di halaman yang sama.',
        "Pilih satu register sapaan dan gunakan konsisten di seluruh halaman.",
    ),
    "copy.template-nav": (
        "copy",
        "medium",
        'Mystery-meat navigation ("Solutions / Platform / Resources / Company").',
        'Use literal labels from the product (e.g. "Pricing", "Sample week", "Limits", "Status").',
    ),
    "copy.em-dash-overuse": (
        "copy",
        "low",
        "Heavy em-dash pile-up across body copy.",
        "Use at most one em-dash per paragraph; break stacked clauses into clean sentences.",
    ),
    "a11y.lang": (
        "a11y",
        "low",
        "Missing or empty lang attribute on <html>.",
        'Add lang="en" (or the page\'s real BCP-47 language code). Screen readers need it.',
    ),
    "a11y.img-alt": (
        "a11y",
        "medium",
        "Image(s) missing alt attribute.",
        'Describe the image, or set alt="" explicitly if it is purely decorative.',
    ),
    "a11y.empty-control": (
        "a11y",
        "medium",
        "Link or button has no accessible name (no text, aria-label, or img alt).",
        "Add visible text or an aria-label describing what activating the control does.",
    ),
    "a11y.unlabelled-input": (
        "a11y",
        "medium",
        "Form control has no associated <label>, aria-label, or aria-labelledby.",
        'Pair inputs with <label for="id"> or provide aria-label.',
    ),
    "a11y.no-focus-visible": (
        "a11y",
        "low",
        "Custom button/link styles defined without any :focus-visible or :focus rule.",
        "Add a visible focus ring (:focus-visible) so keyboard users can track position.",
    ),
    "a11y.low-contrast": (
        "a11y",
        "medium",
        "Text color pair fails WCAG 2.1 AA contrast ratio.",
        "Darken or lighten the foreground color so normal text reaches >= 4.5:1 (large >= 3.0:1).",
    ),
}

PRESERVATION_RULES: dict[str, tuple[str, str, str, str]] = {
    "redesign.dropped-link": (
        "preservation",
        "high",
        "Real link href recorded in --before snapshot is missing after redesign.",
        "Restore the link or explicitly approve removal with --allow-drop <href>.",
    ),
    "redesign.dropped-form": (
        "preservation",
        "high",
        "Form recorded in --before snapshot is missing after redesign.",
        "Restore the <form> action/id/name or pass --allow-drop <form-key>.",
    ),
    "redesign.dropped-input": (
        "preservation",
        "high",
        "Form field (input/textarea/select) recorded in --before snapshot is missing.",
        "Restore the field name/id so backend submissions stay intact, or pass --allow-drop <key>.",
    ),
    "redesign.dropped-handler": (
        "preservation",
        "high",
        "Interactive event handler or HTMX endpoint recorded in --before snapshot is missing.",
        "Restore the handler wiring or pass --allow-drop <event=expr>.",
    ),
    "redesign.dropped-id": (
        "preservation",
        "medium",
        "Structural or referenced anchor #id recorded in --before snapshot is missing.",
        "Restore the id attribute so deep links keep working, or pass --allow-drop '#id' / --ignore-ids.",
    ),
    "redesign.dropped-heading": (
        "preservation",
        "low",
        "Heading text recorded in --before snapshot changed or was removed.",
        "Expected during copy rewrites; enforced only when --strict-headings is set.",
    ),
}

DEAD_HREF_VALUES = {"", "#", "javascript:void(0)", "javascript:void(0);", "javascript:;"}
TRACKED_HANDLERS = {
    "onclick",
    "onsubmit",
    "onchange",
    "oninput",
    "@click",
    "@submit",
    "@change",
    "@input",
    "v-on:click",
    "v-on:submit",
    "v-on:change",
    "on:click",
    "on:submit",
    "on:change",
    "hx-get",
    "hx-post",
    "hx-put",
    "hx-patch",
    "hx-delete",
}
STRUCTURAL_ID_TAGS = {
    "main",
    "section",
    "article",
    "form",
    "header",
    "footer",
    "nav",
    "aside",
    "table",
    "h1",
    "h2",
    "h3",
}


# --------------------------------------------------------------------------
# Parsing constants
# --------------------------------------------------------------------------

STYLE_BLOCK = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S | re.I)
SVG_BLOCK = re.compile(r"<svg\b[^>]*>.*?</svg>", re.S | re.I)
HTML_COMMENT = re.compile(r"<!--(.*?)-->", re.S)
CSS_COMMENT = re.compile(r"/\*(.*?)\*/", re.S)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)
HTML_TAG = re.compile(r"<html\b([^>]*)>", re.I)
DOCTYPE_RE = re.compile(r"<!doctype\s+html", re.I)
URL_CSS_RE = re.compile(r"url\(\s*['\"]?([^)'\"\s]+)['\"]?\s*\)", re.I)


def strip_script_blocks(raw_html: str) -> str:
    """Strip <script>...</script> blocks while preserving line numbers (no HTML regex)."""
    low = raw_html.lower()
    out: list[str] = []
    pos = 0
    n = len(raw_html)
    while pos < n:
        idx = low.find("<script", pos)
        if idx == -1:
            out.append(raw_html[pos:])
            break
        next_ch = low[idx + 7 : idx + 8]
        if next_ch and not (next_ch.isspace() or next_ch in ">/"):
            out.append(raw_html[pos : idx + 7])
            pos = idx + 7
            continue
        out.append(raw_html[pos:idx])
        gt = low.find(">", idx + 7)
        if gt == -1:
            out.append(raw_html[idx:])
            break
        end_idx = low.find("</script", gt + 1)
        if end_idx == -1:
            block = raw_html[idx:]
            out.append("\n" * block.count("\n"))
            break
        end_gt = low.find(">", end_idx + 8)
        if end_gt == -1:
            block = raw_html[idx:]
            out.append("\n" * block.count("\n"))
            break
        block = raw_html[idx : end_gt + 1]
        out.append("\n" * block.count("\n"))
        pos = end_gt + 1
    return "".join(out)


def find_emoji_offsets(text: str) -> list[int]:
    """Return character offsets of emoji symbols without wide regex character ranges."""
    offsets: list[int] = []
    for idx, ch in enumerate(text):
        cp = ord(ch)
        if (
            (0x1F300 <= cp <= 0x1FAFF)
            or (0x2600 <= cp <= 0x27BF)
            or (0x2B00 <= cp <= 0x2BFF)
            or (0x1F1E6 <= cp <= 0x1F1FF)
        ):
            offsets.append(idx)
    return offsets

# Threshold documentation for computed count rules (surfaced in --list-rules)
COMPUTED_THRESHOLDS: dict[str, int] = {
    "css.radius": 3,
    "css.center": 5,
}

TW_PURPLE_RE = re.compile(
    r"^(?:[\w-]+:)*(?:bg|from|via|to|text|border|ring|outline|decoration|accent|shadow)-"
    r"(?:violet|purple|indigo|fuchsia|pink)-(?:400|500|600|700)(?:/\d+)?$"
)
TW_GLASS_RE = re.compile(r"^(?:[\w-]+:)*backdrop-blur(?:-(?:md|lg|xl|2xl|3xl))?$")
TW_RADIUS_RE = re.compile(
    r"^(?:[\w-]+:)*rounded(?:-[trblxy]{1,2})?-(?:3xl|\[(?:2[2-9]|3\d|40)px\])$"
)
TW_GLOW_RE = re.compile(
    r"^(?:[\w-]+:)*(?:shadow-(?:violet|purple|indigo|fuchsia|pink|cyan)-(?:400|500|600)(?:/\d+)?|(?:drop-)?shadow-\[0(?:px)?_0(?:px)?_(?:[1-9]\d|[1-9]\d{2,})px_[^\]]+\])$"
)


CSS_EXT = {".css", ".scss", ".sass", ".less"}
HTML_EXT = {".html", ".htm", ".vue", ".svelte", ".astro"}
JSX_EXT = {".jsx", ".tsx"}
ALL_EXT = CSS_EXT | HTML_EXT | JSX_EXT
SKIP_DIRS = {
    "node_modules",
    ".git",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".astro",
    ".cache",
    "vendor",
    "coverage",
    ".venv",
    "venv",
    "__pycache__",
}


