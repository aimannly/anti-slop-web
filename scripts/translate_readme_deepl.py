#!/usr/bin/env python3
"""Translate README.md into docs/i18n/README.<locale>.md using the DeepL API.

Zero-dependency Python 3.11+ utility that protects Markdown structure, fenced
code blocks (including Mermaid), inline code, badge rows, HTML tags, URLs, and
technical identifiers via DeepL XML tag handling (`tag_handling="xml"`,
`ignore_tags=["keep"]`).

Free API keys ending in `:fx` automatically route to
`https://api-free.deepl.com/v2/translate`; Pro keys route to
`https://api.deepl.com/v2/translate`.

The API key is read from `DEEPL_API_KEY` (or `--api-key-env`) and is never
printed or written to disk.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request
from typing import Callable, Dict, List, Optional, Sequence, Tuple

VERSION = "3.0.1"

FREE_API_URL = "https://api-free.deepl.com/v2/translate"
PRO_API_URL = "https://api.deepl.com/v2/translate"

# DeepL /v2/translate enforces max 50 texts and max 128 KiB request body.
MAX_BATCH_TEXTS = 40
MAX_BATCH_BYTES = 90 * 1024

DEFAULT_LOCALES: Dict[str, Tuple[str, str]] = {
    # repo_locale: (deepl_target_lang, native_label)
    "id": ("ID", "Bahasa Indonesia"),
    "zh-CN": ("ZH-HANS", "简体中文"),
    "ja": ("JA", "日本語"),
    "es": ("ES", "Español"),
    "ko": ("KO", "한국어"),
}

DEFAULT_CONTEXT = (
    "Technical GitHub README for anti-slop-web, an open-source AI agent skill, "
    "zero-dependency Python website linter, WCAG 2.1 contrast auditor, custom "
    "SVG icon set, and Vercel deployment tool. Keep tone clear, concise, and "
    "idiomatic for software engineers. Never alter <keep> placeholders."
)

# Brand names, identifiers, and fixed terms preserved verbatim during translation.
PROTECTED_TERMS: Tuple[str, ...] = (
    "anti-slop-web",
    "GitHub Code Scanning",
    "GitHub Actions",
    "GitHub Copilot",
    "Create React App",
    "Claude Code",
    "Codex CLI",
    "Agent Skills",
    "WCAG 2.1 AA",
    "WCAG 2.1",
    "WCAG AA",
    "SvelteKit",
    "Tailwind CSS",
    "Tailwind",
    "Next.js",
    "OpenCode",
    "Windsurf",
    "Vercel",
    "NotaBengkel",
    "HookLog",
    "Warm Paper & Moss",
    "Limestone & Terracotta",
    "Cool Chalk & Cobalt",
    "Kit A",
    "Kit B",
    "Kit C",
    "Lorem ipsum",
    "currentColor",
    "SKILL.md",
    "DESIGN.md",
    "OWNER",
    "SARIF",
    "HTMX",
    "CSRF",
    "JSON-LD",
)

_FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})")
_PURE_HTML_LINE_RE = re.compile(
    r"^\s*</?(?:div|details|p|br|hr|img|sub|h1|picture|source)(?:\s+[^>]*)?>\s*$", re.IGNORECASE
)
_TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$")
_HR_RE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")
_BADGE_LINE_RE = re.compile(
    r"^\s*\[!\[[^\]]*\]\(https?://img\.shields\.io/[^)]+\)\]\([^)]+\)\s*$"
)
_LANG_SWITCHER_RE = re.compile(r"(?:\*\*English\*\*|<strong>English</strong>)\s*·\s*(?:\[Bahasa Indonesia\]|<a\s+href=\"[^\"]*README\.id\.md\">Bahasa Indonesia</a>)")
_HEADING_PREFIX_RE = re.compile(r"^(\s*#{1,6}\s+)(.*)$")
_LIST_PREFIX_RE = re.compile(r"^(\s*(?:[-*+]|\d+\.)\s+(?:\[[ xX]\]\s+)?)(.*)$")
_QUOTE_PREFIX_RE = re.compile(r"^(\s*>\s+)(.*)$")
_QUICK_NAV_LINE_RE = re.compile(r"^\s*\[[^\]]+\]\(#[^)]+\)(?:\s*·\s*\[[^\]]+\]\(#[^)]+\))+\s*$")

_INLINE_CODE_RE = re.compile(r"(`+)([^`]|(?!(?<!`)\1(?!`))`)*?\1")
_HTML_TAG_RE = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s+[^<>]*)?/?>")
_HTML_ENTITY_RE = re.compile(r"&(?:#\d+|#x[0-9A-Fa-f]+|[A-Za-z][A-Za-z0-9]+);")
_MD_LINK_TARGET_RE = re.compile(r"(\]\()([^)\s]+(?:\s+\"[^\"]*\")?)(\))")
_AUTOLINK_RE = re.compile(r"https?://[^\s<>)\]]+")
_KEEP_TAG_RE = re.compile(r"<keep>(\d+)</keep>")

_PROTECTED_TERMS_RE = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:"
    + "|".join(re.escape(t) for t in sorted(PROTECTED_TERMS, key=len, reverse=True))
    + r")(?![A-Za-z0-9_.-])"
)


def resolve_api_url(api_key: str, override_url: Optional[str] = None) -> str:
    """Return DeepL Free endpoint for `:fx` keys, Pro endpoint otherwise."""
    if override_url:
        return override_url.rstrip("/")
    if api_key.strip().endswith(":fx"):
        return FREE_API_URL
    return PRO_API_URL


def _safe_relpath(path: pathlib.Path | str, start: pathlib.Path | str) -> str:
    """Cross-drive safe os.path.relpath (Windows C: vs E: raises ValueError)."""
    try:
        return os.path.relpath(path, start)
    except ValueError:
        return str(pathlib.Path(path).resolve())


def rebase_relative_target(
    target: str, source_dir: pathlib.Path, output_dir: pathlib.Path
) -> str:
    """Rebase a relative Markdown/HTML path when writing into a subdirectory."""
    stripped = target.strip()
    if (
        not stripped
        or stripped.startswith(("http://", "https://", "mailto:", "#", "data:"))
    ):
        return target
    path_part, sep, frag = stripped.partition("#")
    if not path_part:
        return target
    abs_target = (source_dir / path_part).resolve()
    rel = _safe_relpath(abs_target, output_dir.resolve()).replace(os.sep, "/")
    return rel + (sep + frag if sep else "")


def rebase_document_links(
    text: str, source_dir: pathlib.Path, output_dir: pathlib.Path
) -> str:
    """Rebase relative Markdown and HTML href/src paths outside fenced code."""
    if source_dir.resolve() == output_dir.resolve():
        return text

    def _md_sub(match: re.Match[str]) -> str:
        raw = match.group(2)
        parts = raw.split(None, 1)
        rebased = rebase_relative_target(parts[0], source_dir, output_dir)
        suffix = (" " + parts[1]) if len(parts) > 1 else ""
        return match.group(1) + rebased + suffix + match.group(3)

    def _html_sub(match: re.Match[str]) -> str:
        prefix, val, quote = match.group(1), match.group(2), match.group(3)
        return prefix + rebase_relative_target(val, source_dir, output_dir) + quote

    html_attr_re = re.compile(r'(\b(?:href|src)=")([^"]+)(")')
    out_lines: List[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in text.splitlines(keepends=True):
        m_fence = _FENCE_RE.match(line)
        if m_fence:
            marker = m_fence.group(2)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
            continue
        updated = _MD_LINK_TARGET_RE.sub(_md_sub, line)
        updated = html_attr_re.sub(_html_sub, updated)
        out_lines.append(updated)
    return "".join(out_lines)


def build_language_switcher(
    active_locale: str,
    locales: Sequence[Tuple[str, str]],
    source_path: pathlib.Path,
    output_dir: pathlib.Path,
) -> str:
    """Build the top language switcher line with the active locale in bold."""
    en_rel = _safe_relpath(source_path.resolve(), output_dir.resolve()).replace(
        os.sep, "/"
    )
    items = ["[English](" + en_rel + ")"]
    for loc, label in locales:
        if loc == active_locale:
            items.append("**" + label + "**")
        else:
            items.append("[" + label + "](README." + loc + ".md)")
    return " · ".join(items)


def mask_inline(text: str) -> Tuple[str, List[str]]:
    """Replace non-translatable inline tokens with DeepL `<keep>N</keep>` tags.

    Plain text between tokens is XML-escaped so DeepL's strict XML tag parser
    never fails on literal `&`, `<`, or `>`.
    """
    tokens: List[str] = []
    # Use private-use sentinel characters during staged regex replacement so
    # earlier placeholders cannot be matched by later patterns or XML-escaped.
    sentinel_open = "\ue000"
    sentinel_close = "\ue001"

    def _stash(value: str) -> str:
        idx = len(tokens)
        tokens.append(value)
        return f"{sentinel_open}{idx}{sentinel_close}"

    def _stash_match(match: re.Match[str]) -> str:
        return _stash(match.group(0))

    working = text
    # Mask inline code spans FIRST so HTML comments/tags inside backticks never nest tokens.
    working = _INLINE_CODE_RE.sub(_stash_match, working)
    # Mask HTML comments linearly (supports both --> and --!> without HTML regex)
    comment_parts: List[str] = []
    pos = 0
    while pos < len(working):
        c_start = working.find("<!--", pos)
        if c_start == -1:
            comment_parts.append(working[pos:])
            break
        comment_parts.append(working[pos:c_start])
        end_std = working.find("-->", c_start + 4)
        end_bang = working.find("--!>", c_start + 4)
        candidates = [x for x in ((end_std + 3 if end_std != -1 else -1), (end_bang + 4 if end_bang != -1 else -1)) if x != -1]
        if not candidates:
            comment_parts.append(working[c_start:])
            break
        c_end = min(candidates)
        comment_parts.append(_stash(working[c_start:c_end]))
        pos = c_end
    working = "".join(comment_parts)
    working = _HTML_TAG_RE.sub(_stash_match, working)
    # Lock link targets while keeping link display text translatable.
    working = _MD_LINK_TARGET_RE.sub(
        lambda m: "]" + _stash("(" + m.group(2) + ")"), working
    )
    working = _AUTOLINK_RE.sub(_stash_match, working)
    working = _HTML_ENTITY_RE.sub(_stash_match, working)
    working = _PROTECTED_TERMS_RE.sub(_stash_match, working)
    # Also keep exact score ratios & markdown bold/italic markers intact where adjacent
    working = re.sub(r"\*{1,2}|_{2}", _stash_match, working)

    escaped = html.escape(working, quote=False)
    sentinel_re = re.compile(re.escape(sentinel_open) + r"(\d+)" + re.escape(sentinel_close))
    xml_ready = sentinel_re.sub(lambda m: f"<keep>{m.group(1)}</keep>", escaped)
    return xml_ready, tokens


def unmask_inline(xml_text: str, tokens: Sequence[str]) -> Tuple[str, List[str]]:
    """Restore `<keep>N</keep>` placeholders and unescape XML entities.

    Returns `(restored_text, warnings)`.
    """
    warnings: List[str] = []
    seen: List[int] = []

    def _restore(match: re.Match[str]) -> str:
        idx = int(match.group(1))
        if idx < 0 or idx >= len(tokens):
            warnings.append(f"Unexpected placeholder index <keep>{idx}</keep>")
            return match.group(0)
        seen.append(idx)
        return f"\ue002{idx}\ue003"

    replaced = _KEEP_TAG_RE.sub(_restore, xml_text)
    unescaped = html.unescape(replaced)
    for idx, val in enumerate(tokens):
        unescaped = unescaped.replace(f"\ue002{idx}\ue003", val)

    expected = set(range(len(tokens)))
    missing = sorted(expected - set(seen))
    if missing:
        warnings.append(f"Missing placeholder(s) after translation: {missing}")
    if len(seen) != len(set(seen)):
        warnings.append("Duplicate placeholder(s) detected after translation")
    return unescaped, warnings


class Segment:
    """Represents one line slice extracted from Markdown for translation."""

    def __init__(self, line_index: int, prefix: str, xml_text: str, tokens: List[str], suffix: str = "") -> None:
        self.line_index = line_index
        self.prefix = prefix
        self.xml_text = xml_text
        self.tokens = tokens
        self.suffix = suffix


def _has_translatable_letters(xml_text: str) -> bool:
    stripped = _KEEP_TAG_RE.sub("", xml_text)
    return bool(re.search(r"[A-Za-z]{2,}", stripped))


def extract_segments(markdown_text: str) -> Tuple[List[str], List[Segment]]:
    """Split Markdown lines into preserved raw lines and translatable segments."""
    raw_lines = markdown_text.splitlines()
    segments: List[Segment] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for idx, line in enumerate(raw_lines):
        m_fence = _FENCE_RE.match(line)
        if m_fence:
            marker = m_fence.group(2)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            continue
        if in_fence:
            continue
        if (
            not line.strip()
            or _HR_RE.match(line)
            or _TABLE_SEP_RE.match(line)
            or _PURE_HTML_LINE_RE.match(line)
            or _BADGE_LINE_RE.match(line)
            or _LANG_SWITCHER_RE.search(line)
            or _QUICK_NAV_LINE_RE.match(line)
        ):
            continue

        # Table rows: keep pipe structure fixed by translating cell by cell.
        if line.lstrip().startswith("|") and line.rstrip().endswith("|"):
            # Split outside inline code by temporarily protecting backticks.
            cells = line.strip().strip("|").split("|")
            # Split cell-by-cell only when no inline code span contains an unbalanced pipe.
            if all(c.count("`") % 2 == 0 for c in cells):
                # Store each table cell as its own segment tagged via prefix marker.
                for c_idx, cell in enumerate(cells):
                    lead_ws = cell[: len(cell) - len(cell.lstrip())]
                    trail_ws = cell[len(cell.rstrip()) :]
                    inner = cell.strip()
                    if not inner:
                        continue
                    c_xml, c_tokens = mask_inline(inner)
                    if not _has_translatable_letters(c_xml):
                        continue
                    segments.append(
                        Segment(
                            line_index=idx,
                            prefix=f"__CELL__:{c_idx}:{len(cells)}:{lead_ws}",
                            xml_text=c_xml,
                            tokens=c_tokens,
                            suffix=trail_ws,
                        )
                    )
                continue

        prefix = ""
        body = line
        for pattern in (_HEADING_PREFIX_RE, _LIST_PREFIX_RE, _QUOTE_PREFIX_RE):
            m = pattern.match(line)
            if m:
                prefix = m.group(1)
                body = m.group(2)
                break

        xml_body, tokens = mask_inline(body)
        if not _has_translatable_letters(xml_body):
            continue
        segments.append(Segment(idx, prefix, xml_body, tokens))

    return raw_lines, segments


def apply_translations(
    raw_lines: Sequence[str],
    segments: Sequence[Segment],
    translated_xml: Sequence[str],
) -> Tuple[str, List[str]]:
    """Reassemble Markdown from translated XML segments and report warnings."""
    out = list(raw_lines)
    all_warnings: List[str] = []
    table_updates: Dict[int, List[str]] = {}

    for seg, tx in zip(segments, translated_xml):
        restored, warns = unmask_inline(tx, seg.tokens)
        if warns:
            for w in warns:
                all_warnings.append(f"line {seg.line_index + 1}: {w}")
            # Fall back to exact source slice on placeholder corruption so Markdown never breaks.
            restored, _ = unmask_inline(seg.xml_text, seg.tokens)

        if seg.prefix.startswith("__CELL__:"):
            parts = seg.prefix.split(":", 3)
            c_idx = int(parts[1])
            lead_ws = parts[3]
            if seg.line_index not in table_updates:
                table_updates[seg.line_index] = raw_lines[seg.line_index].strip().strip("|").split("|")
            # Escape stray unescaped pipes returned by translator inside table cells.
            safe_cell = restored.replace("|", "\\|")
            table_updates[seg.line_index][c_idx] = lead_ws + safe_cell + seg.suffix
        else:
            out[seg.line_index] = seg.prefix + restored + seg.suffix

    for line_idx, cells in table_updates.items():
        indent = raw_lines[line_idx][: len(raw_lines[line_idx]) - len(raw_lines[line_idx].lstrip())]
        out[line_idx] = indent + "|" + "|".join(cells) + "|"

    return "\n".join(out) + "\n", all_warnings


def chunk_batches(
    texts: Sequence[str],
    max_items: int = MAX_BATCH_TEXTS,
    max_bytes: int = MAX_BATCH_BYTES,
) -> List[List[str]]:
    """Split text array into DeepL-safe batches (<= max_items and <= max_bytes)."""
    batches: List[List[str]] = []
    current: List[str] = []
    current_bytes = 256  # JSON overhead allowance

    for item in texts:
        item_bytes = len(json.dumps(item, ensure_ascii=False).encode("utf-8")) + 2
        if item_bytes > max_bytes:
            raise ValueError(
                f"Single Markdown segment exceeds batch byte limit ({item_bytes} > {max_bytes})."
            )
        if current and (len(current) >= max_items or current_bytes + item_bytes > max_bytes):
            batches.append(current)
            current = []
            current_bytes = 256
        current.append(item)
        current_bytes += item_bytes

    if current:
        batches.append(current)
    return batches


def call_deepl_api(
    texts: Sequence[str],
    target_lang: str,
    api_key: str,
    api_url: str,
    *,
    source_lang: str = "EN",
    formality: str = "default",
    model_type: str = "prefer_quality_optimized",
    context: str = DEFAULT_CONTEXT,
    glossary_id: Optional[str] = None,
    retries: int = 3,
    timeout: int = 45,
) -> Tuple[List[str], int]:
    """Call DeepL POST /v2/translate and return `(translated_texts, billed_chars)`."""
    payload: Dict[str, object] = {
        "text": list(texts),
        "target_lang": target_lang,
        "source_lang": source_lang,
        "tag_handling": "xml",
        "ignore_tags": ["keep"],
        "preserve_formatting": True,
        "split_sentences": "nonewlines",
        "show_billed_characters": True,
    }
    if formality and formality != "default":
        payload["formality"] = formality
    if model_type:
        payload["model_type"] = model_type
    if context:
        payload["context"] = context
    if glossary_id:
        payload["glossary_id"] = glossary_id

    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Authorization": f"DeepL-Auth-Key {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": f"anti-slop-web-deepl/{VERSION}",
    }

    last_err: Optional[Exception] = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(api_url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            translations = data.get("translations", [])
            if len(translations) != len(texts):
                raise RuntimeError(
                    f"DeepL returned {len(translations)} item(s), expected {len(texts)}."
                )
            out_texts = [item["text"] for item in translations]
            billed = sum(int(item.get("billed_characters", 0)) for item in translations)
            return out_texts, billed
        except urllib.error.HTTPError as exc:
            err_body = ""
            try:
                err_body = exc.read().decode("utf-8", errors="replace").strip()
            except Exception:
                pass
            # Never leak credentials in error text.
            safe_body = err_body.replace(api_key, "[REDACTED]") if api_key else err_body
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(2 ** attempt)
                last_err = RuntimeError(f"DeepL HTTP {exc.code}: {safe_body}")
                continue
            raise RuntimeError(f"DeepL HTTP {exc.code}: {safe_body}") from None
        except urllib.error.URLError as exc:
            if attempt < retries:
                time.sleep(2 ** attempt)
                last_err = RuntimeError(f"Network error contacting DeepL: {exc.reason}")
                continue
            raise RuntimeError(f"Network error contacting DeepL: {exc.reason}") from None

    assert last_err is not None
    raise last_err


def parse_locale_specs(raw_specs: Optional[Sequence[str]]) -> List[Tuple[str, str, str]]:
    """Parse `--langs` entries into `(repo_locale, deepl_code, label)` tuples."""
    if not raw_specs:
        return [
            (loc, code, label) for loc, (code, label) in DEFAULT_LOCALES.items()
        ]
    parsed: List[Tuple[str, str, str]] = []
    for spec in raw_specs:
        if ":" in spec:
            loc, code = spec.split(":", 1)
            loc = loc.strip()
            code = code.strip().upper()
            label = DEFAULT_LOCALES[loc][1] if loc in DEFAULT_LOCALES else loc
            parsed.append((loc, code, label))
        elif spec in DEFAULT_LOCALES:
            code, label = DEFAULT_LOCALES[spec]
            parsed.append((spec, code, label))
        else:
            raise ValueError(
                f"Unknown locale '{spec}'. Use one of {sorted(DEFAULT_LOCALES)} or 'locale:DEEPL_CODE' (e.g. 'fr:FR')."
            )
    return parsed


def translate_readme_for_locale(
    source_path: pathlib.Path,
    output_path: pathlib.Path,
    locale: str,
    target_lang: str,
    all_locales: Sequence[Tuple[str, str]],
    *,
    translator_fn: Callable[[Sequence[str], str], Tuple[List[str], int]],
    dry_run: bool = False,
) -> Dict[str, object]:
    """Translate a single README locale and optionally write it to disk."""
    source_text = source_path.read_text(encoding="utf-8")
    raw_lines, segments = extract_segments(source_text)
    xml_inputs = [seg.xml_text for seg in segments]
    batches = chunk_batches(xml_inputs)

    translated_xml: List[str] = []
    billed_chars = 0
    estimated_chars = sum(len(_KEEP_TAG_RE.sub("", s)) for s in xml_inputs)
    total_tokens = sum(len(seg.tokens) for seg in segments)

    if dry_run:
        translated_xml = list(xml_inputs)
    else:
        for batch in batches:
            batch_out, batch_billed = translator_fn(batch, target_lang)
            translated_xml.extend(batch_out)
            billed_chars += batch_billed

    rebuilt, warnings = apply_translations(raw_lines, segments, translated_xml)

    # Rebase relative links & image paths for docs/i18n/ BEFORE inserting the switcher
    # (which already uses paths relative to output_path.parent).
    rebased_text = rebase_document_links(
        rebuilt, source_path.parent, output_path.parent
    )

    # Rewrite language switcher bar to highlight the active locale.
    switcher_line = build_language_switcher(
        locale, all_locales, source_path, output_path.parent
    )
    final_lines: List[str] = []
    for line in rebased_text.splitlines():
        if _LANG_SWITCHER_RE.search(line):
            final_lines.append(switcher_line)
        else:
            final_lines.append(line)
    final_text = "\n".join(final_lines) + "\n"

    if dry_run:
        # Verify lossless round-trip on the un-rebased, un-switched text.
        if rebuilt != source_text:
            warnings.append("Dry-run round-trip differed from original README.md")
    else:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(final_text, encoding="utf-8")

    return {
        "locale": locale,
        "target_lang": target_lang,
        "output": str(output_path),
        "segments": len(segments),
        "batches": len(batches),
        "protected_tokens": total_tokens,
        "estimated_translatable_chars": estimated_chars,
        "billed_characters": billed_chars if not dry_run else 0,
        "warnings": warnings,
        "written": not dry_run,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Translate README.md into docs/i18n/README.<locale>.md via DeepL API "
            "while protecting Markdown structure, code blocks, badges, and URLs."
        )
    )
    parser.add_argument(
        "--source",
        default="README.md",
        help="Path to the canonical English README.md (default: README.md).",
    )
    parser.add_argument(
        "--out-dir",
        default="docs/i18n",
        help="Output directory for translated READMEs (default: docs/i18n).",
    )
    parser.add_argument(
        "--langs",
        nargs="+",
        help=(
            "Target locales to translate (default: id zh-CN ja es ko). "
            "Pass custom mappings as locale:DEEPL_CODE, e.g. fr:FR de:DE pt-BR:PT-BR."
        ),
    )
    parser.add_argument(
        "--source-lang",
        default="EN",
        help="Source language code passed to DeepL (default: EN).",
    )
    parser.add_argument(
        "--formality",
        default="default",
        choices=("default", "more", "less", "prefer_more", "prefer_less"),
        help="DeepL formality setting (default: default; prefer_* safely falls back).",
    )
    parser.add_argument(
        "--model-type",
        default="prefer_quality_optimized",
        choices=("prefer_quality_optimized", "quality_optimized", "latency_optimized"),
        help="DeepL translation model type (default: prefer_quality_optimized).",
    )
    parser.add_argument(
        "--glossary-id",
        default=None,
        help="Optional DeepL glossary ID (only use when translating one matching language).",
    )
    parser.add_argument(
        "--context",
        default=DEFAULT_CONTEXT,
        help="Optional unbilled context hint passed to DeepL.",
    )
    parser.add_argument(
        "--api-key-env",
        default="DEEPL_API_KEY",
        help="Environment variable storing the DeepL API key (default: DEEPL_API_KEY).",
    )
    parser.add_argument(
        "--api-url",
        default=None,
        help="Override DeepL translate endpoint URL (auto-detected from key suffix by default).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run masking, batching, and lossless round-trip checks offline without calling DeepL.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit summary report as JSON.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {VERSION}",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    source_path = pathlib.Path(args.source)
    if not source_path.is_file():
        print(f"Error: source file not found: {source_path}", file=sys.stderr)
        return 2

    try:
        locale_specs = parse_locale_specs(args.langs)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.glossary_id and len(locale_specs) > 1:
        print(
            "Error: --glossary-id applies to one target language pair; pass a single --langs value.",
            file=sys.stderr,
        )
        return 2

    api_key = os.environ.get(args.api_key_env, "").strip()
    if not args.dry_run and not api_key:
        print(
            "Error: DeepL API key environment variable is not set. Export your DeepL API key or pass --dry-run.",
            file=sys.stderr,
        )
        return 2

    api_url = resolve_api_url(api_key or "demo:fx", args.api_url)
    out_dir = pathlib.Path(args.out_dir)

    # Preserve canonical switcher order for built-in locales, plus any extra requested.
    switcher_locales: List[Tuple[str, str]] = [
        (loc, label) for loc, (_, label) in DEFAULT_LOCALES.items()
    ]
    known = {loc for loc, _ in switcher_locales}
    for loc, _, label in locale_specs:
        if loc not in known:
            switcher_locales.append((loc, label))
            known.add(loc)

    def _translator(batch: Sequence[str], target_lang: str) -> Tuple[List[str], int]:
        return call_deepl_api(
            batch,
            target_lang,
            api_key,
            api_url,
            source_lang=args.source_lang,
            formality=args.formality,
            model_type=args.model_type,
            context=args.context,
            glossary_id=args.glossary_id,
        )

    results: List[Dict[str, object]] = []
    had_warning = False
    for loc, target_lang, _ in locale_specs:
        out_path = out_dir / f"README.{loc}.md"
        try:
            res = translate_readme_for_locale(
                source_path,
                out_path,
                loc,
                target_lang,
                switcher_locales,
                translator_fn=_translator,
                dry_run=args.dry_run,
            )
        except Exception as exc:
            print(f"Error translating {loc} ({target_lang}): {exc}", file=sys.stderr)
            return 1
        if res["warnings"]:
            had_warning = True
        results.append(res)

    summary = {
        "version": VERSION,
        "mode": "dry-run" if args.dry_run else "live",
        "source": str(source_path),
        "endpoint": api_url,
        "total_estimated_chars": sum(int(r["estimated_translatable_chars"]) for r in results),
        "total_billed_chars": sum(int(r["billed_characters"]) for r in results),
        "results": results,
    }

    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        mode_tag = "DRY-RUN" if args.dry_run else "TRANSLATED"
        print(f"anti-slop-web DeepL helper {VERSION} [{mode_tag}] -> {api_url}")
        for r in results:
            warns = r["warnings"]
            status = "WARN" if warns else "OK"
            chars = (
                f"~{r['estimated_translatable_chars']} chars"
                if args.dry_run
                else f"{r['billed_characters']} billed chars"
            )
            print(
                f"  [{status}] {r['locale']:<6} ({r['target_lang']:<7}) "
                f"-> {r['output']} | {r['segments']} segments, {r['batches']} batch(es), "
                f"{r['protected_tokens']} protected tokens, {chars}"
            )
            for w in warns:
                print(f"         ! {w}")
        if args.dry_run:
            print(
                f"Estimated total across {len(results)} locale(s): "
                f"~{summary['total_estimated_chars']} translatable chars (0 billed)."
            )
        else:
            print(f"Total DeepL billed characters: {summary['total_billed_chars']}")

    return 1 if (args.dry_run and had_warning) else 0


if __name__ == "__main__":
    raise SystemExit(main())
