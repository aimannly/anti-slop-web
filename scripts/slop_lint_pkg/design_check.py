"""Deterministic DESIGN.md token-drift checker (--design).

Extracts binding :root CSS custom property hex colors and font families from
DESIGN.md and flags undeclared hex colors or off-contract primary typefaces in
the generated CSS/HTML.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .models import Finding
from .parser import Doc

_HEX_RE = re.compile(r"#([0-9a-f]{3}|[0-9a-f]{6})\b", re.I)
_ROOT_BLOCK_RE = re.compile(r":root\s*\{([^}]*)\}", re.S | re.I)
_FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;}\n]+)", re.I)
_FONT_TOKEN_RE = re.compile(r"--font[a-z0-9_-]*\s*:\s*([^;}\n]+)", re.I)

_GENERIC_FONTS = {
    "sans-serif",
    "serif",
    "monospace",
    "system-ui",
    "-apple-system",
    "blinkmacsystemfont",
    "ui-sans-serif",
    "ui-serif",
    "ui-monospace",
    "inherit",
    "initial",
    "unset",
}


@dataclass
class DesignContract:
    allowed_hex: set[str] = field(default_factory=set)
    allowed_fonts: set[str] = field(default_factory=set)


def _norm_hex(h: str) -> str:
    s = h.lstrip("#").lower()
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    return f"#{s}"


def _extract_primary_font(raw_stack: str) -> str | None:
    first = raw_stack.split(",")[0].strip().strip("\"'").lower()
    if not first or first.startswith("var(") or first in _GENERIC_FONTS:
        return None
    return first


def parse_design(path: Path) -> DesignContract:
    raw = path.read_text(encoding="utf-8")
    allowed_hex: set[str] = set()
    allowed_fonts: set[str] = set()

    root_blocks = _ROOT_BLOCK_RE.findall(raw)
    token_source = "\n".join(root_blocks) if root_blocks else raw

    for m in _HEX_RE.finditer(token_source):
        allowed_hex.add(_norm_hex(m.group(0)))

    for m in _FONT_TOKEN_RE.finditer(token_source):
        for part in m.group(1).split(","):
            name = part.strip().strip("\"'").lower()
            if name and name not in _GENERIC_FONTS:
                allowed_fonts.add(name)

    for m in _FONT_FAMILY_RE.finditer(raw):
        prim = _extract_primary_font(m.group(1))
        if prim:
            allowed_fonts.add(prim)

    return DesignContract(allowed_hex=allowed_hex, allowed_fonts=allowed_fonts)


def check_against_design(doc: Doc, contract: DesignContract) -> list[Finding]:
    findings: list[Finding] = []
    if not doc.css:
        return findings

    # 1. Color token drift check
    if contract.allowed_hex:
        drifted_colors: set[str] = set()
        for base_line, css in doc.css:
            for m in _HEX_RE.finditer(css):
                nh = _norm_hex(m.group(0))
                if nh in contract.allowed_hex or nh in drifted_colors:
                    continue
                drifted_colors.add(nh)
                line = base_line + css[: m.start()].count("\n")
                findings.append(
                    Finding(
                        rule="design.token-drift-color",
                        category="visual",
                        severity="critical",
                        file=doc.rel,
                        line=line,
                        excerpt=nh,
                        message=f"Color {nh} is not declared in DESIGN.md :root tokens.",
                        hint="Use a declared CSS custom property from DESIGN.md :root, or update DESIGN.md first.",
                        points=15.0,
                    )
                )
                if len(drifted_colors) >= 6:
                    break

    # 2. Primary font drift check
    if contract.allowed_fonts:
        drifted_fonts: set[str] = set()
        for base_line, css in doc.css:
            for m in _FONT_FAMILY_RE.finditer(css):
                prim = _extract_primary_font(m.group(1))
                if not prim or prim in contract.allowed_fonts or prim in drifted_fonts:
                    continue
                drifted_fonts.add(prim)
                line = base_line + css[: m.start()].count("\n")
                findings.append(
                    Finding(
                        rule="design.token-drift-font",
                        category="visual",
                        severity="critical",
                        file=doc.rel,
                        line=line,
                        excerpt=prim,
                        message=f'Font family "{prim}" is not declared in DESIGN.md.',
                        hint="Bind typography to the font tokens declared in DESIGN.md instead of introducing ad-hoc fonts.",
                        points=15.0,
                    )
                )
                if len(drifted_fonts) >= 3:
                    break

    return findings
