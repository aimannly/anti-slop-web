"""Deterministic factual grounding checker against FACTS.md (--facts).

Verifies that numbers/prices/percentages/multipliers, certifications, explicitly
absent sections (NOT YET AVAILABLE), and forbidden claims (DO NOT SAY) in the
generated HTML/markup are grounded in FACTS.md.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser
from dataclasses import dataclass, field
from pathlib import Path

from .models import Finding
from .parser import Doc

_METRIC_RE = re.compile(
    r"(?:"
    r"\b\d+(?:[.,]\d+)?\s*%"
    r"|\b\d+(?:[.,]\d+)?\s*x\s+(?:faster|cheaper|more|better|higher|lower|lebih\s+cepat)\b"
    r"|\b\d[\d.,]*\+\s*(?:users?|teams?|customers?|companies|businesses|bengkel|klinik|pelanggan|pengguna|tim)\b"
    r"|(?:Rp\s?\d[\d.,]*|\$\d[\d.,]*|€\d[\d.,]*)(?:\s*/\s*(?:mo|month|yr|year|bulan|tahun))?"
    r")",
    re.I,
)

_CERT_RE = re.compile(
    r"\b(SOC\s*2(?:\s+Type\s+II?)?|ISO\s*27001|HIPAA|PCI[-\s]?DSS|FedRAMP|GDPR\s+certified)\b",
    re.I,
)

_UPTIME_RE = re.compile(r"\b99(?:\.9+)?\s*%\s*(?:uptime|sla|availability)\b", re.I)
_ABSENT_KEY_RE = re.compile(r"^\s*[-*]\s*([a-z0-9_]+)\s*:\s*none\b", re.I)
_QUOTED_PHRASE_RE = re.compile(r'"([^"]{3,120})"')


@dataclass
class FactsContract:
    raw: str
    normalized_raw: str
    absent_keys: set[str] = field(default_factory=set)
    forbidden_phrases: list[str] = field(default_factory=list)


def _norm_token(val: str) -> str:
    return re.sub(r"\s+", "", val.lower().replace(",", "").replace(".", ""))


def parse_facts(path: Path) -> FactsContract:
    raw = path.read_text(encoding="utf-8")
    absent_keys: set[str] = set()
    forbidden: list[str] = []

    section = ""
    for line in raw.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            section = stripped.lower()
            continue
        m_abs = _ABSENT_KEY_RE.match(stripped)
        if m_abs:
            absent_keys.add(m_abs.group(1).lower())
        if "forbidden" in section or "do not say" in section or "dilarang" in section:
            for q in _QUOTED_PHRASE_RE.findall(stripped):
                forbidden.append(q.strip())

    return FactsContract(
        raw=raw,
        normalized_raw=_norm_token(raw),
        absent_keys=absent_keys,
        forbidden_phrases=forbidden,
    )



class _NonSampleTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._sample_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in ("script", "style", "noscript"):
            self._skip_depth += 1
            return
        if self._sample_depth > 0:
            if t not in ("br", "hr", "img", "input", "meta", "link"):
                self._sample_depth += 1
            return
        for k, v in attrs:
            if k.lower() == "data-sample" and (v or "").strip().lower() == "true":
                self._sample_depth = 1
                break

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("script", "style", "noscript"):
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if self._sample_depth > 0:
            self._sample_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0 and self._sample_depth == 0 and data.strip():
            self.parts.append(data)


def _visible_without_samples(doc: Doc) -> str:
    if "data-sample" not in doc.raw.lower():
        return doc.text.text
    p = _NonSampleTextExtractor()
    p.feed(doc.raw)
    return " ".join(p.parts)


def check_against_facts(doc: Doc, contract: FactsContract) -> list[Finding]:
    findings: list[Finding] = []
    text = doc.text.text
    if not text.strip():
        return findings

    # 1. Forbidden claims (DO NOT SAY)
    for phrase in contract.forbidden_phrases:
        for m in re.finditer(re.escape(phrase), text, re.I):
            line = doc.text.line_at(m.start())
            findings.append(
                Finding(
                    rule="facts.forbidden-claim",
                    category="proof",
                    severity="critical",
                    file=doc.rel,
                    line=line,
                    excerpt=m.group(0),
                    message=f'Forbidden claim from FACTS.md ("{phrase}") appears in page copy.',
                    hint="Remove this phrase; FACTS.md explicitly places it under Forbidden Claims (DO NOT SAY).",
                    points=15.0,
                )
            )
            break

    # 2. Explicitly absent items (NOT YET AVAILABLE: none)
    if "certifications" in contract.absent_keys:
        for m in _CERT_RE.finditer(text):
            findings.append(
                Finding(
                    rule="facts.absent-certification",
                    category="proof",
                    severity="critical",
                    file=doc.rel,
                    line=doc.text.line_at(m.start()),
                    excerpt=m.group(0),
                    message=f'Certification "{m.group(0)}" claimed, but FACTS.md marks certifications: none.',
                    hint="Remove unverified security certifications until actually obtained and recorded in FACTS.md.",
                    points=15.0,
                )
            )
            break

    if "uptime_sla" in contract.absent_keys:
        for m in _UPTIME_RE.finditer(text):
            findings.append(
                Finding(
                    rule="facts.absent-uptime",
                    category="proof",
                    severity="critical",
                    file=doc.rel,
                    line=doc.text.line_at(m.start()),
                    excerpt=m.group(0),
                    message=f'Uptime SLA "{m.group(0)}" claimed, but FACTS.md marks uptime_sla: none.',
                    hint="Delete fabricated uptime numbers when FACTS.md has no measured SLA.",
                    points=15.0,
                )
            )
            break

    if "client_logos" in contract.absent_keys:
        if re.search(r'class=["\'][^"\']*(?:logo-strip|client-logos|trusted-logos)[^"\']*["\']', doc.raw, re.I):
            findings.append(
                Finding(
                    rule="facts.absent-client-logos",
                    category="proof",
                    severity="high",
                    file=doc.rel,
                    line=1,
                    excerpt="client-logos / logo-strip",
                    message="Client logo strip rendered even though FACTS.md marks client_logos: none.",
                    hint="Remove the logo strip section rather than inventing placeholder logos.",
                    points=5.0,
                )
            )

    # 3. Ungrounded metrics/prices/percentages not found in FACTS.md
    # Metrics inside explicitly labeled data-sample="true" preview blocks are excluded.
    metric_text = _visible_without_samples(doc)
    seen_metrics: set[str] = set()
    for m in _METRIC_RE.finditer(metric_text):
        raw_val = m.group(0).strip()
        norm_val = _norm_token(raw_val)
        if not norm_val or norm_val in seen_metrics:
            continue
        # Extract the core numeric digits+symbol so "$19/month" matches "$19/month" or "19"
        if norm_val in contract.normalized_raw:
            continue
        # Also allow currency+digits match without billing suffix (e.g. Rp149.000 vs Rp149.000/bulan)
        base_part = _norm_token(re.split(r"\s*/\s*", raw_val)[0])
        if base_part and base_part in contract.normalized_raw:
            continue
        seen_metrics.add(norm_val)
        findings.append(
            Finding(
                rule="facts.ungrounded-metric",
                category="proof",
                severity="high",
                file=doc.rel,
                line=doc.text.line_at(m.start()),
                excerpt=raw_val,
                message=f'Metric or price "{raw_val}" is not grounded in FACTS.md.',
                hint="Only display verified numbers, prices, and percentages listed in FACTS.md (or add the verified source there first).",
                points=5.0,
            )
        )
        if len(seen_metrics) >= 5:
            break

    return findings
