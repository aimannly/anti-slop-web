#!/usr/bin/env python3
"""cleanroom_mcp.py - Zero-dependency stdio MCP server for anti-slop-web.

Exposes the Clean-Room Rebuild loop (Study -> Build -> Check) and deterministic
anti-slop quality gates to OpenCode, Claude Code, Gemini CLI, and any MCP client
using only the Python 3.11+ standard library (JSON-RPC 2.0 over stdio).

Tools exposed:
  - cleanroom_study   : Extract measured visual/motion blueprint (1440/768/390px),
                        zero source HTML/CSS/JS copied.
  - cleanroom_compare : Verify a rebuilt HTML page against a cleanroom_spec.json.
  - slop_lint         : Run deterministic anti-slop linter + WCAG contrast check.
  - token_contrast    : Audit a hex color pair or HTML/CSS file (WCAG + APCA).
  - deal_spec         : Deal a non-slop design direction (palette, font, hero).

Usage:
    python3 scripts/cleanroom_mcp.py                       # run stdio MCP server
    python3 scripts/cleanroom_mcp.py --list-tools          # print tool schemas
    python3 scripts/cleanroom_mcp.py --print-opencode-config
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

VERSION = "3.0.4"
SERVER_NAME = "anti-slop-cleanroom"
DEFAULT_PROTOCOL_VERSION = "2025-03-26"
SUPPORTED_PROTOCOL_VERSIONS = (
    "2025-03-26",
    "2024-11-05",
    "2024-10-07",
)

_SCRIPTS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _SCRIPTS_DIR.parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

SERVER_INSTRUCTIONS = (
    "Use anti-slop-cleanroom for the Clean-Room Website Rebuild workflow "
    "(Study -> Build -> Check). Call cleanroom_study on a reference URL or HTML "
    "file first to obtain DESIGN_BLUEPRINT.md, cleanroom_spec.json, and viewport "
    "screenshots (1440/768/390px) without copying raw HTML/CSS/JS. Build 100% "
    "original semantic code from those measured specs for the user's own product, "
    "then call cleanroom_compare and slop_lint until all checks PASS."
)

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "cleanroom_study",
        "description": (
            "Stage 1 (Study): Capture a Clean-Room Website Design & Motion Blueprint "
            "at 1440/768/390px via Headless Chromium. Extracts layout geometry, section "
            "cadence, computed typography, WCAG/APCA palette, radii/shadows, CSS "
            "transitions, @keyframes, and live :hover deltas into DESIGN_BLUEPRINT.md "
            "and cleanroom_spec.json with zero source HTML/CSS/JS copied."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "description": "Reference website URL (https://...) or path to a local HTML file.",
                },
                "is_file": {
                    "type": "boolean",
                    "description": "Set true when target is a local HTML file path (auto-detected if omitted).",
                },
                "slug": {
                    "type": "string",
                    "description": "Optional directory slug under references/cleanroom/<slug>/.",
                },
                "out_dir": {
                    "type": "string",
                    "description": "Optional explicit output directory for cleanroom_spec.json, DESIGN_BLUEPRINT.md, and PNGs.",
                },
                "capture_screenshots": {
                    "type": "boolean",
                    "description": "Save desktop_1440.png, tablet_768.png, and mobile_390.png (default true).",
                    "default": True,
                },
            },
            "required": ["target"],
            "additionalProperties": False,
        },
    },
    {
        "name": "cleanroom_compare",
        "description": (
            "Stage 3 (Check -> Refine): Compare an originally rebuilt HTML file against "
            "a reference cleanroom_spec.json. Verifies zero horizontal overflow across "
            "1440/768/390px, body font size parity, H1/body scale ratio, section cadence, "
            "WCAG AA body contrast, motion presence, and slop_lint >= 85 (0 critical)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "build_file": {
                    "type": "string",
                    "description": "Path to the rebuilt HTML file to verify.",
                },
                "against_spec": {
                    "type": "string",
                    "description": "Path to the reference cleanroom_spec.json produced by cleanroom_study.",
                },
            },
            "required": ["build_file", "against_spec"],
            "additionalProperties": False,
        },
    },
    {
        "name": "slop_lint",
        "description": (
            "Run the offline deterministic anti-slop-web linter on a file or directory "
            "(HTML, CSS, Tailwind, JSX/TSX, Vue, Svelte, Astro). Returns score (0-100), "
            "grade, critical count, WCAG contrast checks, and actionable replacement hints."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "description": "File or directory path to lint.",
                },
                "min_score": {
                    "type": "number",
                    "description": "Minimum passing score (default 85).",
                    "default": 85,
                },
                "check_contrast": {
                    "type": "boolean",
                    "description": "Include deterministic WCAG AA contrast audit (default true).",
                    "default": True,
                },
                "before_snapshot": {
                    "type": "string",
                    "description": "Optional path to save a Mode B redesign baseline snapshot JSON.",
                },
                "kept_snapshot": {
                    "type": "string",
                    "description": "Optional path to an existing baseline snapshot JSON to verify zero dropped links/forms/handlers.",
                },
                "max_findings": {
                    "type": "integer",
                    "description": "Maximum number of findings to return in payload (default 30).",
                    "default": 30,
                },
            },
            "required": ["target"],
            "additionalProperties": False,
        },
    },
    {
        "name": "token_contrast",
        "description": (
            "Audit WCAG 2.1/2.2 AA/AAA and APCA contrast for either a single foreground/background "
            "color pair (fg + bg) or an HTML/CSS file (target), with nearest passing hex suggestions."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "fg": {
                    "type": "string",
                    "description": "Foreground color (hex, rgb, hsl, or CSS name) for pair check.",
                },
                "bg": {
                    "type": "string",
                    "description": "Background color (hex, rgb, hsl, or CSS name) for pair check.",
                },
                "target": {
                    "type": "string",
                    "description": "HTML or CSS file path to audit all detected color pairs.",
                },
                "suggest": {
                    "type": "boolean",
                    "description": "Compute nearest accessible foreground hex for failing pairs (default true).",
                    "default": True,
                },
                "failures_only": {
                    "type": "boolean",
                    "description": "When auditing a file, return only AA-failing pairs (default false).",
                    "default": False,
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "deal_spec",
        "description": (
            "Deal a deterministic, non-slop design direction (WCAG+APCA verified palette, "
            "font pairing, hero layout, interactive moments, and DESIGN.md starter) for a "
            "greenfield website without copying generic AI defaults."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "kind": {
                    "type": "string",
                    "enum": ["software", "tech", "gaming", "product", "service", "place"],
                    "description": "Business kind (default software).",
                    "default": "software",
                },
                "seed": {
                    "type": "integer",
                    "description": "Optional integer seed for reproducible dealing.",
                },
                "hero": {
                    "type": "string",
                    "description": "Optional hero layout override (split, centred, product, photo, place, collage, editorial, word, film, statement, triptych).",
                },
                "project_name": {
                    "type": "string",
                    "description": "Project title used in rendered DESIGN.md (default Project).",
                    "default": "Project",
                },
                "write_design": {
                    "type": "string",
                    "description": "Optional output path to write the generated DESIGN.md file.",
                },
            },
            "additionalProperties": False,
        },
    },
]


def _resolve_path(raw: str) -> Path:
    p = Path(raw).expanduser()
    if not p.is_absolute():
        candidate = (Path.cwd() / p).resolve()
        if candidate.exists():
            return candidate
        repo_candidate = (_REPO_ROOT / p).resolve()
        if repo_candidate.exists():
            return repo_candidate
        return candidate
    return p.resolve()


def _handle_cleanroom_study(args: dict[str, Any]) -> dict[str, Any]:
    import cleanroom_study  # type: ignore[import-not-found]

    raw_target = str(args.get("target", "")).strip()
    if not raw_target:
        raise ValueError("Missing required parameter: target")

    explicit_is_file = args.get("is_file")
    if explicit_is_file is None:
        is_file = not raw_target.lower().startswith(("http://", "https://"))
    else:
        is_file = bool(explicit_is_file)

    target_arg = str(_resolve_path(raw_target)) if is_file else raw_target
    if is_file and not Path(target_arg).is_file():
        raise FileNotFoundError(f"Local HTML file not found: {raw_target}")

    slug = str(args.get("slug", "")).strip() or cleanroom_study.slugify_target(target_arg)
    raw_out = str(args.get("out_dir", "")).strip()
    if raw_out:
        out_dir = Path(raw_out).expanduser()
        if not out_dir.is_absolute():
            out_dir = (Path.cwd() / out_dir).resolve()
    else:
        out_dir = (_REPO_ROOT / "references" / "cleanroom" / slug).resolve()

    capture_screenshots = bool(args.get("capture_screenshots", True))

    spec = cleanroom_study.run_cleanroom_study(
        target_arg,
        out_dir=out_dir,
        is_file=is_file,
        capture_screenshots=capture_screenshots,
    )
    blueprint_path = out_dir / "DESIGN_BLUEPRINT.md"
    spec_path = out_dir / "cleanroom_spec.json"
    blueprint_md = blueprint_path.read_text(encoding="utf-8")

    shots = {
        k: str((out_dir / fname).resolve())
        for k, fname in spec.get("screenshots", {}).items()
        if fname
    }
    summary = {
        "out_dir": str(out_dir),
        "spec_path": str(spec_path),
        "blueprint_path": str(blueprint_path),
        "screenshots": shots,
        "domain": spec.get("domain"),
        "load_method": spec.get("load_method"),
        "desktop_sections": spec.get("viewports", {}).get("desktop", {}).get("section_count", 0),
        "transitions_count": len(spec.get("motion", {}).get("transitions", [])),
        "keyframes_count": len(spec.get("motion", {}).get("keyframes", [])),
        "hover_deltas_count": len(spec.get("motion", {}).get("hover_deltas", [])),
    }
    text = (
        f"{blueprint_md.rstrip()}\n\n"
        "## Generated Clean-Room Files\n"
        f"```json\n{json.dumps(summary, indent=2, ensure_ascii=False)}\n```"
    )
    return {"text": text, "structured": summary}


def _handle_cleanroom_compare(args: dict[str, Any]) -> dict[str, Any]:
    import cleanroom_study  # type: ignore[import-not-found]

    raw_build = str(args.get("build_file", "")).strip()
    raw_spec = str(args.get("against_spec", "")).strip()
    if not raw_build or not raw_spec:
        raise ValueError("Both build_file and against_spec are required")

    build_path = _resolve_path(raw_build)
    spec_path = _resolve_path(raw_spec)
    if not build_path.is_file():
        raise FileNotFoundError(f"build_file not found: {raw_build}")
    if not spec_path.is_file():
        raise FileNotFoundError(f"against_spec not found: {raw_spec}")

    report = cleanroom_study.compare_build_against_spec(build_path, spec_path)
    verdict = "PASS" if report["passed"] else "NEEDS REFINEMENT"
    lines = [
        f"cleanroom_compare {VERSION} [CHECK: {verdict}] - Parity {report['parity_score']:.1f}%",
        f"Build: {build_path}",
        f"Reference Spec: {spec_path}",
        "",
    ]
    for ck in report["checks"]:
        mark = "PASS" if ck["passed"] else "FAIL"
        lines.append(f"- [{mark}] {ck['check']}: {ck['detail']}")
    lines.append("")
    lines.append("```json")
    lines.append(json.dumps(report, indent=2, ensure_ascii=False))
    lines.append("```")
    return {"text": "\n".join(lines), "structured": report}


def _handle_slop_lint(args: dict[str, Any]) -> dict[str, Any]:
    import slop_lint  # type: ignore[import-not-found]

    raw_target = str(args.get("target", "")).strip()
    if not raw_target:
        raise ValueError("Missing required parameter: target")
    target_path = _resolve_path(raw_target)
    if not target_path.exists():
        raise FileNotFoundError(f"Target not found: {raw_target}")

    min_score = float(args.get("min_score", 85))
    check_contrast = bool(args.get("check_contrast", True))
    max_findings = max(1, int(args.get("max_findings", 30)))

    cfg, _ = slop_lint.load_config(None, [str(target_path)], False)
    excludes = list(cfg.get("exclude", []))
    disabled_rules = set(cfg.get("disable", []))
    overrides = dict(cfg.get("severity", {}))
    lang_setting = str(cfg.get("lang", "auto"))

    files = [target_path] if target_path.is_file() else slop_lint.collect_files([str(target_path)], excludes)
    if not files:
        raise ValueError(f"No supported web files found under: {target_path}")

    all_findings: list[Any] = []
    docs: list[Any] = []
    for fpath in files:
        rel = str(fpath.name if target_path.is_file() else fpath.relative_to(target_path))
        doc = slop_lint.Doc(fpath, rel, skip_code=True, mode="auto")
        docs.append(doc)
        f_list, _ = slop_lint.analyze_doc(
            doc,
            lang_setting=lang_setting,
            disabled_rules=disabled_rules,
            overrides=overrides,
            check_contrast=check_contrast,
        )
        all_findings.extend(f_list)

    before_path_str = str(args.get("before_snapshot", "")).strip()
    saved_snapshot = ""
    if before_path_str:
        snap = slop_lint.build_snapshot(docs)
        snap_path = Path(before_path_str).expanduser()
        if not snap_path.is_absolute():
            snap_path = (Path.cwd() / snap_path).resolve()
        snap_path.parent.mkdir(parents=True, exist_ok=True)
        snap_path.write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        saved_snapshot = str(snap_path)

    kept_path_str = str(args.get("kept_snapshot", "")).strip()
    if kept_path_str:
        kept_path = _resolve_path(kept_path_str)
        if not kept_path.is_file():
            raise FileNotFoundError(f"kept_snapshot not found: {kept_path_str}")
        before_snap = slop_lint.load_snapshot(kept_path)
        after_snap = slop_lint.build_snapshot(docs)
        all_findings.extend(slop_lint.compare_snapshots(before_snap, after_snap))

    sc, grade, breakdown = slop_lint.score(all_findings)
    critical_count = sum(1 for f in all_findings if f.severity == "critical")
    passed = sc >= min_score and critical_count == 0

    sev_rank = {s: i for i, s in enumerate(slop_lint.SEVERITY_ORDER)}
    sorted_findings = sorted(all_findings, key=lambda f: (sev_rank.get(f.severity, 9), f.file, f.line))

    payload: dict[str, Any] = {
        "target": str(target_path),
        "files_checked": len(files),
        "score": round(float(sc), 1),
        "grade": grade,
        "min_score": min_score,
        "passed": passed,
        "critical_count": critical_count,
        "findings_total": len(all_findings),
        "breakdown": breakdown,
        "findings": [
            {
                "severity": f.severity,
                "rule": f.rule,
                "category": f.category,
                "file": f.file,
                "line": f.line,
                "points": f.points,
                "message": f.message,
                "hint": f.hint,
            }
            for f in sorted_findings[:max_findings]
        ],
    }
    if saved_snapshot:
        payload["before_snapshot_written"] = saved_snapshot
    return {
        "text": json.dumps(payload, indent=2, ensure_ascii=False),
        "structured": payload,
    }


def _handle_token_contrast(args: dict[str, Any]) -> dict[str, Any]:
    import token_contrast  # type: ignore[import-not-found]

    fg = str(args.get("fg", "")).strip()
    bg = str(args.get("bg", "")).strip()
    raw_target = str(args.get("target", "")).strip()
    suggest = bool(args.get("suggest", True))
    failures_only = bool(args.get("failures_only", False))

    if fg and bg:
        fg_c = token_contrast.parse_color(fg)
        bg_c = token_contrast.parse_color(bg)
        if fg_c is None or bg_c is None:
            raise ValueError(f"Invalid CSS color format: fg={fg!r}, bg={bg!r}")
        bg_rgb = token_contrast.composite_over(bg_c, (255, 255, 255))
        fg_rgb = token_contrast.composite_over(fg_c, bg_rgb)
        r = token_contrast.contrast_ratio(fg_rgb, bg_rgb)
        lc = token_contrast.apca_contrast(fg_rgb, bg_rgb)
        aa = r >= 4.5
        sug = token_contrast.suggest_accessible_fg(fg_rgb, bg_rgb, 4.5) if (suggest and not aa) else None
        payload: dict[str, Any] = {
            "mode": "pair",
            "fg": token_contrast.rgb_to_hex(fg_rgb),
            "bg": token_contrast.rgb_to_hex(bg_rgb),
            "wcag_ratio": round(r, 2),
            "apca_lc": round(lc, 1),
            "aa_normal": aa,
            "aa_large": r >= 3.0,
            "aaa_normal": r >= 7.0,
        }
        if sug:
            payload["suggestion"] = sug
        return {
            "text": json.dumps(payload, indent=2, ensure_ascii=False),
            "structured": payload,
        }

    if raw_target:
        target_path = _resolve_path(raw_target)
        if not target_path.is_file():
            raise FileNotFoundError(f"Target file not found: {raw_target}")
        results = token_contrast.audit_file(target_path, include_suggestions=suggest)
        failures = [r for r in results if not r.aa_pass]
        shown = failures if failures_only else results
        payload = {
            "mode": "file",
            "target": str(target_path),
            "checked": len(results),
            "failures": len(failures),
            "passed": len(failures) == 0,
            "results": [r.as_dict() for r in shown[:50]],
        }
        return {
            "text": json.dumps(payload, indent=2, ensure_ascii=False),
            "structured": payload,
        }

    raise ValueError("Provide either (fg and bg) for a pair check, or target for a file audit.")


def _handle_deal_spec(args: dict[str, Any]) -> dict[str, Any]:
    import deal  # type: ignore[import-not-found]

    kind = str(args.get("kind", "software")).strip() or "software"
    if kind not in deal.BUSINESS_KINDS:
        raise ValueError(f"Unsupported kind {kind!r}; expected one of {deal.BUSINESS_KINDS}")
    seed = args.get("seed")
    seed_int = int(seed) if seed is not None else None
    hero = str(args.get("hero", "")).strip() or None
    if hero is not None and hero not in deal.HERO_LAYOUTS:
        raise ValueError(f"Unsupported hero {hero!r}; expected one of {sorted(deal.HERO_LAYOUTS)}")
    project_name = str(args.get("project_name", "Project")).strip() or "Project"

    res = deal.deal(kind, seed=seed_int, hero_override=hero)
    design_md = deal.render_design_md(res, project_name=project_name)

    write_design = str(args.get("write_design", "")).strip()
    written_path = ""
    if write_design:
        out_p = Path(write_design).expanduser()
        if not out_p.is_absolute():
            out_p = (Path.cwd() / out_p).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(design_md, encoding="utf-8")
        written_path = str(out_p)

    structured = asdict(res)
    if written_path:
        structured["written_design_md"] = written_path
    return {
        "text": f"{design_md.rstrip()}\n\n```json\n{json.dumps(structured, indent=2, ensure_ascii=False)}\n```",
        "structured": structured,
    }


TOOL_HANDLERS = {
    "cleanroom_study": _handle_cleanroom_study,
    "cleanroom_compare": _handle_cleanroom_compare,
    "slop_lint": _handle_slop_lint,
    "token_contrast": _handle_token_contrast,
    "deal_spec": _handle_deal_spec,
}


def dispatch_tool_call(name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    """Execute a registered MCP tool with stdout redirected so stdio JSON-RPC stays clean."""
    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        return {
            "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
            "isError": True,
        }
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            result = handler(arguments or {})
        return {
            "content": [{"type": "text", "text": result["text"]}],
            "isError": False,
        }
    except Exception as exc:
        err_msg = f"{type(exc).__name__}: {exc}"
        return {
            "content": [{"type": "text", "text": err_msg}],
            "isError": True,
        }


def handle_jsonrpc_message(msg: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request or notification; return response dict or None."""
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if req_id is None and method in (
        "notifications/initialized",
        "notifications/cancelled",
        "initialized",
    ):
        return None

    if method == "initialize":
        req_ver = str(params.get("protocolVersion", DEFAULT_PROTOCOL_VERSION))
        protocol_ver = req_ver if req_ver in SUPPORTED_PROTOCOL_VERSIONS else DEFAULT_PROTOCOL_VERSION
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": protocol_ver,
                "capabilities": {
                    "tools": {"listChanged": False},
                },
                "serverInfo": {
                    "name": SERVER_NAME,
                    "version": VERSION,
                },
                "instructions": SERVER_INSTRUCTIONS,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": TOOL_DEFINITIONS},
        }

    if method == "tools/call":
        name = str(params.get("name", ""))
        arguments = params.get("arguments")
        if arguments is not None and not isinstance(arguments, dict):
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": "Tool arguments must be a JSON object"},
            }
        call_result = dispatch_tool_call(name, arguments)
        return {"jsonrpc": "2.0", "id": req_id, "result": call_result}

    if req_id is None:
        return None

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def _read_message(stream: io.BufferedReader) -> tuple[dict[str, Any] | None, str]:
    """Read one JSON-RPC message, auto-detecting line-delimited JSON vs Content-Length framing."""
    while True:
        raw_line = stream.readline()
        if not raw_line:
            return None, "line"
        stripped = raw_line.strip()
        if not stripped:
            continue

        if stripped.lower().startswith(b"content-length:"):
            length = int(stripped.split(b":", 1)[1].strip())
            while True:
                hdr = stream.readline()
                if not hdr or hdr in (b"\r\n", b"\n"):
                    break
            body = stream.read(length)
            if not body:
                return None, "lsp"
            return json.loads(body.decode("utf-8")), "lsp"

        return json.loads(stripped.decode("utf-8")), "line"


def _write_message(stream: io.BufferedWriter, payload: dict[str, Any], framing: str) -> None:
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if framing == "lsp":
        header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
        stream.write(header + encoded)
    else:
        stream.write(encoded + b"\n")
    stream.flush()


def serve_stdio(
    in_stream: io.BufferedReader | None = None,
    out_stream: io.BufferedWriter | None = None,
) -> int:
    reader = in_stream or sys.stdin.buffer
    writer = out_stream or sys.stdout.buffer
    while True:
        try:
            msg, framing = _read_message(reader)
        except json.JSONDecodeError as exc:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            _write_message(writer, err, "line")
            continue
        if msg is None:
            return 0
        response = handle_jsonrpc_message(msg)
        if response is not None:
            _write_message(writer, response, framing)


def build_opencode_config() -> dict[str, Any]:
    script_abs = str(Path(__file__).resolve())
    return {
        "$schema": "https://opencode.ai/config.json",
        "mcp": {
            SERVER_NAME: {
                "type": "local",
                "command": ["python3", script_abs],
                "enabled": True,
                "timeout": 45000,
            }
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cleanroom_mcp",
        description="Zero-dependency stdio MCP server for anti-slop-web Clean-Room Rebuild & quality gates.",
    )
    parser.add_argument(
        "--list-tools",
        action="store_true",
        help="Print exposed MCP tool definitions as JSON and exit.",
    )
    parser.add_argument(
        "--print-opencode-config",
        action="store_true",
        help="Print a ready-to-paste opencode.json MCP configuration block and exit.",
    )
    parser.add_argument("--version", action="version", version=f"cleanroom_mcp {VERSION}")
    args = parser.parse_args(argv)

    if args.list_tools:
        print(json.dumps({"server": SERVER_NAME, "version": VERSION, "tools": TOOL_DEFINITIONS}, indent=2))
        return 0
    if args.print_opencode_config:
        print(json.dumps(build_opencode_config(), indent=2))
        return 0

    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
