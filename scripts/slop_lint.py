#!/usr/bin/env python3
"""slop_lint.py - Thin CLI entrypoint & public facade for scripts/slop_lint_pkg/.

Zero dependencies. Python 3.12+. All rules, parsers, checks, redesign snapshots,
and reporters live as focused modules inside `scripts/slop_lint_pkg/`.
"""

from __future__ import annotations

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from slop_lint_pkg import (  # noqa: E402, F401
    CATEGORY_CAP,
    COMPUTED_RULES,
    COMPUTED_THRESHOLDS,
    COPY_AND_PROOF_RULES,
    Doc,
    Finding,
    GRADE_BANDS,
    PRESERVATION_RULES,
    RULES,
    Rule,
    SEVERITY_ORDER,
    SEVERITY_POINTS,
    SUPPRESS_RE,
    SuppressionMap,
    TextIndex,
    VERSION,
    VISUAL_CSS_RULES,
    all_rule_metadata,
    analyze_doc,
    build_snapshot,
    collect_files,
    compare_snapshots,
    extract_inventory,
    list_rules,
    load_config,
    load_snapshot,
    main,
    render_markdown,
    render_sarif,
    render_text,
    run,
    score,
)

if __name__ == "__main__":
    raise SystemExit(main())
