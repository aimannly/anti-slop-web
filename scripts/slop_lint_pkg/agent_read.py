"""Deterministic Agent-Read & JSON-LD parity checker (--check-agent-read).

Audits static initial HTML (without JavaScript execution) for AI buyer-agent
readability: detects empty JS-only SPA shells and verifies that embedded
application/ld+json Product/Offer values match visible page text.
"""

from __future__ import annotations

import json
import re

from .models import Finding
from .parser import Doc

_JSONLD_RE = re.compile(
    r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.S | re.I,
)
_SPA_SHELL_RE = re.compile(
    r'<div\b[^>]*id=["\'](?:root|app|__next|__nuxt)["\'][^>]*>\s*</div>',
    re.I,
)


def _norm_digits(val: str) -> str:
    return re.sub(r"[^0-9]", "", val)


def _iter_jsonld_objects(data: object) -> list[dict]:
    out: list[dict] = []
    if isinstance(data, dict):
        out.append(data)
        if "@graph" in data and isinstance(data["@graph"], list):
            for item in data["@graph"]:
                out.extend(_iter_jsonld_objects(item))
    elif isinstance(data, list):
        for item in data:
            out.extend(_iter_jsonld_objects(item))
    return out


def check_agent_read(doc: Doc) -> list[Finding]:
    findings: list[Finding] = []
    if not doc.is_full_document:
        return findings

    visible = doc.text.text
    visible_low = visible.lower()
    visible_digits = _norm_digits(visible)

    # 1. JS-only empty SPA shell check
    if doc.word_count < 15 and _SPA_SHELL_RE.search(doc.raw):
        findings.append(
            Finding(
                rule="agent.js-only-shell",
                category="structure",
                severity="critical",
                file=doc.rel,
                line=1,
                excerpt="empty SPA root shell (<15 visible words)",
                message="Initial HTML is an empty JS-only shell; AI buyer agents that do not execute JS see no product facts.",
                hint="Server-render (SSR/SSG) product description, pricing, integrations, and primary CTA in the initial HTML.",
                points=15.0,
            )
        )

    # 2. JSON-LD syntax & visible-text parity check
    for m in _JSONLD_RE.finditer(doc.raw):
        line = doc.raw[: m.start()].count("\n") + 1
        body = m.group(1).strip()
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError as exc:
            findings.append(
                Finding(
                    rule="agent.jsonld-invalid",
                    category="structure",
                    severity="high",
                    file=doc.rel,
                    line=line,
                    excerpt=str(exc.msg),
                    message="Malformed application/ld+json block cannot be parsed by AI agents or crawlers.",
                    hint="Fix JSON syntax inside <script type=\"application/ld+json\">.",
                    points=5.0,
                )
            )
            continue

        for obj in _iter_jsonld_objects(parsed):
            otype = str(obj.get("@type", "")).lower()
            if otype == "product":
                name = str(obj.get("name", "")).strip()
                if name and name.lower() not in visible_low:
                    findings.append(
                        Finding(
                            rule="agent.jsonld-mismatch",
                            category="proof",
                            severity="high",
                            file=doc.rel,
                            line=line,
                            excerpt=f'Product.name="{name}"',
                            message=f'JSON-LD Product.name ("{name}") does not appear in visible page text.',
                            hint="Keep JSON-LD structured data 100% consistent with visible HTML content.",
                            points=5.0,
                        )
                    )
                offers = obj.get("offers")
                offer_list = offers if isinstance(offers, list) else ([offers] if isinstance(offers, dict) else [])
                for off in offer_list:
                    if not isinstance(off, dict):
                        continue
                    price = off.get("price")
                    if price is not None:
                        p_digits = _norm_digits(str(price))
                        if p_digits and p_digits not in visible_digits:
                            findings.append(
                                Finding(
                                    rule="agent.jsonld-mismatch",
                                    category="proof",
                                    severity="high",
                                    file=doc.rel,
                                    line=line,
                                    excerpt=f"Offer.price={price}",
                                    message=f"JSON-LD Offer.price ({price}) does not match any visible price in HTML.",
                                    hint="Ensure the price in JSON-LD matches the exact price displayed to human visitors.",
                                    points=5.0,
                                )
                            )

    return findings
