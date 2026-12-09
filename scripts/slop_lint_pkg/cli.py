"""CLI argument parser, config loader, file collector, and runner."""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import sys
from pathlib import Path

from .agent_read import check_agent_read
from .code_hygiene import check_js_error_masking, check_supply_chain
from .checks import analyze_doc, score
from .design_check import check_against_design, parse_design
from .facts_check import check_against_facts, parse_facts
from .models import SEVERITY_ORDER, VERSION, Finding
from .parser import Doc
from .redesign import build_snapshot, compare_snapshots, load_snapshot
from .reporters import list_rules, render_markdown, render_sarif, render_text
from .rules_visual import ALL_EXT, SKIP_DIRS


def _safe_relpath(path: Path | str, start: Path | str) -> str:
    """Cross-drive safe os.path.relpath (Windows C: vs E: raises ValueError)."""
    try:
        return os.path.relpath(path, start)
    except ValueError:
        return str(Path(path).resolve())


def _configure_utf8_stdio() -> None:
    """Prevent Windows cp1252 UnicodeEncodeError when printing UTF-8 output."""
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass


def load_config(config_path: str | None, targets: list[str], disabled: bool) -> tuple[dict, str | None]:
    if disabled:
        return {}, None
    candidates: list[Path] = []
    if config_path:
        p = Path(config_path)
        if not p.exists():
            raise FileNotFoundError(f"config not found: {config_path}")
        candidates.append(p)
    else:
        for t in targets:
            tp = Path(t)
            base = tp if tp.is_dir() else tp.parent
            if (base / ".sloplint.json").is_file():
                candidates.append(base / ".sloplint.json")
                break
        if (Path.cwd() / ".sloplint.json").is_file():
            candidates.append(Path.cwd() / ".sloplint.json")

    for c in candidates:
        data = json.loads(c.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"invalid config (expected JSON object): {c}")
        return data, str(c)
    return {}, None


def _matches_exclude(path: Path, excludes: list[str]) -> bool:
    if not excludes:
        return False
    try:
        rel_posix = Path(_safe_relpath(path, Path.cwd())).as_posix()
    except ValueError:
        rel_posix = path.as_posix()
    name = path.name
    for pat in excludes:
        pat_norm = pat.replace("\\", "/")
        if fnmatch.fnmatchcase(rel_posix, pat_norm) or fnmatch.fnmatchcase(name, pat_norm):
            return True
        if pat_norm.startswith("**/") and fnmatch.fnmatchcase(rel_posix, pat_norm[3:]):
            return True
        if path.match(pat_norm):
            return True
    return False


def collect_files(targets: list[str], excludes: list[str]) -> list[Path]:
    files: list[Path] = []
    for target in targets:
        p = Path(target)
        if p.is_file():
            if not _matches_exclude(p, excludes):
                files.append(p)
            continue
        if not p.exists():
            raise FileNotFoundError(target)
        for root, dirs, names in os.walk(p):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for name in sorted(names):
                f = Path(root) / name
                if f.suffix.lower() not in ALL_EXT:
                    continue
                if _matches_exclude(f, excludes):
                    continue
                files.append(f)
    return sorted(set(files))



def run(args: argparse.Namespace) -> int:
    if args.before and args.kept:
        print("slop_lint: --before and --kept cannot be used together", file=sys.stderr)
        return 2
    if args.kept_only and not args.kept:
        print("slop_lint: --kept-only requires --kept <snapshot.json>", file=sys.stderr)
        return 2

    facts_contract = None
    if getattr(args, "facts", None):
        try:
            facts_contract = parse_facts(Path(args.facts))
        except OSError as exc:
            print(f"slop_lint: cannot read --facts {args.facts}: {exc}", file=sys.stderr)
            return 2

    design_contract = None
    if getattr(args, "design", None):
        try:
            design_contract = parse_design(Path(args.design))
        except OSError as exc:
            print(f"slop_lint: cannot read --design {args.design}: {exc}", file=sys.stderr)
            return 2

    before_snap: dict | None = None
    if args.kept:
        try:
            before_snap = load_snapshot(Path(args.kept))
        except (FileNotFoundError, ValueError, json.JSONDecodeError, OSError) as exc:
            print(f"slop_lint: {exc}", file=sys.stderr)
            return 2

    try:
        cfg, cfg_used = load_config(args.config, args.paths, args.no_config)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"slop_lint: config error: {exc}", file=sys.stderr)
        return 2

    min_score = args.min_score if args.min_score is not None else float(cfg.get("min_score", 85.0))
    lang_setting = args.lang if args.lang is not None else str(cfg.get("lang", "auto"))
    excludes = list(cfg.get("exclude", [])) + list(args.exclude or [])
    disabled_rules = set(cfg.get("disable", [])) | set(args.disable or [])
    overrides = dict(cfg.get("severity_override", {}))
    lint_code = bool(args.lint_code or cfg.get("lint_code_blocks", False))
    check_contrast = bool(args.check_contrast or cfg.get("check_contrast", False))
    per_file_gate = bool(args.per_file or cfg.get("per_file", False))
    fail_on = args.fail_on or str(cfg.get("fail_on", "critical"))

    try:
        files = collect_files(args.paths, excludes)
    except FileNotFoundError as exc:
        print(f"slop_lint: not found: {exc}", file=sys.stderr)
        return 2
    if not files:
        print("slop_lint: no scannable frontend files found", file=sys.stderr)
        return 2

    all_findings: list[Finding] = []
    file_scores: list[dict] = []
    docs_loaded: list[Doc] = []
    total_words = 0
    total_suppressed = 0

    for path in files:
        rel = _safe_relpath(path, Path.cwd())
        try:
            doc = Doc(path, rel, skip_code=not lint_code, mode=args.mode)
        except OSError as exc:
            print(f"slop_lint: cannot read {rel}: {exc}", file=sys.stderr)
            continue
        docs_loaded.append(doc)
        total_words += doc.word_count
        f_list, sup = analyze_doc(
            doc,
            lang_setting=lang_setting,
            disabled_rules=disabled_rules,
            overrides=overrides,
            min_severity=args.min_severity,
            check_contrast=check_contrast,
        )
        if facts_contract is not None:
            f_list.extend(check_against_facts(doc, facts_contract))
        if design_contract is not None:
            f_list.extend(check_against_design(doc, design_contract))
        if getattr(args, "check_agent_read", False):
            f_list.extend(check_agent_read(doc))
        if getattr(args, "check_code", False):
            f_list.extend(check_js_error_masking(doc))
        total_suppressed += sup
        all_findings.extend(f_list)
        fs_score, fs_grade, fs_breakdown = score(f_list)
        file_scores.append(
            {
                "file": rel,
                "score": fs_score,
                "grade": fs_grade,
                "words": doc.word_count,
                "findings": len(f_list),
                "is_full_document": doc.is_full_document,
                "breakdown": fs_breakdown,
            }
        )

    if getattr(args, "check_code", False):
        checked_dirs: set[Path] = set()
        for t in args.paths:
            tp = Path(t)
            d = tp if tp.is_dir() else tp.parent
            if d not in checked_dirs:
                checked_dirs.add(d)
                all_findings.extend(check_supply_chain(d))
    total, grade, breakdown = score(all_findings)
    critical = sum(1 for f in all_findings if f.severity == "critical")
    fail_rank = SEVERITY_ORDER[fail_on]
    blocking = sum(1 for f in all_findings if SEVERITY_ORDER[f.severity] <= fail_rank)

    reasons: list[str] = []
    if not args.kept_only:
        if total < min_score:
            reasons.append(f"score below {min_score:g}")
        if blocking > 0:
            label = "critical" if fail_on == "critical" else f"{fail_on}+"
            reasons.append(f"{blocking} {label} finding(s)")
        if per_file_gate:
            failing_files = [fs["file"] for fs in file_scores if fs["score"] < min_score]
            if failing_files:
                reasons.append(f"{len(failing_files)} file(s) below {min_score:g}")

    snapshot_saved: dict | None = None
    if args.before:
        snap = build_snapshot(
            args.paths,
            docs_loaded,
            total,
            grade,
            len(all_findings),
            total_suppressed,
        )
        out_path = Path(args.before)
        try:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"slop_lint: cannot write snapshot {out_path}: {exc}", file=sys.stderr)
            return 2
        snapshot_saved = {"path": str(out_path), "counts": snap["counts"]}

    preservation: dict | None = None
    if before_snap is not None:
        preservation = compare_snapshots(
            before_snap,
            docs_loaded,
            total,
            len(all_findings),
            total_suppressed,
            before_path=str(args.kept),
            allow_drop=args.allow_drop,
            strict_headings=args.strict_headings,
            ignore_ids=args.ignore_ids,
        )
        if not preservation["passed"]:
            reasons.append(
                f"{preservation['blocking_count']} dropped wiring item(s) vs {args.kept}"
            )

    passed = True if args.before else (len(reasons) == 0)
    sorted_findings = sorted(
        all_findings,
        key=lambda f: (f.file, f.line, SEVERITY_ORDER[f.severity], f.rule),
    )
    result = {
        "tool": "slop_lint",
        "version": VERSION,
        "score": total,
        "grade": grade,
        "passed": passed,
        "min_score": min_score,
        "critical": critical,
        "suppressed": total_suppressed,
        "files": len(files),
        "words": total_words,
        "breakdown": breakdown,
        "reasons": reasons,
        "config": cfg_used,
        "file_scores": file_scores,
        "findings": [f.as_dict() for f in sorted_findings],
    }
    if snapshot_saved is not None:
        result["snapshot_saved"] = snapshot_saved
    if preservation is not None:
        result["preservation"] = preservation

    fmt = "json" if args.json else args.format
    if fmt == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif fmt == "markdown":
        print(render_markdown(result))
    elif fmt == "sarif":
        print(render_sarif(result))
    else:
        print(
            render_text(
                result,
                use_color=sys.stdout.isatty() and not args.no_color,
                quiet=args.quiet,
            )
        )
    return 0 if passed else 1


def main(argv: list[str] | None = None) -> int:
    _configure_utf8_stdio()
    parser = argparse.ArgumentParser(
        prog="slop_lint",
        description="Detect AI-generated website cliches in HTML/CSS/Tailwind/Vue/Svelte/Astro/JSX/TSX.",
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=["."],
        help="files or directories (default: .)",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=None,
        help="minimum passing score (default: 85, or config value)",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json", "markdown", "sarif"),
        default="text",
        help="output format (default: text)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="shorthand for --format json",
    )
    parser.add_argument(
        "--lang",
        choices=("auto", "en", "id", "all"),
        default=None,
        help="copy rule language pack (default: auto)",
    )
    parser.add_argument(
        "--mode",
        choices=("auto", "document", "component"),
        default="auto",
        help="treat markup files as full documents or fragments (default: auto)",
    )
    parser.add_argument(
        "--disable",
        action="append",
        default=[],
        metavar="RULE",
        help="disable rule ID or glob (e.g. css.purple, copy.id.*), repeatable",
    )
    parser.add_argument(
        "--min-severity",
        choices=("critical", "high", "medium", "low"),
        default="low",
        help="hide findings below this severity (default: low)",
    )
    parser.add_argument(
        "--fail-on",
        choices=("critical", "high", "medium", "low"),
        default=None,
        help="fail immediately on any finding at or above this severity (default: critical)",
    )
    parser.add_argument(
        "--per-file",
        action="store_true",
        help="fail if any individual file scores below --min-score",
    )
    parser.add_argument(
        "--facts",
        metavar="FACTS_MD",
        help="verify claims, prices, certifications, and absent sections against FACTS.md",
    )
    parser.add_argument(
        "--design",
        metavar="DESIGN_MD",
        help="verify CSS colors and primary fonts against :root tokens in DESIGN.md",
    )
    parser.add_argument(
        "--check-code",
        action="store_true",
        help="check JS/TS empty catch error masking and lockfile/requirements anti-slopsquatting hygiene",
    )
    parser.add_argument(
        "--check-agent-read",
        action="store_true",
        help="audit initial static HTML for AI buyer-agent readability and JSON-LD parity",
    )
    parser.add_argument(
        "--check-contrast",
        action="store_true",
        help="also audit WCAG 2.1 AA contrast of resolvable CSS color pairs",
    )
    parser.add_argument(
        "--lint-code",
        action="store_true",
        help="also scan text inside <code>/<pre> blocks (skipped by default)",
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="glob to exclude, repeatable (e.g. '**/legacy/*')",
    )
    parser.add_argument("--config", help="path to .sloplint.json config file")
    parser.add_argument(
        "--no-config",
        action="store_true",
        help="ignore .sloplint.json discovery",
    )
    parser.add_argument("--no-color", action="store_true", help="disable ANSI colour")
    parser.add_argument("--quiet", action="store_true", help="print summary line only")
    parser.add_argument(
        "--before",
        metavar="SNAPSHOT",
        help="record baseline wiring snapshot (links, forms, inputs, handlers, ids, headings) to JSON and exit 0",
    )
    parser.add_argument(
        "--kept",
        metavar="SNAPSHOT",
        help="verify all real wiring items from a --before snapshot still exist after redesign",
    )
    parser.add_argument(
        "--kept-only",
        action="store_true",
        help="when used with --kept, fail only on dropped wiring (ignore lint score threshold)",
    )
    parser.add_argument(
        "--allow-drop",
        action="append",
        default=[],
        metavar="PATTERN",
        help="approve removing a specific href, form, input, handler, or #id (glob allowed), repeatable",
    )
    parser.add_argument(
        "--strict-headings",
        action="store_true",
        help="fail --kept if any h1-h3 heading text from the --before snapshot changed or vanished",
    )
    parser.add_argument(
        "--ignore-ids",
        action="store_true",
        help="do not fail --kept when structural/anchor #id attributes are renamed or removed",
    )
    parser.add_argument("--list-rules", action="store_true", help="print the full rule table")
    parser.add_argument("--version", action="version", version=f"slop_lint {VERSION}")
    args = parser.parse_args(argv)
    if args.list_rules:
        print(list_rules())
        return 0
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
