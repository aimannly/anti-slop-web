"""Modular anti-slop-web linter package (zero dependencies, Python 3.11+)."""

from __future__ import annotations

from .checks import RULES, analyze_doc, score
from .cli import collect_files, load_config, main, run
from .models import (
    CATEGORY_CAP,
    GRADE_BANDS,
    SEVERITY_ORDER,
    SEVERITY_POINTS,
    SUPPRESS_RE,
    VERSION,
    Finding,
    Rule,
    SuppressionMap,
    TextIndex,
)
from .parser import Doc
from .redesign import build_snapshot, compare_snapshots, extract_inventory, load_snapshot
from .reporters import all_rule_metadata, list_rules, render_markdown, render_sarif, render_text
from .rules_copy import COPY_AND_PROOF_RULES
from .rules_visual import (
    COMPUTED_RULES,
    COMPUTED_THRESHOLDS,
    PRESERVATION_RULES,
    VISUAL_CSS_RULES,
)

__all__ = [
    "CATEGORY_CAP",
    "COMPUTED_RULES",
    "COMPUTED_THRESHOLDS",
    "COPY_AND_PROOF_RULES",
    "Doc",
    "Finding",
    "GRADE_BANDS",
    "PRESERVATION_RULES",
    "RULES",
    "Rule",
    "SEVERITY_ORDER",
    "SEVERITY_POINTS",
    "SUPPRESS_RE",
    "SuppressionMap",
    "TextIndex",
    "VERSION",
    "VISUAL_CSS_RULES",
    "all_rule_metadata",
    "analyze_doc",
    "build_snapshot",
    "collect_files",
    "compare_snapshots",
    "extract_inventory",
    "list_rules",
    "load_config",
    "load_snapshot",
    "main",
    "render_markdown",
    "render_sarif",
    "render_text",
    "run",
    "score",
]
