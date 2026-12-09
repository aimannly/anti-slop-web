#!/usr/bin/env python3
"""Evaluate slop_lint precision, recall, FPR, and FNR on a labeled HTML/CSS/TSX corpus.

Default corpus lives in `tests/corpus/clean/` (expected PASS) and
`tests/corpus/slop/` (expected FAIL). Drop your own saved real-world pages
into either folder to benchmark false positives and false negatives on live
sites outside this repository.

Usage:
    python3 scripts/eval_corpus.py
    python3 scripts/eval_corpus.py --corpus tests/corpus --min-score 85 --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import slop_lint  # noqa: E402

VERSION = "3.0.0"


def evaluate_corpus(
    corpus_dir: Path,
    *,
    min_score: float = 85.0,
    check_contrast: bool = True,
) -> dict:
    clean_dir = corpus_dir / "clean"
    slop_dir = corpus_dir / "slop"
    if not clean_dir.is_dir() or not slop_dir.is_dir():
        raise FileNotFoundError(
            f"Corpus directory must contain 'clean/' and 'slop/' subfolders: {corpus_dir}"
        )

    clean_files = slop_lint.collect_files([str(clean_dir)], [])
    slop_files = slop_lint.collect_files([str(slop_dir)], [])

    tp = fp = tn = fn = 0
    rows: list[dict] = []

    def _run_one(path: Path, expected_slop: bool) -> dict:
        rel = str(path.relative_to(corpus_dir))
        doc = slop_lint.Doc(path, rel, skip_code=True, mode="auto")
        findings, _ = slop_lint.analyze_doc(
            doc, lang_setting="auto", check_contrast=check_contrast
        )
        total, grade, _ = slop_lint.score(findings)
        has_critical = any(f.severity == "critical" for f in findings)
        predicted_slop = (total < min_score) or has_critical
        top_rules = sorted({f.rule for f in findings})[:6]
        return {
            "file": rel,
            "expected": "slop" if expected_slop else "clean",
            "predicted": "slop" if predicted_slop else "clean",
            "correct": predicted_slop == expected_slop,
            "score": round(total, 1),
            "grade": grade,
            "findings": len(findings),
            "critical": has_critical,
            "top_rules": top_rules,
        }

    for f in clean_files:
        row = _run_one(f, expected_slop=False)
        if row["predicted"] == "slop":
            fp += 1
        else:
            tn += 1
        rows.append(row)

    for f in slop_files:
        row = _run_one(f, expected_slop=True)
        if row["predicted"] == "slop":
            tp += 1
        else:
            fn += 1
        rows.append(row)

    precision = tp / (tp + fp) if (tp + fp) else 1.0
    recall = tp / (tp + fn) if (tp + fn) else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    fnr = fn / (fn + tp) if (fn + tp) else 0.0

    return {
        "version": VERSION,
        "corpus": str(corpus_dir),
        "min_score": min_score,
        "check_contrast": check_contrast,
        "counts": {
            "clean": len(clean_files),
            "slop": len(slop_files),
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn,
        },
        "metrics": {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "fpr": round(fpr, 4),
            "fnr": round(fnr, 4),
        },
        "files": rows,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Measure precision, recall, FPR, and FNR of slop_lint on a labeled corpus."
    )
    parser.add_argument(
        "--corpus",
        default="tests/corpus",
        help="Directory containing clean/ and slop/ subdirectories (default: tests/corpus).",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=85.0,
        help="Passing score threshold (default: 85.0).",
    )
    parser.add_argument(
        "--no-contrast",
        action="store_true",
        help="Skip WCAG contrast check during corpus evaluation.",
    )
    parser.add_argument("--min-f1", type=float, default=0.85, help="Minimum F1 score to exit 0 (default: 0.85).")
    parser.add_argument("--strict", action="store_true", help="Require 0 FP and 0 FN to exit 0.")
    parser.add_argument("--json", action="store_true", help="Print JSON report.")
    args = parser.parse_args(argv)

    try:
        report = evaluate_corpus(
            Path(args.corpus),
            min_score=args.min_score,
            check_contrast=not args.no_contrast,
        )
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    total_files = report["counts"]["clean"] + report["counts"]["slop"]
    if total_files == 0:
        report["status"] = "empty"
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(f"anti-slop-web corpus eval {VERSION} ({report['corpus']})")
            print("  Status: EMPTY (0 clean, 0 slop). Populate real-world HTML pages and log them in SOURCES.md.")
        return 0

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        c = report["counts"]
        m = report["metrics"]
        print(f"anti-slop-web corpus eval {VERSION} ({report['corpus']})")
        print(
            f"  Clean: {c['clean']} (TN={c['tn']}, FP={c['fp']}) | "
            f"Slop: {c['slop']} (TP={c['tp']}, FN={c['fn']})"
        )
        print(
            f"  Precision={m['precision']:.2%}  Recall={m['recall']:.2%}  "
            f"F1={m['f1']:.2%}  FPR={m['fpr']:.2%}  FNR={m['fnr']:.2%}"
        )
        print("-" * 72)
        for r in report["files"]:
            mark = "OK  " if r["correct"] else "MISS"
            rules = ", ".join(r["top_rules"]) if r["top_rules"] else "-"
            print(
                f"  [{mark}] {r['file']:<34} exp={r['expected']:<5} "
                f"got={r['predicted']:<5} score={r['score']:5.1f} ({r['grade']})  {rules}"
            )

    if args.strict:
        return 0 if (report["counts"]["fp"] == 0 and report["counts"]["fn"] == 0) else 1
    return 0 if report["metrics"]["f1"] >= args.min_f1 else 1


if __name__ == "__main__":
    raise SystemExit(main())
