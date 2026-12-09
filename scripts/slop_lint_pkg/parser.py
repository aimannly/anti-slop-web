"""HTML, CSS, Vue, Svelte, Astro, and JSX/TSX document parser."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path

from .models import CSS_COMMENT, SuppressionMap, TextIndex, _strip_css_comments
from .rules_visual import (
    CSS_EXT,
    DOCTYPE_RE,
    HTML_COMMENT,
    HTML_TAG,
    JSX_EXT,
    SCRIPT_BLOCK,
    STYLE_BLOCK,
    SVG_BLOCK,
    TITLE_RE,
    URL_CSS_RE,
)
from .rules_copy import ID_SIGNAL_WORDS

class _MarkupParser(HTMLParser):
    def __init__(self, skip_code: bool = True, is_vue: bool = False) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_code = skip_code
        self.is_vue = is_vue
        self.parts: list[tuple[int, str]] = []
        self.tags: list[tuple[str, dict[str, str], int]] = []
        self.headings: list[tuple[str, str, int]] = []
        self.controls: list[tuple[str, dict[str, str], str, int, bool]] = []
        self.nav_labels: list[tuple[int, list[str]]] = []
        self.ids: set[str] = set()
        self.label_fors: set[str] = set()
        self.wrapped_inputs: set[int] = set()
        self.hidden_tags: set[int] = set()
        self.labelled_link_imgs: set[int] = set()

        self._heading: list | None = None
        self._control: list | None = None
        self._nav_stack: list[tuple[int, list[str]]] = []
        self._hidden_stack: list[str] = []
        self._label_depth = 0
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        line = self.getpos()[0]
        data = {k.lower(): (v if v is not None else "") for k, v in attrs}
        self.tags.append((tag, data, line))
        tag_idx = len(self.tags) - 1

        is_hidden_self = (
            data.get("aria-hidden", "").strip().lower() == "true"
            or "hidden" in data
        )
        if is_hidden_self:
            self._hidden_stack.append(tag)
        if self._hidden_stack:
            self.hidden_tags.add(tag_idx)

        if data.get("id"):
            self.ids.add(data["id"])

        if tag in {"title", "noscript", "style", "script"} or (tag == "template" and not self.is_vue):
            self._skip_depth += 1
        elif self.skip_code and tag in {"code", "pre", "kbd", "samp"}:
            self._skip_depth += 1

        if tag == "label":
            self._label_depth += 1
            if data.get("for"):
                self.label_fors.add(data["for"])

        if tag in {"input", "textarea", "select"} and self._label_depth > 0:
            self.wrapped_inputs.add(len(self.tags) - 1)

        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._heading = [tag, line, []]

        if tag in {"a", "button"}:
            self._control = [tag, data, [], line, False]
        elif tag == "img" and self._control is not None:
            if data.get("alt", "").strip():
                self._control[4] = True
            parent_attrs = self._control[1]
            if (
                parent_attrs.get("aria-label", "").strip()
                or parent_attrs.get("aria-labelledby", "").strip()
            ):
                self.labelled_link_imgs.add(tag_idx)

        if tag == "nav":
            self._nav_stack.append((line, []))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_l = tag.lower()
        self.handle_starttag(tag_l, attrs)
        if tag_l in {"title", "noscript", "style", "script"} or (tag_l == "template" and not self.is_vue):
            self._skip_depth = max(0, self._skip_depth - 1)
        elif self.skip_code and tag_l in {"code", "pre", "kbd", "samp"}:
            self._skip_depth = max(0, self._skip_depth - 1)
        if tag_l in {"a", "button"} and self._control is not None:
            self._flush_control()
        if self._hidden_stack and self._hidden_stack[-1] == tag_l:
            self._hidden_stack.pop()

    def _flush_control(self) -> None:
        if self._control is None:
            return
        ctag, cdata, cparts, cline, has_img_alt = self._control
        ctext = re.sub(r"\s+", " ", " ".join(cparts)).strip()
        self.controls.append((ctag, cdata, ctext, cline, has_img_alt))
        if self._nav_stack and ctag == "a" and ctext:
            self._nav_stack[-1][1].append(ctext)
        self._control = None

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"title", "noscript", "style", "script"} or (tag == "template" and not self.is_vue):
            self._skip_depth = max(0, self._skip_depth - 1)
        elif self.skip_code and tag in {"code", "pre", "kbd", "samp"}:
            self._skip_depth = max(0, self._skip_depth - 1)

        if tag == "label":
            self._label_depth = max(0, self._label_depth - 1)

        if self._heading and tag == self._heading[0]:
            text = re.sub(r"\s+", " ", " ".join(self._heading[2])).strip()
            self.headings.append((self._heading[0], text, self._heading[1]))
            self._heading = None

        if self._control and tag == self._control[0]:
            self._flush_control()

        if tag == "nav" and self._nav_stack:
            self.nav_labels.append(self._nav_stack.pop())

        if self._hidden_stack and self._hidden_stack[-1] == tag:
            self._hidden_stack.pop()

    def handle_data(self, data: str) -> None:
        if not data.strip():
            return
        line = self.getpos()[0]
        if self._skip_depth == 0:
            self.parts.append((line, data))
        if self._heading is not None:
            self._heading[2].append(data)
        if self._control is not None:
            self._control[2].append(data)


def _preprocess_jsx(raw: str) -> str:
    """Convert lightweight JSX/TSX markup into HTML-parser-friendly text keeping line numbers."""
    # Strip /* ... */ comments preserving newlines
    out = CSS_COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), raw)
    # Strip full-line // comments (avoid breaking https:// inside strings)
    out = re.sub(r"(?m)^\s*//.*$", "", out)
    # Convert className="...", className='...', className={`...`} into class="..."
    out = re.sub(r"\bclassName\s*=\s*\{\s*`([^`$]*)`\s*\}", r'class="\1"', out)
    out = re.sub(r"\bclassName\s*=\s*", "class=", out)
    out = re.sub(r"\bhtmlFor\s*=\s*", "for=", out)
    # Mask TS import/type/interface header lines before return/JSX so code tokens aren't read as prose
    lines = out.splitlines()
    jsx_started = False
    cleaned_lines: list[str] = []
    for ln in lines:
        stripped = ln.strip()
        if not jsx_started and re.match(
            r"^(import\s|export\s+(type|interface|const\s+\w+\s*:\s*)|type\s+\w+\s*=|interface\s+\w+)",
            stripped,
        ):
            cleaned_lines.append("")
            continue
        if "<" in stripped and not stripped.startswith(("import ", "type ", "interface ")):
            jsx_started = True
        cleaned_lines.append(ln)
    joined = "\n".join(cleaned_lines)
    # Replace simple string-only JSX blocks outside tags: mask lines with no tags that look like JS
    result_lines: list[str] = []
    in_jsx = 0
    for ln in joined.splitlines():
        opens = len(re.findall(r"<[A-Za-z][\w.-]*(?:\s|>|/)", ln))
        closes = len(re.findall(r"</[A-Za-z][\w.-]*>|/>", ln))
        if in_jsx > 0 or opens > 0 or closes > 0:
            # Preserve React event handlers (onClick={fn} -> onclick="fn") before stripping {expr}
            def _jsx_handler(m: re.Match) -> str:
                evt = m.group(1).lower()
                body = re.sub(r"\s+", " ", m.group(2).strip()).replace('"', "'")
                return f'{evt}="{body}"'

            ln_clean = re.sub(
                r"\b(on(?:Click|Submit|Change|Input))\s*=\s*\{([^{}<>]+)\}",
                _jsx_handler,
                ln,
            )
            # Remove remaining simple {expr} except quoted string literals
            ln_clean = re.sub(r"\{\s*['\"]([^'\"]+)['\"]\s*\}", r"\1", ln_clean)
            ln_clean = re.sub(r"\{[^{}<>]*\}", " ", ln_clean)
            result_lines.append(ln_clean)
        else:
            result_lines.append("")
        in_jsx = max(0, in_jsx + opens - closes)
    return "\n".join(result_lines)


class Doc:
    def __init__(
        self,
        path: Path,
        rel: str,
        *,
        skip_code: bool = True,
        mode: str = "auto",
    ) -> None:
        self.path = path
        self.rel = rel
        self.ext = path.suffix.lower()
        self.raw = path.read_text(encoding="utf-8", errors="replace")
        self.suppressions = SuppressionMap(self.raw)
        self.text = TextIndex([])
        self.css: list[tuple[int, str]] = []  # (start_line, css_text)
        self.markup_urls: list[tuple[int, str]] = []  # (line, url_value)
        self.class_tokens: list[tuple[int, list[str]]] = []
        self.tags: list[tuple[str, dict[str, str], int]] = []
        self.headings: list[tuple[str, str, int]] = []
        self.controls: list[tuple[str, dict[str, str], str, int, bool]] = []
        self.nav_labels: list[tuple[int, list[str]]] = []
        self.ids: set[str] = set()
        self.label_fors: set[str] = set()
        self.wrapped_inputs: set[int] = set()
        self.hidden_tags: set[int] = set()
        self.labelled_link_imgs: set[int] = set()
        self.title = ""
        self.html_lang: str | None = None
        self.is_css = self.ext in CSS_EXT
        self.is_jsx = self.ext in JSX_EXT
        self.is_markup = not self.is_css
        self.is_full_document = False

        if self.is_markup:
            self._parse_markup(skip_code=skip_code, mode=mode)
        else:
            self.css.append((1, _strip_css_comments(self.raw)))
            self._collect_css_urls(1, self.css[-1][1])

        self.word_count = (
            len(re.findall(r"[A-Za-zÀ-ÿ0-9'’-]+", self.text.text))
            if self.is_markup
            else 0
        )

    def _collect_css_urls(self, start_line: int, css: str) -> None:
        for m in URL_CSS_RE.finditer(css):
            line = start_line + css[: m.start(1)].count("\n")
            self.markup_urls.append((line, m.group(1)))

    def _parse_markup(self, *, skip_code: bool, mode: str) -> None:
        raw = self.raw
        if self.ext == ".astro":
            # Strip Astro frontmatter fence `--- ... ---` preserving newlines
            m_fm = re.match(r"^---\s*\n(.*?)\n---", raw, re.S)
            if m_fm:
                raw = ("\n" * m_fm.group(0).count("\n")) + raw[m_fm.end() :]

        if self.is_jsx:
            cleaned = _preprocess_jsx(raw)
        else:
            # Detect full document vs component fragment
            has_doc_tag = bool(
                DOCTYPE_RE.search(raw)
                or HTML_TAG.search(raw)
                or re.search(r"<(head|body)\b", raw, re.I)
            )
            if mode == "document":
                self.is_full_document = True
            elif mode == "component":
                self.is_full_document = False
            else:
                if self.ext in {".vue", ".svelte"}:
                    self.is_full_document = False
                else:
                    self.is_full_document = has_doc_tag

            m_title = TITLE_RE.search(raw)
            if m_title:
                self.title = re.sub(r"\s+", " ", m_title.group(1)).strip()

            m_html = HTML_TAG.search(raw)
            if m_html and "lang=" in m_html.group(1).lower():
                lang = re.search(r"lang\s*=\s*[\"']([^\"']*)[\"']", m_html.group(1), re.I)
                if lang and lang.group(1).strip():
                    self.html_lang = lang.group(1).strip()

            for m_style in STYLE_BLOCK.finditer(raw):
                start_line = raw[: m_style.start(1)].count("\n") + 1
                stripped_css = _strip_css_comments(m_style.group(1))
                self.css.append((start_line, stripped_css))
                self._collect_css_urls(start_line, stripped_css)

            cleaned = STYLE_BLOCK.sub(lambda m: "\n" * m.group(0).count("\n"), raw)
            cleaned = SCRIPT_BLOCK.sub(lambda m: "\n" * m.group(0).count("\n"), cleaned)
            cleaned = SVG_BLOCK.sub(lambda m: "\n" * m.group(0).count("\n"), cleaned)
            cleaned = HTML_COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), cleaned)

        if self.is_jsx and mode == "document":
            self.is_full_document = True

        parser = _MarkupParser(skip_code=skip_code, is_vue=(self.ext == ".vue"))
        try:
            parser.feed(cleaned)
            parser.close()
        except Exception:
            pass

        self.text = TextIndex(parser.parts)
        self.tags = parser.tags
        self.headings = parser.headings
        self.controls = parser.controls
        self.nav_labels = parser.nav_labels
        self.ids = parser.ids
        self.label_fors = parser.label_fors
        self.wrapped_inputs = parser.wrapped_inputs
        self.hidden_tags = parser.hidden_tags
        self.labelled_link_imgs = parser.labelled_link_imgs

        for tag, attrs, line in parser.tags:
            style = attrs.get("style")
            if style:
                stripped = _strip_css_comments(style)
                self.css.append((line, stripped))
                self._collect_css_urls(line, stripped)
            cls = attrs.get("class")
            if cls:
                tokens = [t for t in cls.split() if t]
                if tokens:
                    self.class_tokens.append((line, tokens))
            for attr_name in ("src", "srcset", "poster", "data-src", "data-bg"):
                val = attrs.get(attr_name)
                if val:
                    self.markup_urls.append((line, val))

    def active_languages(self, lang_setting: str) -> set[str]:
        if lang_setting == "all":
            return {"en", "id", "any"}
        if lang_setting == "en":
            return {"en", "any"}
        if lang_setting == "id":
            return {"id", "any"}
        # auto: always include en + any; activate id when html lang="id..." or Indonesian words appear
        langs = {"en", "any"}
        if self.html_lang and self.html_lang.lower().startswith("id"):
            langs.add("id")
        elif len(ID_SIGNAL_WORDS.findall(self.text.text)) >= 3:
            langs.add("id")
        return langs


# --------------------------------------------------------------------------
# Analysis
# --------------------------------------------------------------------------


