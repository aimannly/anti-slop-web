"""Core constants, data models, and inline suppression helpers."""

from __future__ import annotations

import bisect
import fnmatch
import re
from dataclasses import dataclass

VERSION = "3.0.0"

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
SEVERITY_POINTS = {"critical": 15.0, "high": 5.0, "medium": 3.0, "low": 1.5}
CATEGORY_CAP = {
    "copy": 45.0,
    "visual": 32.0,
    "structure": 25.0,
    "proof": 16.0,
    "a11y": 18.0,
}
GRADE_BANDS = [(90, "A"), (80, "B"), (65, "C"), (50, "D"), (0, "F")]


@dataclass(frozen=True)
class Rule:
    id: str
    category: str
    severity: str
    message: str
    hint: str
    pattern: str | None = None
    scope: str = "text"  # text | css | markup | classes | computed
    flags: int = re.IGNORECASE
    count_over: int = 0  # 0 = every match; N = only above N occurrences
    max_points: float = 24.0
    cap_findings: int = 4
    lang: str = "en"  # en | id | any
    dedupe_adjacent: bool = False  # collapse vendor-prefix + standard lines



SUPPRESS_RE = re.compile(
    r"slop-(ignore-next-line|ignore|disable|enable)(?:\s*:\s*([a-z0-9_.*,\s-]+))?",
    re.I,
)


CSS_COMMENT = re.compile(r"/\*(.*?)\*/", re.S)


def _strip_css_comments(css: str) -> str:
    return CSS_COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), css)


def _parse_rule_tokens(raw_rules: str | None) -> set[str]:
    if not raw_rules or not raw_rules.strip():
        return {"*"}
    return {tok.strip().lower() for tok in re.split(r"[,\s]+", raw_rules) if tok.strip()}


def _rule_matches_pattern(rule_id: str, patterns: set[str]) -> bool:
    rid = rule_id.lower()
    for pat in patterns:
        if pat == "*" or pat == rid:
            return True
        if "*" in pat and fnmatch.fnmatchcase(rid, pat):
            return True
    return False


class SuppressionMap:
    """Tracks inline slop-ignore / slop-disable directives per line."""

    def __init__(self, raw: str) -> None:
        self.line_ignores: dict[int, set[str]] = {}
        self.ranges: list[tuple[int, int, set[str]]] = []
        self._parse(raw)

    def _parse(self, raw: str) -> None:
        open_blocks: list[tuple[int, set[str]]] = []
        lines = raw.splitlines()
        total_lines = len(lines) + 1
        for idx, line in enumerate(lines, start=1):
            if "slop-" not in line.lower():
                continue
            for m in SUPPRESS_RE.finditer(line):
                kind = m.group(1).lower()
                rules = _parse_rule_tokens(m.group(2))
                if kind == "ignore":
                    self.line_ignores.setdefault(idx, set()).update(rules)
                elif kind == "ignore-next-line":
                    self.line_ignores.setdefault(idx + 1, set()).update(rules)
                elif kind == "disable":
                    open_blocks.append((idx, rules))
                elif kind == "enable":
                    remaining = []
                    for start, rset in open_blocks:
                        if "*" in rules or (rset & rules):
                            self.ranges.append((start, idx, rset))
                        else:
                            remaining.append((start, rset))
                    open_blocks = remaining
        for start, rset in open_blocks:
            self.ranges.append((start, total_lines, rset))

    def is_suppressed(self, rule_id: str, line: int) -> bool:
        if line in self.line_ignores and _rule_matches_pattern(rule_id, self.line_ignores[line]):
            return True
        for start, end, rset in self.ranges:
            if start <= line <= end and _rule_matches_pattern(rule_id, rset):
                return True
        return False


@dataclass
class Finding:
    rule: str
    category: str
    severity: str
    file: str
    line: int
    excerpt: str
    message: str
    hint: str
    points: float

    def as_dict(self) -> dict:
        return {
            "rule": self.rule,
            "category": self.category,
            "severity": self.severity,
            "file": self.file,
            "line": self.line,
            "excerpt": self.excerpt,
            "message": self.message,
            "hint": self.hint,
            "points": round(self.points, 1),
        }


class TextIndex:
    """Visible text plus a map from string offset back to source line."""

    def __init__(self, parts: list[tuple[int, str]]):
        self.text = ""
        self._offsets: list[int] = []
        self._lines: list[int] = []
        for line, chunk in parts:
            self._offsets.append(len(self.text))
            self._lines.append(line)
            self.text += chunk + " "

    def line_at(self, offset: int) -> int:
        i = bisect.bisect_right(self._offsets, offset) - 1
        return self._lines[max(i, 0)] if self._lines else 1


