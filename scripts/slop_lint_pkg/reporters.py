"""Output renderers (text, markdown, SARIF) and rule catalog printer."""

from __future__ import annotations

import json

from .checks import RULES
from .models import SEVERITY_ORDER, SEVERITY_POINTS, VERSION
from .rules_visual import COMPUTED_RULES, COMPUTED_THRESHOLDS, PRESERVATION_RULES

def render_text(result: dict, use_color: bool, quiet: bool = False) -> str:
    def c(code: str, s: str) -> str:
        return f"\033[{code}m{s}\033[0m" if use_color else s

    sev_color = {"critical": "91", "high": "93", "medium": "33", "low": "90"}
    lines: list[str] = []
    if not quiet:
        lines.extend([f"anti-slop-web {VERSION}", ""])
        by_file: dict[str, list[dict]] = {}
        for f in result["findings"]:
            by_file.setdefault(f["file"], []).append(f)

        if not result["findings"]:
            lines.append(c("92", "No slop patterns found."))
        for file, items in by_file.items():
            fmeta = next((fs for fs in result["file_scores"] if fs["file"] == file), None)
            badge = f"  ({fmeta['score']}/100 {fmeta['grade']})" if fmeta else ""
            lines.append(c("1", file) + c("90", badge))
            for f in sorted(items, key=lambda x: (x["line"], SEVERITY_ORDER[x["severity"]], x["rule"])):
                loc = f"{f['line']:>4}"
                sev = c(sev_color.get(f["severity"], "0"), f"{f['severity']:<8}")
                lines.append(f"  {loc}  {sev} {f['rule']:<25} {f['excerpt']}")
                lines.append(f"        {c('90', '-> ' + f['hint'])}")
            lines.append("")

        if len(result["file_scores"]) > 1:
            lines.append(c("1", "Per-file summary"))
            for fs in result["file_scores"]:
                fc = "92" if fs["score"] >= result["min_score"] else ("93" if fs["score"] >= 65 else "91")
                sc_str = f"{fs['score']:>5.1f}"
                lines.append(
                    f"  {c(fc, sc_str)} ({fs['grade']})  "
                    f"{fs['findings']:>2} finding(s)  {fs['file']}"
                )
            lines.append("")

    s = result["score"]
    grade = result["grade"]
    color = "92" if s >= result["min_score"] else "93" if s >= 65 else "91"
    verdict = c("92", "PASS") if result["passed"] else c("91", "FAIL")
    lines.append("-" * 68)
    sup_note = f" · {result['suppressed']} suppressed" if result.get("suppressed") else ""
    lines.append(
        f"{verdict}  score {c(color, str(s) + '/100')} ({grade}) · "
        f"{result['files']} file(s) · {result['words']:,} words · "
        f"{len(result['findings'])} finding(s){sup_note}"
    )
    if result["breakdown"]:
        parts = ", ".join(f"{k} -{v:g}" for k, v in result["breakdown"].items())
        lines.append(f"deductions: {parts}")
    pres = result.get("preservation")
    if pres is not None:
        sd = pres["score_delta"]
        sign = "+" if sd >= 0 else ""
        p_verdict = c("92", "KEPT") if pres["passed"] else c("91", "DROPPED")
        lines.append(
            f"redesign: {p_verdict}  score {pres['before_score']} -> {pres['after_score']} ({sign}{sd:g}) · "
            f"findings {pres['before_findings']} -> {pres['after_findings']}"
        )
        miss = pres["missing"]
        summary_bits = []
        for k in ("links", "forms", "inputs", "handlers", "ids"):
            total_k = pres["before_counts"].get(k, 0)
            kept_k = pres["kept_counts"].get(k, 0)
            if total_k > 0:
                summary_bits.append(f"{k} {kept_k}/{total_k}")
        if summary_bits:
            lines.append("wiring:   " + " · ".join(summary_bits))
        if not quiet:
            for kind, label, fmt_fn in (
                ("links", "dropped link", lambda x: f"{x['href']} (from {x['file']}:{x['line']})"),
                ("forms", "dropped form", lambda x: f"{x['key']} (from {x['file']}:{x['line']})"),
                ("inputs", "dropped input", lambda x: f"{x['key']} (from {x['file']}:{x['line']})"),
                ("handlers", "dropped handler", lambda x: f"{x['key']} (from {x['file']}:{x['line']})"),
                ("ids", "dropped #id", lambda x: f"#{x['id']} (from {x['file']}:{x['line']})"),
            ):
                for item in miss.get(kind, []):
                    lines.append(f"  {c('91', label):<18} {fmt_fn(item)}")
            if pres.get("strict_headings"):
                for item in miss.get("headings", []):
                    lines.append(
                        f"  {c('91', 'dropped heading'):<18} <{item['tag']}> {item['text']} "
                        f"(from {item['file']}:{item['line']})"
                    )
            for w in pres.get("warnings", []):
                lines.append(f"  {c('93', 'note:')} {w}")
    if result.get("snapshot_saved"):
        snap_info = result["snapshot_saved"]
        cnt = snap_info["counts"]
        lines.append(
            f"snapshot saved: {snap_info['path']} "
            f"(links {cnt['links']}, forms {cnt['forms']}, inputs {cnt['inputs']}, "
            f"handlers {cnt['handlers']}, ids {cnt['ids']}, headings {cnt['headings']})"
        )
    if not result["passed"] and result.get("reasons"):
        lines.append("reasons: " + "; ".join(result["reasons"]))
    return "\n".join(lines)


def render_markdown(result: dict) -> str:
    status = "PASS" if result["passed"] else "FAIL"
    lines = [
        f"## anti-slop-web {VERSION} - {status} ({result['score']}/100, Grade {result['grade']})",
        "",
        f"- **Files scanned:** {result['files']} ({result['words']:,} words)",
        f"- **Findings:** {len(result['findings'])} ({result['critical']} critical, {result['suppressed']} suppressed)",
        f"- **Threshold:** >= {result['min_score']:g}",
    ]
    if result["breakdown"]:
        ded = ", ".join(f"`{k}` -{v:g}" for k, v in result["breakdown"].items())
        lines.append(f"- **Deductions:** {ded}")
    if result.get("reasons"):
        lines.append(f"- **Failure reasons:** {'; '.join(result['reasons'])}")

    if result["findings"]:
        lines.extend(
            [
                "",
                "| File | Line | Severity | Rule | Excerpt | Suggested fix |",
                "|---|---:|---|---|---|---|",
            ]
        )
        for f in result["findings"]:
            ex = f["excerpt"].replace("|", "\\|")
            hint = f["hint"].replace("|", "\\|")
            lines.append(
                f"| `{f['file']}` | {f['line']} | **{f['severity']}** | `{f['rule']}` | {ex} | {hint} |"
            )
    else:
        lines.extend(["", "No slop patterns found."])

    pres = result.get("preservation")
    if pres is not None:
        sd = pres["score_delta"]
        sign = "+" if sd >= 0 else ""
        p_status = "PASS" if pres["passed"] else "FAIL"
        lines.extend(
            [
                "",
                f"### Redesign preservation check - {p_status}",
                "",
                f"- **Score delta:** {pres['before_score']} -> {pres['after_score']} (`{sign}{sd:g}`)",
                f"- **Findings delta:** {pres['before_findings']} -> {pres['after_findings']}",
                f"- **Blocking dropped items:** {pres['blocking_count']}",
            ]
        )
        for w in pres.get("warnings", []):
            lines.append(f"- **Warning:** {w}")
        rows = []
        for kind, key_name in (
            ("links", "href"),
            ("forms", "key"),
            ("inputs", "key"),
            ("handlers", "key"),
            ("ids", "id"),
        ):
            for it in pres["missing"].get(kind, []):
                val = f"#{it[key_name]}" if kind == "ids" else it[key_name]
                rows.append((kind, val, f"{it['file']}:{it['line']}"))
        if pres.get("strict_headings"):
            for it in pres["missing"].get("headings", []):
                rows.append(("headings", f"<{it['tag']}> {it['text']}", f"{it['file']}:{it['line']}"))
        if rows:
            lines.extend(["", "| Kind | Missing item | Original location |", "|---|---|---|"])
            for kind, val, loc in rows:
                safe_val = val.replace("|", "\\|")
                lines.append(f"| `{kind}` | `{safe_val}` | `{loc}` |")
    return "\n".join(lines)


def render_sarif(result: dict) -> str:
    level_map = {
        "critical": "error",
        "high": "error",
        "medium": "warning",
        "low": "note",
    }
    all_meta = dict(all_rule_metadata())
    all_meta.update(PRESERVATION_RULES)
    rules_sarif = [
        {
            "id": rid,
            "shortDescription": {"text": msg},
            "help": {"text": hint},
            "properties": {"category": cat, "severity": sev},
        }
        for rid, (cat, sev, msg, hint) in sorted(all_meta.items())
    ]
    sarif_results = [
        {
            "ruleId": f["rule"],
            "level": level_map.get(f["severity"], "warning"),
            "message": {"text": f"{f['message']} Hint: {f['hint']} (match: {f['excerpt']})"},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": f["file"].replace("\\", "/")},
                        "region": {"startLine": f["line"]},
                    }
                }
            ],
        }
        for f in result["findings"]
    ]
    pres = result.get("preservation")
    if pres is not None:
        kind_to_rule = (
            ("links", "redesign.dropped-link", "href", "error"),
            ("forms", "redesign.dropped-form", "key", "error"),
            ("inputs", "redesign.dropped-input", "key", "error"),
            ("handlers", "redesign.dropped-handler", "key", "error"),
            ("ids", "redesign.dropped-id", "id", "warning"),
        )
        for kind, rid, key_name, lvl in kind_to_rule:
            for it in pres["missing"].get(kind, []):
                val = f"#{it[key_name]}" if kind == "ids" else it[key_name]
                sarif_results.append(
                    {
                        "ruleId": rid,
                        "level": lvl,
                        "message": {"text": f"{PRESERVATION_RULES[rid][2]} Missing: {val}"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": it["file"]},
                                    "region": {"startLine": it["line"]},
                                }
                            }
                        ],
                    }
                )
        if pres.get("strict_headings"):
            for it in pres["missing"].get("headings", []):
                rid = "redesign.dropped-heading"
                sarif_results.append(
                    {
                        "ruleId": rid,
                        "level": "warning",
                        "message": {"text": f"{PRESERVATION_RULES[rid][2]} Missing: <{it['tag']}> {it['text']}"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": it["file"]},
                                    "region": {"startLine": it["line"]},
                                }
                            }
                        ],
                    }
                )
    payload = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "anti-slop-web",
                        "version": VERSION,
                        "rules": rules_sarif,
                    }
                },
                "results": sarif_results,
            }
        ],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def all_rule_metadata() -> dict[str, tuple[str, str, str, str]]:
    meta: dict[str, tuple[str, str, str, str]] = {}
    for rule in RULES:
        meta[rule.id] = (rule.category, rule.severity, rule.message, rule.hint)
    for rid, tup in COMPUTED_RULES.items():
        meta[rid] = tup
    return meta


def list_rules() -> str:
    meta = all_rule_metadata()
    thresholds: dict[str, int] = dict(COMPUTED_THRESHOLDS)
    for r in RULES:
        if r.count_over:
            thresholds[r.id] = r.count_over
    lines = [f"{'ID':<27}{'CAT':<11}{'SEV':<9}{'PTS':<5}MESSAGE"]
    for rid, (cat, sev, msg, _) in sorted(meta.items(), key=lambda kv: (kv[1][0], kv[0])):
        extra = f" [threshold: >{thresholds[rid]}]" if rid in thresholds else ""
        lines.append(f"{rid:<27}{cat:<11}{sev:<9}{SEVERITY_POINTS[sev]:<5.1f}{msg}{extra}")
    lines.append(f"\nTotal rules: {len(meta)}")
    lines.append("\nRedesign preservation rules (--before / --kept):")
    for rid, (cat, sev, msg, _) in sorted(PRESERVATION_RULES.items()):
        lines.append(f"{rid:<27}{cat:<11}{sev:<9}{chr(45):<5}{msg}")
    return "\n".join(lines)

