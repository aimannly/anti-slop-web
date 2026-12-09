"""Rule evaluators (text, markup, CSS/Tailwind, whole-document) and scoring."""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import token_contrast  # type: ignore
except ImportError:  # pragma: no cover
    _SCRIPTS_DIR = Path(__file__).resolve().parent.parent
    if str(_SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(_SCRIPTS_DIR))
    try:
        import token_contrast  # type: ignore
    except ImportError:
        token_contrast = None  # type: ignore

from .models import (
    CATEGORY_CAP,
    GRADE_BANDS,
    SEVERITY_ORDER,
    SEVERITY_POINTS,
    Finding,
    Rule,
    _rule_matches_pattern,
)
from .parser import Doc
from .rules_copy import (
    COPY_AND_PROOF_RULES,
    GENERIC_CTA_EN,
    GENERIC_CTA_ID,
    ID_SIGNAL_WORDS,
    MYSTERY_NAV_LABELS,
    PLACEHOLDER_TITLES,
)
from .rules_visual import (
    COMPUTED_RULES,
    DEAD_HREF_VALUES,
    EMOJI_RE,
    URL_CSS_RE,
    TW_GLASS_RE,
    TW_GLOW_RE,
    TW_PURPLE_RE,
    TW_RADIUS_RE,
    VISUAL_CSS_RULES,
)

RULES: list[Rule] = [*COPY_AND_PROOF_RULES, *VISUAL_CSS_RULES]

def _excerpt(s: str, limit: int = 90) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= limit else s[: limit - 1] + "…"


def _sev_points(severity: str, overrides: dict[str, str], rule_id: str) -> tuple[str, float]:
    eff_sev = overrides.get(rule_id, severity)
    if eff_sev not in SEVERITY_POINTS:
        eff_sev = severity
    return eff_sev, SEVERITY_POINTS[eff_sev]


def _add(
    findings: list[Finding],
    doc: Doc,
    rule_id: str,
    category: str,
    severity: str,
    message: str,
    hint: str,
    line: int,
    excerpt: str,
    points: float | None = None,
    *,
    overrides: dict[str, str] | None = None,
) -> None:
    eff_sev, base_pts = _sev_points(severity, overrides or {}, rule_id)
    findings.append(
        Finding(
            rule=rule_id,
            category=category,
            severity=eff_sev,
            file=doc.rel,
            line=max(line, 1),
            excerpt=_excerpt(excerpt),
            message=message,
            hint=hint,
            points=points if points is not None else base_pts,
        )
    )


def _add_computed(
    findings: list[Finding],
    doc: Doc,
    rule_id: str,
    line: int,
    excerpt: str,
    points: float | None = None,
    *,
    overrides: dict[str, str] | None = None,
) -> None:
    cat, sev, msg, hint = COMPUTED_RULES[rule_id]
    _add(findings, doc, rule_id, cat, sev, msg, hint, line, excerpt, points, overrides=overrides)



_PROOF_SOURCE_GUARD = re.compile(
    r"(?:\b20\d\d\b|\bQ[1-4]\s+20\d\d\b|\bsince\s+\d{4}\b|\bas\s+of\s+|\b(?:annual\s+report|survey|census|audit|source:|status\s+page)\b|\bincluding\s+[A-Z][a-z]+|https?://)",
    re.I,
)
_SPEED_METRIC_GUARD = re.compile(
    r"(?:\b\d+(?:\.\d+)?\s*(?:ms|µs|us|ns|fps|mb/s|gb/s|req/s|ops/s|rps|qps)\b|\bp9[059]\b)",
    re.I,
)
_SECURITY_STD_GUARD = re.compile(
    r"(?:\bSOC\s*2\b|\bISO\s*27001\b|\bAES-?(?:128|256)\b|\bTLS\s*1\.[23]\b|\bHIPAA\b|\bPCI[-\s]?DSS\b|\bFedRAMP\b|\bFIPS\s*140\b)",
    re.I,
)


def _containing_sentence(text: str, start: int, end: int) -> str:
    left = max(text.rfind("\n", 0, start), text.rfind(".", 0, start), text.rfind("!", 0, start), text.rfind("?", 0, start))
    right_candidates = [pos for ch in ("\n", ".", "!", "?") if (pos := text.find(ch, end)) != -1]
    right = min(right_candidates) if right_candidates else len(text)
    return text[left + 1 : right]



_LABEL_COMPANY_NAME_RE = re.compile(r"<label\b[^>]*>[^<]*\bcompany\s+name\b[^<]*</label>", re.I | re.S)


def _is_label_company_name(rule_id: str, doc: Doc, match_text: str, line: int) -> bool:
    if rule_id != "copy.placeholder" or match_text.strip().lower() != "company name":
        return False
    raw_lines = doc.raw.splitlines()
    if 1 <= line <= len(raw_lines):
        snippet = "\n".join(raw_lines[max(0, line - 2) : min(len(raw_lines), line + 1)])
        if _LABEL_COMPANY_NAME_RE.search(snippet):
            return True
    return False


def _is_contextually_justified(rule_id: str, text: str, start: int, end: int) -> bool:
    if rule_id not in ("proof.trusted-by", "copy.lightning-fast", "copy.bank-level"):
        return False
    sent = _containing_sentence(text, start, end)
    if rule_id == "proof.trusted-by":
        return bool(_PROOF_SOURCE_GUARD.search(sent))
    if rule_id == "copy.lightning-fast":
        return bool(_SPEED_METRIC_GUARD.search(sent))
    if rule_id == "copy.bank-level":
        return bool(_SECURITY_STD_GUARD.search(sent))
    return False


def _check_text(
    doc: Doc,
    findings: list[Finding],
    *,
    lang_setting: str = "auto",
    overrides: dict[str, str] | None = None,
) -> None:
    text = doc.text.text
    if not text.strip():
        return
    active_langs = doc.active_languages(lang_setting)
    for rule in RULES:
        if rule.scope != "text" or not rule.pattern or rule.lang not in active_langs:
            continue
        matches = [
            m
            for m in re.finditer(rule.pattern, text, rule.flags)
            if not _is_contextually_justified(rule.id, text, m.start(), m.end())
            and not _is_label_company_name(rule.id, doc, m.group(0), doc.text.line_at(m.start()))
        ]
        if not matches:
            continue
        _, unit_pts = _sev_points(rule.severity, overrides or {}, rule.id)
        if rule.count_over:
            if len(matches) <= rule.count_over:
                continue
            over = len(matches) - rule.count_over
            pts = min(unit_pts * over, rule.max_points)
            _add(
                findings,
                doc,
                rule.id,
                rule.category,
                rule.severity,
                rule.message,
                rule.hint,
                doc.text.line_at(matches[0].start()),
                f"{len(matches)} occurrences, first: {matches[0].group(0)}",
                pts,
                overrides=overrides,
            )
        else:
            seen_lines: set[int] = set()
            budget = rule.max_points
            for m in matches:
                if len(seen_lines) >= rule.cap_findings or budget <= 0:
                    break
                line = doc.text.line_at(m.start())
                if line in seen_lines:
                    continue
                seen_lines.add(line)
                pts = min(unit_pts, budget)
                budget -= pts
                _add(
                    findings,
                    doc,
                    rule.id,
                    rule.category,
                    rule.severity,
                    rule.message,
                    rule.hint,
                    line,
                    m.group(0),
                    pts,
                    overrides=overrides,
                )


def _collapse_adjacent(hits: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Collapse vendor-prefix + standard CSS hits on the same or adjacent line."""
    if not hits:
        return hits
    out: list[tuple[int, str]] = [hits[0]]
    for line, snip in hits[1:]:
        prev_line, prev_snip = out[-1]
        prev_pref = prev_snip.lstrip().lower().startswith(("-webkit-", "-moz-", "-ms-"))
        cur_pref = snip.lstrip().lower().startswith(("-webkit-", "-moz-", "-ms-"))
        if line - prev_line <= 1 and (prev_pref != cur_pref):
            continue
        out.append((line, snip))
    return out


def _check_markup(
    doc: Doc,
    findings: list[Finding],
    *,
    overrides: dict[str, str] | None = None,
) -> None:
    """Scan parsed URL attributes (src, srcset, poster, data-src) and CSS url(...)."""
    if not doc.markup_urls:
        return
    for rule in RULES:
        if rule.scope != "markup" or not rule.pattern:
            continue
        _, unit_pts = _sev_points(rule.severity, overrides or {}, rule.id)
        seen: set[int] = set()
        budget = rule.max_points
        for line, url_val in doc.markup_urls:
            if len(seen) >= rule.cap_findings or budget <= 0:
                break
            m = re.search(rule.pattern, url_val, rule.flags)
            if not m or line in seen:
                continue
            seen.add(line)
            pts = min(unit_pts, budget)
            budget -= pts
            _add(
                findings,
                doc,
                rule.id,
                rule.category,
                rule.severity,
                rule.message,
                rule.hint,
                line,
                url_val,
                pts,
                overrides=overrides,
            )


def _check_css(
    doc: Doc,
    findings: list[Finding],
    *,
    overrides: dict[str, str] | None = None,
) -> None:
    tw_purple_hits: list[tuple[int, str]] = []
    tw_grad_text_hits: list[tuple[int, str]] = []
    tw_glass_hits: list[tuple[int, str]] = []
    tw_glow_hits: list[tuple[int, str]] = []

    for line, tokens in doc.class_tokens:
        tok_set = set(tokens)
        if any(t.endswith("bg-clip-text") for t in tok_set) and any(
            t.endswith("text-transparent") for t in tok_set
        ):
            tw_grad_text_hits.append((line, "bg-clip-text text-transparent"))
        for t in tokens:
            if TW_PURPLE_RE.match(t):
                tw_purple_hits.append((line, t))
            if TW_GLASS_RE.match(t):
                tw_glass_hits.append((line, t))
            if TW_GLOW_RE.match(t):
                tw_glow_hits.append((line, t))

    extra_by_rule = {
        "css.purple": tw_purple_hits,
        "css.gradient-text": tw_grad_text_hits,
        "css.glass": tw_glass_hits,
        "css.glow": tw_glow_hits,
    }

    for rule in RULES:
        if rule.scope != "css" or not rule.pattern:
            continue
        hits: list[tuple[int, str]] = []
        for start_line, css in doc.css:
            for m in re.finditer(rule.pattern, css, rule.flags):
                line = start_line + css[: m.start()].count("\n")
                hits.append((line, m.group(0)))
        hits.extend(extra_by_rule.get(rule.id, []))
        hits.sort(key=lambda h: h[0])
        if rule.dedupe_adjacent:
            hits = _collapse_adjacent(hits)
        if not hits:
            continue
        _, unit_pts = _sev_points(rule.severity, overrides or {}, rule.id)
        if rule.count_over:
            if len(hits) <= rule.count_over:
                continue
            over = len(hits) - rule.count_over
            pts = min(unit_pts * over, rule.max_points)
            _add(
                findings,
                doc,
                rule.id,
                rule.category,
                rule.severity,
                rule.message,
                rule.hint,
                hits[0][0],
                f"{len(hits)} occurrences, first: {hits[0][1]}",
                pts,
                overrides=overrides,
            )
        else:
            seen: set[tuple[int, str]] = set()
            budget = rule.max_points
            for line, snippet in hits:
                if len(seen) >= rule.cap_findings or budget <= 0:
                    break
                key = (line, snippet.strip().lower())
                if key in seen:
                    continue
                seen.add(key)
                pts = min(unit_pts, budget)
                budget -= pts
                _add(
                    findings,
                    doc,
                    rule.id,
                    rule.category,
                    rule.severity,
                    rule.message,
                    rule.hint,
                    line,
                    snippet,
                    pts,
                    overrides=overrides,
                )


def _check_counts(
    doc: Doc,
    findings: list[Finding],
    *,
    lang_setting: str = "auto",
    overrides: dict[str, str] | None = None,
    check_contrast: bool = False,
) -> None:
    """Whole-document structural, count, Tailwind, and accessibility checks."""
    css_joined = "\n".join(css for _, css in doc.css)

    # 1. Heavy border-radius band (22-40px, 1.4-2.5rem, or Tailwind rounded-3xl)
    radius_lines: list[int] = []
    for start_line, css in doc.css:
        for m in re.finditer(r"border-radius\s*:\s*(\d+(?:\.\d+)?)(px|rem)\b", css, re.I):
            val = float(m.group(1))
            unit = m.group(2).lower()
            px = val if unit == "px" else val * 16.0
            if 22.0 <= px <= 40.0:
                radius_lines.append(start_line + css[: m.start()].count("\n"))
    for line, tokens in doc.class_tokens:
        for t in tokens:
            if TW_RADIUS_RE.match(t):
                radius_lines.append(line)
    if len(radius_lines) > 3:
        _, unit_pts = _sev_points("low", overrides or {}, "css.radius")
        _add_computed(
            findings,
            doc,
            "css.radius",
            radius_lines[0],
            f"{len(radius_lines)} elements with 22-40px / rounded-3xl radius",
            min(unit_pts * (len(radius_lines) - 3), 9.0),
            overrides=overrides,
        )

    # 2. Centered everything (CSS + Tailwind text-center)
    center_lines: list[int] = []
    for start_line, css in doc.css:
        for m in re.finditer(r"text-align\s*:\s*center\b", css, re.I):
            center_lines.append(start_line + css[: m.start()].count("\n"))
    for line, tokens in doc.class_tokens:
        if any(t == "text-center" or t.endswith(":text-center") for t in tokens):
            center_lines.append(line)
    if len(center_lines) > 5:
        _, unit_pts = _sev_points("medium", overrides or {}, "css.center")
        _add_computed(
            findings,
            doc,
            "css.center",
            center_lines[0],
            f"centered text used {len(center_lines)} times",
            min(unit_pts * (len(center_lines) - 5), 6.0),
            overrides=overrides,
        )

    # 3. outline: none without :focus-visible replacement
    has_focus_visible = bool(re.search(r":focus(?:-visible)?\b", css_joined, re.I)) or any(
        any("focus-visible:" in t or "focus:" in t for t in toks)
        for _, toks in doc.class_tokens
    )
    outline_none_hit = None
    for start_line, css in doc.css:
        m = re.search(r"outline\s*:\s*(none|0)\b", css, re.I)
        if m:
            outline_none_hit = (start_line + css[: m.start()].count("\n"), m.group(0))
            break
    if outline_none_hit and not has_focus_visible:
        _add_computed(
            findings,
            doc,
            "css.outline-none",
            outline_none_hit[0],
            outline_none_hit[1],
            overrides=overrides,
        )

    # 4. Motion without prefers-reduced-motion (full docs or stylesheets with @keyframes)
    has_motion = bool(
        re.search(
            r"@keyframes\b|\banimation(?:-name)?\s*:(?!\s*none\b)|\bscroll-behavior\s*:\s*smooth\b",
            css_joined,
            re.I,
        )
    )
    has_reduced = bool(re.search(r"prefers-reduced-motion", css_joined, re.I))
    if has_motion and not has_reduced and (doc.is_full_document or doc.is_css):
        motion_line = 1
        for start_line, css in doc.css:
            m = re.search(
                r"@keyframes\b|\banimation(?:-name)?\s*:(?!\s*none\b)|\bscroll-behavior\s*:\s*smooth\b",
                css,
                re.I,
            )
            if m:
                motion_line = start_line + css[: m.start()].count("\n")
                break
        _add_computed(
            findings,
            doc,
            "css.no-reduced-motion",
            motion_line,
            "motion/smooth-scroll without prefers-reduced-motion",
            overrides=overrides,
        )

    # 5. Optional WCAG AA contrast audit
    if check_contrast and token_contrast is not None and doc.css:
        c_results = token_contrast.audit_css_chunks(
            doc.css, doc.rel, include_suggestions=True
        )
        fails = [r for r in c_results if not r.aa_pass]
        _, unit_pts = _sev_points("medium", overrides or {}, "a11y.low-contrast")
        for r in fails[:4]:
            sug = f" (try {r.suggestion})" if r.suggestion else ""
            _add_computed(
                findings,
                doc,
                "a11y.low-contrast",
                r.line,
                f"{r.selector}: {r.fg_hex} on {r.bg_hex} is {r.ratio:.2f}:1 < {r.aa_target}:1{sug}",
                unit_pts,
                overrides=overrides,
            )

    if not doc.is_markup:
        return

    # ---------------- Full-document checks only ----------------
    if doc.is_full_document:
        if doc.html_lang is None:
            _add_computed(findings, doc, "a11y.lang", 1, "<html>", overrides=overrides)

        h1s = [h for h in doc.headings if h[0] == "h1"]
        if len(h1s) != 1:
            _add_computed(
                findings,
                doc,
                "structure.h1",
                h1s[0][2] if h1s else 1,
                f"{len(h1s)} <h1> elements",
                overrides=overrides,
            )

        if doc.title.lower().strip() in PLACEHOLDER_TITLES:
            _add_computed(
                findings,
                doc,
                "structure.title",
                1,
                doc.title or "(no title)",
                overrides=overrides,
            )

        if not any(t == "main" or a.get("role") == "main" for t, a, _ in doc.tags):
            # Only flag non-trivial pages (>= 120 words) so minimal tests stay clean
            if doc.word_count >= 120:
                _add_computed(
                    findings,
                    doc,
                    "structure.missing-main",
                    1,
                    "no <main> landmark",
                    overrides=overrides,
                )

        has_viewport = any(
            t == "meta" and a.get("name", "").lower() == "viewport"
            for t, a, _ in doc.tags
        )
        if not has_viewport and doc.word_count >= 120:
            _add_computed(
                findings,
                doc,
                "structure.missing-viewport",
                1,
                "missing viewport meta tag",
                overrides=overrides,
            )

        # Custom styled buttons/links without any :focus-visible / :focus rule
        if (
            doc.word_count >= 120
            and doc.controls
            and re.search(r"text-decoration\s*:\s*none", css_joined, re.I)
            and not has_focus_visible
        ):
            _add_computed(
                findings,
                doc,
                "a11y.no-focus-visible",
                1,
                "no :focus-visible rule found",
                overrides=overrides,
            )

    # ---------------- Markup & Component checks ----------------
    missing_alt = []
    for idx, (t, a, l) in enumerate(doc.tags):
        if t != "img" or "alt" in a:
            continue
        if idx in doc.hidden_tags or idx in doc.labelled_link_imgs:
            continue
        role = a.get("role", "").strip().lower()
        cls_tokens = set(a.get("class", "").split())
        if role in {"presentation", "none"} or "hidden" in cls_tokens or "sr-only" in cls_tokens:
            continue
        missing_alt.append((a, l))
    if missing_alt:
        _, unit_pts = _sev_points("medium", overrides or {}, "a11y.img-alt")
        _add_computed(
            findings,
            doc,
            "a11y.img-alt",
            missing_alt[0][1],
            f"{len(missing_alt)} image(s) without alt",
            min(unit_pts * len(missing_alt), 3.0),
            overrides=overrides,
        )

    # Dead links & broken in-page anchors from parsed <a> tags (never matches comments!)
    dead_lines: list[int] = []
    broken_anchors: list[tuple[int, str]] = []
    for tag, attrs, line in doc.tags:
        if tag != "a" or "href" not in attrs:
            continue
        href = attrs["href"].strip()
        low = href.lower()
        if low in {"", "#", "javascript:void(0)", "javascript:void(0);", "javascript:;"}:
            is_interactive_widget = (
                bool(attrs.get("onclick", "").strip())
                or attrs.get("role", "").strip().lower() in {"button", "menuitem", "tab"}
                or any(k in attrs for k in ("aria-expanded", "aria-controls", "aria-haspopup", "aria-describedby"))
            )
            if not is_interactive_widget:
                dead_lines.append(line)
        elif (
            doc.is_full_document
            and href.startswith("#")
            and len(href) > 1
            and low != "#top"
            and not href.startswith("#/")
        ):
            target_id = href[1:].split("?")[0]
            if target_id and target_id not in doc.ids:
                broken_anchors.append((line, href))

    if dead_lines:
        _, unit_pts = _sev_points("medium", overrides or {}, "structure.dead-links")
        _add_computed(
            findings,
            doc,
            "structure.dead-links",
            dead_lines[0],
            f"{len(dead_lines)} dead link(s) (href=\"#\" / empty / javascript:void)",
            min(unit_pts * len(dead_lines), 4.5),
            overrides=overrides,
        )

    for line, href in broken_anchors[:3]:
        _add_computed(
            findings,
            doc,
            "structure.broken-anchor",
            line,
            f"href=\"{href}\" has no matching id",
            overrides=overrides,
        )

    # Heading hierarchy skip (e.g. h1 -> h3)
    prev_level = 0
    for tag, text, line in doc.headings:
        level = int(tag[1])
        if prev_level and level > prev_level + 1:
            _add_computed(
                findings,
                doc,
                "structure.heading-skip",
                line,
                f"<h{prev_level}> followed by <h{level}> ({text[:35]})",
                overrides=overrides,
            )
            break
        prev_level = level

    # Empty interactive controls (<a href> or <button> with no accessible name)
    for ctag, cdata, ctext, cline, has_img_alt in doc.controls:
        if ctag == "a" and "href" not in cdata:
            continue
        if (
            not ctext
            and not has_img_alt
            and not cdata.get("aria-label", "").strip()
            and not cdata.get("aria-labelledby", "").strip()
            and not cdata.get("title", "").strip()
        ):
            _add_computed(
                findings,
                doc,
                "a11y.empty-control",
                cline,
                f"empty <{ctag}> without text or aria-label",
                overrides=overrides,
            )
            break

    # Unlabelled form controls
    skip_input_types = {"hidden", "submit", "button", "reset", "image"}
    for idx, (tag, attrs, line) in enumerate(doc.tags):
        if tag not in {"input", "textarea", "select"}:
            continue
        if tag == "input" and attrs.get("type", "text").lower() in skip_input_types:
            continue
        if idx in doc.hidden_tags:
            continue
        inp_id = attrs.get("id", "")
        has_label = (
            idx in doc.wrapped_inputs
            or (inp_id and inp_id in doc.label_fors)
            or bool(attrs.get("aria-label", "").strip())
            or bool(attrs.get("aria-labelledby", "").strip())
            or bool(attrs.get("title", "").strip())
        )
        if not has_label:
            _add_computed(
                findings,
                doc,
                "a11y.unlabelled-input",
                line,
                f"<{tag}> missing <label> or aria-label",
                overrides=overrides,
            )
            break

    # Emoji confetti with exact first line
    emoji_matches = list(EMOJI_RE.finditer(doc.text.text))
    if len(emoji_matches) > 3:
        _, unit_pts = _sev_points("medium", overrides or {}, "copy.emoji")
        first_line = doc.text.line_at(emoji_matches[0].start())
        _add_computed(
            findings,
            doc,
            "copy.emoji",
            first_line,
            f"{len(emoji_matches)} emoji in copy",
            min(unit_pts * (len(emoji_matches) - 3), 9.0),
            overrides=overrides,
        )

    # Rhetorical-question headlines (always flag hero <h1>?; flag <h2>? only on marketing hooks)
    _RHETORICAL_H2_RE = re.compile(
        r"^(?:ready to|tired of|still |want to|looking for|need a|what if|why settle|can you|are you ready|siap |capek |lelah |masih |ingin |mau )",
        re.I,
    )
    for tag, text, line in doc.headings:
        if not (text.endswith("?") and len(text) <= 90):
            continue
        if tag == "h1" or (tag == "h2" and _RHETORICAL_H2_RE.search(text.strip())):
            _add_computed(
                findings,
                doc,
                "copy.question-headline",
                line,
                text,
                overrides=overrides,
            )
            break

    # Generic CTA button/link labels (EN + ID)
    active_langs = doc.active_languages(lang_setting)
    cta_en_hits: list[tuple[int, str]] = []
    cta_id_hits: list[tuple[int, str]] = []
    for _, _, ctext, cline, _ in doc.controls:
        norm = re.sub(r"[^a-zA-Z0-9\s]", "", ctext).strip().lower()
        norm = re.sub(r"\s+", " ", norm)
        if "en" in active_langs and norm in GENERIC_CTA_EN:
            cta_en_hits.append((cline, ctext))
        if "id" in active_langs and norm in GENERIC_CTA_ID:
            cta_id_hits.append((cline, ctext))

    for cline, ctext in cta_en_hits[:2]:
        _add_computed(findings, doc, "copy.generic-cta", cline, ctext, overrides=overrides)
    for cline, ctext in cta_id_hits[:2]:
        _add_computed(findings, doc, "copy.id.generic-cta", cline, ctext, overrides=overrides)

    # Mystery-meat navigation
    for nav_line, labels in doc.nav_labels:
        hits = [lb for lb in labels if lb.strip().lower() in MYSTERY_NAV_LABELS]
        if len(hits) >= 2:
            _add_computed(
                findings,
                doc,
                "copy.template-nav",
                nav_line,
                ", ".join(hits),
                overrides=overrides,
            )
            break

    # Em-dash overuse in body text
    em_matches = list(re.finditer(r"—", doc.text.text))
    if len(em_matches) >= 5 and doc.word_count > 0 and (len(em_matches) / doc.word_count) > 0.025:
        _add_computed(
            findings,
            doc,
            "copy.em-dash-overuse",
            doc.text.line_at(em_matches[0].start()),
            f"{len(em_matches)} em-dashes in {doc.word_count} words",
            overrides=overrides,
        )

    # Indonesian mixed register ("Anda" vs "kamu")
    if "id" in active_langs:
        anda_hits = list(re.finditer(r"\banda\b", doc.text.text, re.I))
        kamu_hits = list(re.finditer(r"\bkamu\b", doc.text.text, re.I))
        if len(anda_hits) >= 2 and len(kamu_hits) >= 2:
            first = min(
                doc.text.line_at(anda_hits[0].start()),
                doc.text.line_at(kamu_hits[0].start()),
            )
            _add_computed(
                findings,
                doc,
                "copy.id.mixed-register",
                first,
                f'"Anda" ({len(anda_hits)}x) mixed with "kamu" ({len(kamu_hits)}x)',
                overrides=overrides,
            )


# --------------------------------------------------------------------------
# Scoring & Config
# --------------------------------------------------------------------------


def score(findings: list[Finding]) -> tuple[float, str, dict[str, float]]:
    per_category: dict[str, float] = {}
    for f in findings:
        per_category[f.category] = per_category.get(f.category, 0.0) + f.points

    deducted = 0.0
    for cat, pts in per_category.items():
        deducted += min(pts, CATEGORY_CAP.get(cat, 20.0))

    result = max(0.0, 100.0 - deducted)
    if any(f.severity == "critical" for f in findings):
        result = min(result, 55.0)
    result = round(result, 1)
    grade = next(g for threshold, g in GRADE_BANDS if result >= threshold)
    breakdown = {
        cat: round(min(pts, CATEGORY_CAP.get(cat, 20.0)), 1)
        for cat, pts in sorted(per_category.items())
    }
    return result, grade, breakdown



def analyze_doc(
    doc: Doc,
    *,
    lang_setting: str = "auto",
    disabled_rules: set[str] | None = None,
    overrides: dict[str, str] | None = None,
    min_severity: str = "low",
    check_contrast: bool = False,
) -> tuple[list[Finding], int]:
    """Run all checks on one Doc, applying deduplication, disables, and inline suppressions."""
    raw_findings: list[Finding] = []
    _check_text(doc, raw_findings, lang_setting=lang_setting, overrides=overrides)
    _check_markup(doc, raw_findings, overrides=overrides)
    _check_css(doc, raw_findings, overrides=overrides)
    _check_counts(
        doc,
        raw_findings,
        lang_setting=lang_setting,
        overrides=overrides,
        check_contrast=check_contrast,
    )

    disabled = {d.lower() for d in (disabled_rules or set())}
    min_rank = SEVERITY_ORDER.get(min_severity, 3)

    seen: set[tuple[str, int, str]] = set()
    kept: list[Finding] = []
    suppressed = 0
    for f in raw_findings:
        key = (f.rule, f.line, f.excerpt.strip().lower())
        if key in seen:
            continue
        seen.add(key)
        if disabled and _rule_matches_pattern(f.rule, disabled):
            suppressed += 1
            continue
        if doc.suppressions.is_suppressed(f.rule, f.line):
            suppressed += 1
            continue
        if SEVERITY_ORDER.get(f.severity, 3) > min_rank:
            continue
        kept.append(f)
    return kept, suppressed


# --------------------------------------------------------------------------
# Redesign preservation snapshots (--before / --kept)
# --------------------------------------------------------------------------


