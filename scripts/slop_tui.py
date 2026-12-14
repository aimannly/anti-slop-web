#!/usr/bin/env python3
"""Interactive terminal workbench (TUI) for anti-slop-web.

Wraps the existing zero-dependency CLI scripts (`slop_lint.py`, `deal.py`,
`token_contrast.py`, `web_checker.py`, `eval_corpus.py`, `fetch_realworld.py`)
interfaces so core `anti-slop-web` keeps zero runtime dependencies.

Optional dependency:
    pip install textual

Usage:
    python3 scripts/slop_tui.py [target_file] [--root REPO_DIR]
"""

from __future__ import annotations

import argparse
import json
import os
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

VERSION = "3.0.3"
TAB_ALIASES = {
    "audit": "tab-audit",
    "deal": "tab-deal",
    "contrast": "tab-contrast",
    "structure": "tab-structure",
    "benchmark": "tab-benchmark",
    "snapshot": "tab-snapshot",
}
SCAN_EXTENSIONS = {".html", ".htm", ".css", ".vue", ".svelte", ".astro", ".jsx", ".tsx"}
SKIP_DIRS = {
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
    ".next",
}
CATEGORY_CAPS = {
    "copy": 45.0,
    "visual": 32.0,
    "structure": 25.0,
    "proof": 16.0,
    "a11y": 18.0,
}
HERO_LAYOUTS = [
    ("Auto (seeded)", ""),
    ("centred", "centred"),
    ("collage", "collage"),
    ("editorial", "editorial"),
    ("film", "film"),
    ("photo", "photo"),
    ("place", "place"),
    ("product", "product"),
    ("split", "split"),
    ("statement", "statement"),
    ("triptych", "triptych"),
    ("word", "word"),
]
BUSINESS_KINDS = [
    ("software", "software"),
    ("tech", "tech"),
    ("gaming", "gaming"),
    ("product", "product"),
    ("service", "service"),
    ("place", "place"),
]
SEVERITY_FILTERS = ["all", "critical", "high", "medium", "low"]


def _detect_repo_root(explicit_root: str | None = None) -> Path:
    if explicit_root:
        return Path(explicit_root).resolve()
    here = Path(__file__).resolve()
    for candidate in (here.parent.parent, Path.cwd()):
        if (candidate / "scripts" / "slop_lint.py").is_file():
            return candidate
    return Path.cwd().resolve()


def _safe_rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path)


def _compact_sidebar_label(rel: str, max_len: int = 31) -> str:
    if len(rel) <= max_len:
        return rel
    parts = rel.split("/")
    if len(parts) >= 3:
        short = f"{parts[0]}/…/{parts[-2]}/{parts[-1]}"
        if len(short) <= max_len:
            return short
        short2 = f"…/{parts[-2]}/{parts[-1]}"
        if len(short2) <= max_len:
            return short2
    return "…" + rel[-(max_len - 1) :]


def _discover_targets(root: Path, limit: int = 120) -> list[Path]:
    """Find scannable frontend files, prioritizing examples/ and examples/v3/."""
    found: list[Path] = []
    priority_roots = [
        root / "examples" / "v3",
        root / "examples",
        root / "tests" / "fixtures",
        root,
    ]
    seen: set[Path] = set()
    for base in priority_roots:
        if not base.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dp = Path(dirpath)
            if any("corpus" in part.lower() for part in dp.parts):
                dirnames[:] = []
                continue
            dirnames[:] = sorted(
                d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")
            )
            for fname in sorted(filenames):
                fp = (dp / fname).resolve()
                if fp.suffix.lower() not in SCAN_EXTENSIONS or fp in seen:
                    continue
                seen.add(fp)
                found.append(fp)
                if len(found) >= limit:
                    return found
    return found


def _run_json_script(
    script_path: Path, args: list[str], cwd: Path, timeout: int = 45
) -> tuple[int, dict[str, Any] | None, str]:
    """Execute a repo Python script and parse its JSON stdout safely."""
    cmd = [sys.executable, str(script_path), *args]
    env = {**os.environ, "PYTHONUTF8": "1", "NO_COLOR": "1"}
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return 124, None, f"Timed out after {timeout}s running {script_path.name}"
    except OSError as exc:
        return 2, None, f"Failed to execute {script_path.name}: {exc}"

    raw = proc.stdout.strip()
    if not raw:
        return proc.returncode, None, proc.stderr.strip() or "Empty output"
    try:
        data = json.loads(raw)
        return proc.returncode, data, proc.stderr.strip()
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end > start:
            try:
                return proc.returncode, json.loads(raw[start : end + 1]), proc.stderr.strip()
            except json.JSONDecodeError:
                pass
        return proc.returncode, None, f"Non-JSON output: {raw[:240]}"


def _find_sibling_contract(target: Path, filename: str) -> Path | None:
    cand = target.parent / filename
    return cand if cand.is_file() else None


def _build_bar(value: float, cap: float, width: int = 18) -> str:
    ratio = min(max(value / cap, 0.0), 1.0) if cap > 0 else 0.0
    filled = round(ratio * width)
    return "█" * filled + "░" * (width - filled)


def _severity_color(sev: str) -> str:
    return {
        "critical": "#ef4444",
        "high": "#f97316",
        "medium": "#f59e0b",
        "low": "#38bdf8",
    }.get(sev.lower(), "#8d98ab")


def _grade_color(grade: str, passed: bool) -> str:
    if not passed or grade in ("D", "F"):
        return "#ef4444"
    if grade == "A":
        return "#22c55e"
    if grade == "B":
        return "#38bdf8"
    return "#f59e0b"


def _read_source_snippet(file_path: Path, line_no: int, radius: int = 1) -> list[tuple[int, str, bool]]:
    if not file_path.is_file():
        return []
    try:
        lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    start = max(1, line_no - radius)
    end = min(len(lines), line_no + radius)
    return [(idx, lines[idx - 1], idx == line_no) for idx in range(start, end + 1)]



def _format_bytes(num_bytes: int) -> str:
    if num_bytes <= 0:
        return "—"
    if num_bytes >= 1_000_000:
        return f"{num_bytes / 1_000_000:.2f}MB"
    if num_bytes >= 1_000:
        return f"{num_bytes / 1_000:.0f}KB"
    return f"{num_bytes}B"


def _parse_bulk_url_lines(
    raw_text: str, default_label: str = "triage", default_lang: str = "auto"
) -> list[dict[str, str]]:
    """Parse pasted lines of URLs, optionally supporting `label,url` or `lang,label,url`."""
    entries: list[dict[str, str]] = []
    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        label = default_label
        lang = default_lang
        url = line
        if "," in line and not line.lower().startswith(("http://", "https://")):
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 2 and parts[0].lower() in ("clean", "slop", "triage"):
                label = parts[0].lower()
                url = parts[1]
            elif len(parts) >= 3 and parts[0].lower() in ("auto", "en", "id") and parts[1].lower() in ("clean", "slop", "triage"):
                lang = parts[0].lower()
                label = parts[1].lower()
                url = ",".join(parts[2:]).strip()
        if url:
            entries.append({"url": url, "label": label, "lang": lang})
    return entries


def _load_fetch_module(repo_root: Path):
    """Import scripts/fetch_realworld.py cleanly from the repo."""
    scripts_dir = str((repo_root / "scripts").resolve())
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import fetch_realworld  # type: ignore[import-not-found]
    return fetch_realworld


def create_app(repo_root: Path, initial_target: Path | None = None, initial_tab: str = "tab-audit"):
    """Build and return the Textual AntiSlopTUI App instance."""
    from rich.markup import escape as rich_escape
    from rich.text import Text
    from textual import on, work
    from textual.app import App, ComposeResult
    from textual.binding import Binding
    from textual.containers import Horizontal, Vertical, VerticalScroll
    from textual.css.query import NoMatches
    from textual.screen import ModalScreen
    from textual.widgets import (
        Button,
        Checkbox,
        DataTable,
        Footer,
        Input,
        Label,
        ListItem,
        ListView,
        Select,
        Static,
        TabbedContent,
        TabPane,
        TextArea,
    )

    APP_CSS = """
    Screen {
        background: #0f1115;
        color: #e6ebf5;
    }

    #top-bar {
        height: 3;
        background: #161920;
        border-bottom: solid #2c3442;
        padding: 0 2;
        align-vertical: middle;
    }
    #brand-title {
        width: auto;
        color: #e6ebf5;
        text-style: bold;
        padding-right: 2;
    }
    #active-target-label {
        width: 1fr;
        color: #8d98ab;
        overflow: hidden;
    }
    #status-pill {
        width: auto;
        min-width: 24;
        content-align: right middle;
        text-style: bold;
    }

    TabbedContent {
        height: 1fr;
        background: #0f1115;
    }
    Tabs {
        background: #13161d;
        border-bottom: solid #2c3442;
        height: 3;
    }
    Tab {
        color: #8d98ab;
        background: #13161d;
        padding: 0 2;
    }
    Tab.-active {
        color: #ffffff;
        background: #1d2636;
        text-style: bold;
    }
    Underline > .underline--bar {
        color: #3b82f6;
        background: #2c3442;
    }
    TabPane {
        padding: 1 1 0 1;
        background: #0f1115;
    }

    .panel-title {
        color: #9fb0c7;
        text-style: bold;
    }

    Input {
        background: #0f1115;
        border: solid #2c3442;
        color: #e6ebf5;
        height: 3;
    }
    Input:focus {
        border: solid #3b82f6;
    }
    Select {
        background: #0f1115;
        color: #e6ebf5;
        height: 3;
    }
    SelectCurrent {
        background: #0f1115;
        border: solid #2c3442;
    }
    Button {
        background: #1f2633;
        color: #e6ebf5;
        border: solid #334155;
        height: 3;
        min-width: 8;
    }
    Button:hover {
        background: #273244;
    }
    Button.-primary {
        background: #1d4ed8;
        color: #ffffff;
        border: solid #3b82f6;
        text-style: bold;
    }
    Button.-primary:hover {
        background: #2563eb;
    }
    Checkbox {
        background: transparent;
        border: none;
        padding: 0;
        height: 1;
        color: #cbd5e1;
    }
    .toolbar-chk {
        height: 3;
        content-align: left middle;
        padding-top: 1;
    }
    DataTable {
        background: #12151b;
        color: #e6ebf5;
        border: solid #2c3442;
    }
    DataTable > .datatable--header {
        background: #1b202a;
        color: #9fb0c7;
        text-style: bold;
    }
    DataTable > .datatable--cursor {
        background: #1e3a5f;
        color: #ffffff;
        text-style: bold;
    }
    DataTable > .datatable--even-row {
        background: #141820;
    }

    /* Tab 1: Audit */
    #audit-layout {
        height: 1fr;
    }
    #audit-sidebar {
        width: 36;
        height: 1fr;
        margin-right: 1;
    }
    #target-list {
        height: 1fr;
        background: #12151b;
        border: solid #2c3442;
        margin-bottom: 1;
    }
    #target-list > ListItem {
        padding: 0 1;
        color: #cbd5e1;
    }
    #target-list > ListItem.--highlight {
        background: #1e3a5f;
        color: #ffffff;
        text-style: bold;
    }
    #audit-flags {
        height: auto;
        padding: 0 1 1 1;
        background: #161920;
        border: solid #2c3442;
    }
    #btn-run-audit {
        width: 100%;
        margin-top: 1;
    }
    #audit-main {
        width: 1fr;
        height: 1fr;
    }
    #audit-telemetry {
        height: 8;
        margin-bottom: 0;
    }
    #score-card {
        width: 34;
        height: 100%;
        margin-right: 1;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
    }
    #breakdown-card {
        width: 1fr;
        height: 100%;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
    }
    #filter-bar {
        height: 3;
        align-vertical: middle;
    }
    #filter-bar Button {
        height: 3;
        min-width: 8;
        margin-right: 1;
    }
    #filter-summary {
        width: 1fr;
        content-align: right middle;
        color: #8d98ab;
    }
    #findings-table {
        height: 1fr;
        margin-bottom: 0;
    }
    #inspector-card {
        height: 8;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
    }

    /* Tab 2: Deal */
    #deal-layout {
        height: 1fr;
    }
    #deal-controls {
        width: 36;
        height: 1fr;
        margin-right: 1;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
    }
    .field-label {
        color: #9fb0c7;
        margin-top: 0;
    }
    #seed-row {
        height: 3;
    }
    #deal-seed {
        width: 1fr;
        margin-right: 1;
    }
    #btn-random-seed {
        width: 9;
    }
    #deal-actions {
        height: 3;
        margin-top: 1;
    }
    #btn-deal-run {
        width: 1fr;
        margin-right: 1;
    }
    #btn-deal-write {
        width: 15;
    }
    #deal-save-status {
        margin-top: 0;
        color: #8d98ab;
        height: 1;
    }
    #deal-preview {
        width: 1fr;
        height: 1fr;
        padding: 0 2;
        background: #161920;
        border: solid #2c3442;
    }

    /* Tab 3: Contrast */
    #contrast-top {
        height: 5;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
        margin-bottom: 1;
        align-vertical: middle;
    }
    #pair-fg {
        width: 13;
        margin-right: 1;
    }
    #pair-bg {
        width: 13;
        margin-right: 1;
    }
    #btn-check-pair {
        width: 13;
        margin-right: 2;
    }
    #pair-result {
        width: 1fr;
        content-align: left middle;
    }
    #contrast-summary {
        height: 5;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
        margin-bottom: 1;
        align-vertical: middle;
    }
    #contrast-summary-text {
        width: 1fr;
    }
    #chk-failures-only {
        width: 20;
        margin-right: 1;
    }
    #btn-contrast-run {
        width: 14;
    }
    #contrast-table {
        height: 1fr;
    }

    /* Tab 4: Structure */
    #structure-top {
        height: 5;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
        margin-bottom: 1;
        align-vertical: middle;
    }
    #structure-assets {
        width: 1fr;
    }
    #btn-structure-run {
        width: 14;
    }
    #structure-columns {
        height: 1fr;
    }
    #structure-present {
        width: 1fr;
        height: 1fr;
        margin-right: 1;
        padding: 1;
        background: #161920;
        border: solid #2c3442;
    }
    #structure-missing {
        width: 1fr;
        height: 1fr;
        padding: 1;
        background: #161920;
        border: solid #2c3442;
    }

    /* Tab 5: Benchmark */
    #bench-controls {
        height: 5;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
        margin-bottom: 1;
        align-vertical: middle;
    }
    #bench-corpus {
        width: 34;
        margin-right: 1;
    }
    #bench-min-score {
        width: 10;
        margin-right: 1;
    }
    #chk-bench-contrast {
        width: 20;
        margin-right: 1;
    }
    #btn-bench-run {
        width: 16;
    }
    #bench-telemetry {
        height: 7;
        margin-bottom: 1;
    }
    #bench-kpis {
        width: 1fr;
        height: 100%;
        margin-right: 1;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
    }
    #bench-matrix {
        width: 38;
        height: 100%;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
    }
    #bench-table {
        height: 1fr;
    }

    Button.-success {
        background: #14532d;
        color: #dcfce7;
        border: solid #22c55e;
        text-style: bold;
    }
    Button.-success:hover {
        background: #166534;
    }
    Button.-warning {
        background: #78350f;
        color: #fef3c7;
        border: solid #f59e0b;
        text-style: bold;
    }
    Button.-warning:hover {
        background: #92400e;
    }
    Button.-error {
        background: #7f1d1d;
        color: #fee2e2;
        border: solid #ef4444;
    }
    Button.-error:hover {
        background: #991b1b;
    }

    /* Tab 6: Snapshot */
    #snap-intake {
        height: 8;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
        margin-bottom: 1;
    }
    #snap-row-1 {
        height: 3;
        align-vertical: middle;
    }
    #snap-url {
        width: 1fr;
        margin-right: 1;
    }
    #snap-label {
        width: 14;
        margin-right: 1;
    }
    #snap-lang {
        width: 12;
        margin-right: 1;
    }
    #btn-snap-add {
        width: 10;
        margin-right: 1;
    }
    #btn-snap-bulk {
        width: 14;
        margin-right: 1;
    }
    #btn-snap-fetch {
        width: 13;
    }
    #snap-row-2 {
        height: 3;
        align-vertical: middle;
    }
    #chk-snap-strip {
        width: 22;
        margin-right: 1;
    }
    #chk-snap-browser {
        width: 16;
        margin-right: 1;
    }
    #btn-snap-manifest {
        width: 13;
        margin-right: 1;
    }
    #btn-snap-cleanroom {
        width: 15;
        margin-right: 1;
    }
    #btn-snap-clear {
        width: 11;
        margin-right: 1;
    }
    #snap-corpus-badge {
        width: 1fr;
        height: 3;
        content-align: right middle;
        color: #9fb0c7;
    }
    #snap-table {
        height: 1fr;
        min-height: 7;
    }
    #snap-inspector {
        height: 9;
        margin-top: 1;
        padding: 0 1;
        background: #161920;
        border: solid #2c3442;
    }
    #snap-detail {
        height: 4;
        overflow: hidden;
    }
    #snap-actions {
        height: 3;
        align-vertical: middle;
    }
    #btn-snap-save-clean {
        width: 14;
        margin-right: 1;
    }
    #btn-snap-save-slop {
        width: 13;
        margin-right: 1;
    }
    #btn-snap-audit {
        width: 18;
        margin-right: 1;
    }
    #btn-snap-retry-browser {
        width: 18;
        margin-right: 1;
    }
    #btn-snap-drop {
        width: 13;
        margin-right: 1;
    }
    #snap-action-status {
        width: 1fr;
        height: 3;
        content-align: right middle;
        color: #9fb0c7;
    }

    BulkPasteModal {
        align: center middle;
        background: rgba(8, 10, 14, 0.78);
    }
    #bulk-dialog {
        width: 84;
        height: 24;
        background: #161920;
        border: solid #3b82f6;
        padding: 1 2;
    }
    #bulk-title {
        height: 1;
        margin-bottom: 1;
    }
    #bulk-hint {
        height: 1;
        color: #8d98ab;
        margin-bottom: 1;
    }
    #bulk-textarea {
        height: 1fr;
        background: #0f1115;
        border: solid #2c3442;
        margin-bottom: 1;
    }
    #bulk-file-row {
        height: 3;
        margin-bottom: 1;
        align-vertical: middle;
    }
    #bulk-file-path {
        width: 1fr;
        margin-right: 1;
    }
    #btn-bulk-load {
        width: 14;
    }
    #bulk-footer {
        height: 3;
        align-vertical: middle;
    }
    #bulk-label {
        width: 16;
        margin-right: 1;
    }
    #bulk-lang {
        width: 14;
        margin-right: 1;
    }
    #bulk-status {
        width: 1fr;
        height: 3;
        content-align: left middle;
        color: #f59e0b;
    }
    #btn-bulk-submit {
        width: 16;
        margin-right: 1;
    }
    #btn-bulk-cancel {
        width: 14;
    }

    Footer {
        background: #13161d;
        color: #8d98ab;
    }
    """

    class BulkPasteModal(ModalScreen[list[dict[str, str]] | None]):
        """Modal dialog for pasting multiple website URLs or loading a .txt list."""

        BINDINGS = [Binding("escape", "cancel", "Cancel")]

        def compose(self) -> ComposeResult:
            with Vertical(id="bulk-dialog"):
                yield Static("[bold #e6ebf5]BULK QUEUE WEBSITE URLS[/]", id="bulk-title")
                yield Static(
                    "1 URL per line (or clean,url / slop,url / id,slop,url), or load a .txt file.",
                    id="bulk-hint",
                )
                yield TextArea("", id="bulk-textarea")
                with Horizontal(id="bulk-file-row"):
                    yield Input(placeholder="Optional path to urls.txt (relative to repo or absolute)", id="bulk-file-path")
                    yield Button("Load File", id="btn-bulk-load")
                with Horizontal(id="bulk-footer"):
                    yield Select([("triage", "triage"), ("clean", "clean"), ("slop", "slop")], value="triage", allow_blank=False, id="bulk-label")
                    yield Select([("auto", "auto"), ("en", "en"), ("id", "id")], value="auto", allow_blank=False, id="bulk-lang")
                    yield Static("", id="bulk-status")
                    yield Button("Queue URLs", id="btn-bulk-submit", variant="primary")
                    yield Button("Cancel", id="btn-bulk-cancel")

        def action_cancel(self) -> None:
            self.dismiss(None)

        @on(Button.Pressed, "#btn-bulk-cancel")
        def _on_cancel(self) -> None:
            self.dismiss(None)

        @on(Button.Pressed, "#btn-bulk-load")
        def _on_load_file(self) -> None:
            raw_path = self.query_one("#bulk-file-path", Input).value.strip()
            if not raw_path:
                self.query_one("#bulk-status", Static).update("Enter a .txt file path first.")
                return
            cand = Path(raw_path).expanduser()
            if not cand.is_absolute():
                cand = (repo_root / cand).resolve()
            if not cand.is_file():
                self.query_one("#bulk-status", Static).update("File not found.")
                return
            try:
                content = cand.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                self.query_one("#bulk-status", Static).update(f"Read error: {exc}")
                return
            ta = self.query_one("#bulk-textarea", TextArea)
            ta.text = content
            self.query_one("#bulk-status", Static).update(f"[#22c55e]Loaded {len(content.splitlines())} line(s).[/]")

        @on(Button.Pressed, "#btn-bulk-submit")
        def _on_submit(self) -> None:
            raw_text = self.query_one("#bulk-textarea", TextArea).text
            def_label = str(self.query_one("#bulk-label", Select).value)
            def_lang = str(self.query_one("#bulk-lang", Select).value)
            parsed = _parse_bulk_url_lines(raw_text, default_label=def_label, default_lang=def_lang)
            if not parsed:
                self.query_one("#bulk-status", Static).update("No valid URLs found.")
                return
            self.dismiss(parsed)

    class AntiSlopTUI(App):
        """Interactive terminal workbench for anti-slop-web."""

        TITLE = f"anti-slop-web v{VERSION}"
        CSS = APP_CSS
        BINDINGS = [
            Binding("1", "switch_tab('tab-audit')", "Audit", show=True),
            Binding("2", "switch_tab('tab-deal')", "Deal", show=True),
            Binding("3", "switch_tab('tab-contrast')", "Contrast", show=True),
            Binding("4", "switch_tab('tab-structure')", "Structure", show=True),
            Binding("5", "switch_tab('tab-benchmark')", "Benchmark", show=True),
            Binding("6", "switch_tab('tab-snapshot')", "Snapshot", show=True),
            Binding("r", "run_active", "Run", show=True),
            Binding("c", "snap_commit_clean", "Clean", show=False),
            Binding("s", "snap_commit_slop", "Slop", show=False),
            Binding("x", "snap_drop", "Drop", show=False),
            Binding("b", "snap_bulk_paste", "Bulk", show=False),
            Binding("e", "snap_export_ref", "RefCard", show=False),
            Binding("w", "snap_cleanroom", "CleanRoom", show=False),
            Binding("f", "cycle_filter", "Filter", show=True),
            Binding("q", "quit", "Quit", show=True),
        ]

        def __init__(self, root: Path, target: Path | None = None, start_tab: str = 'tab-audit') -> None:
            super().__init__()
            self.repo_root = root
            self.targets = _discover_targets(root)
            if target is not None:
                resolved = target.resolve()
                if resolved not in self.targets and resolved.is_file():
                    self.targets.insert(0, resolved)
                self.active_target: Path | None = resolved
            else:
                preferred = root / "examples" / "slop-landing.html"
                if preferred.is_file():
                    self.active_target = preferred.resolve()
                elif self.targets:
                    self.active_target = self.targets[0]
                else:
                    self.active_target = None

            self.last_audit: dict[str, Any] | None = None
            self.filtered_findings: list[dict[str, Any]] = []
            self.severity_filter: str = "all"
            self.last_deal: dict[str, Any] | None = None
            self.last_contrast: dict[str, Any] | None = None
            self.last_structure: dict[str, Any] | None = None
            self.last_bench: dict[str, Any] | None = None
            self.bench_corpus_dir: Path = self.repo_root / "tests" / "corpus"
            self.start_tab: str = start_tab
            self.snap_corpus_dir: Path = (self.repo_root / "tests" / "corpus_realworld").resolve()
            self._snap_staging_dir = tempfile.TemporaryDirectory(prefix="slop_tui_snap_")
            self.snap_queue: list[dict[str, Any]] = []
            self.snap_next_id: int = 1
            self.snap_selected_row: int = 0
            self._ui_initialized: bool = False

        def compose(self) -> ComposeResult:
            with Horizontal(id="top-bar"):
                yield Static(
                    f"[bold #3b82f6]◆[/] [bold #e6ebf5]ANTI-SLOP-WEB[/] [#8d98ab]v{VERSION}[/]",
                    id="brand-title",
                )
                target_str = (
                    _safe_rel(self.active_target, self.repo_root)
                    if self.active_target
                    else "No target selected"
                )
                yield Static(f"Target: [bold #e6ebf5]{rich_escape(target_str)}[/]", id="active-target-label")
                yield Static("[#8d98ab]READY[/]", id="status-pill")

            with TabbedContent(id="tabs", initial=self.start_tab):
                with TabPane("1 Audit", id="tab-audit"):
                    with Horizontal(id="audit-layout"):
                        with Vertical(id="audit-sidebar"):
                            items = [
                                ListItem(
                                    Label(_compact_sidebar_label(_safe_rel(fp, self.repo_root))),
                                    name=str(fp),
                                )
                                for fp in self.targets
                            ]
                            yield ListView(*items, id="target-list")
                            with Vertical(id="audit-flags"):
                                yield Static("[bold #9fb0c7]GATE FLAGS[/]", classes="panel-title")
                                yield Checkbox("WCAG Contrast", value=True, id="chk-contrast")
                                yield Checkbox("Agent Readability", value=False, id="chk-agent")
                                yield Checkbox("JS / Supply-Chain", value=False, id="chk-code")
                                yield Checkbox("Auto DESIGN/FACTS", value=True, id="chk-contracts")
                                yield Button("Run Audit (r)", id="btn-run-audit", variant="primary")

                        with Vertical(id="audit-main"):
                            with Horizontal(id="audit-telemetry"):
                                yield Static("Loading audit…", id="score-card")
                                yield Static("Category breakdown…", id="breakdown-card")
                            with Horizontal(id="filter-bar"):
                                yield Button("All", id="flt-all", variant="primary")
                                yield Button("Crit", id="flt-critical")
                                yield Button("High", id="flt-high")
                                yield Button("Med", id="flt-medium")
                                yield Button("Low", id="flt-low")
                                yield Static("", id="filter-summary")
                            yield DataTable(id="findings-table", cursor_type="row", zebra_stripes=True)
                            yield Static(
                                "[#8d98ab]Select a finding row to inspect source context and fix hint.[/]",
                                id="inspector-card",
                            )

                with TabPane("2 Deal", id="tab-deal"):
                    with Horizontal(id="deal-layout"):
                        with VerticalScroll(id="deal-controls"):
                            yield Static("[bold #9fb0c7]DESIGN DEALER[/]", classes="panel-title")
                            yield Static("Business Kind", classes="field-label")
                            yield Select(BUSINESS_KINDS, value="software", allow_blank=False, id="deal-kind")
                            yield Static("Deterministic Seed", classes="field-label")
                            with Horizontal(id="seed-row"):
                                yield Input(value="42", placeholder="integer", id="deal-seed")
                                yield Button("Rand", id="btn-random-seed")
                            yield Static("Hero Layout", classes="field-label")
                            yield Select(HERO_LAYOUTS, value="", allow_blank=False, id="deal-hero")
                            yield Static("Project Name", classes="field-label")
                            yield Input(value="KirimHook Studio", placeholder="Project name", id="deal-name")
                            yield Static("Write Path (optional)", classes="field-label")
                            yield Input(value="DESIGN.preview.md", placeholder="DESIGN.md", id="deal-out-path")
                            with Horizontal(id="deal-actions"):
                                yield Button("Deal (r)", id="btn-deal-run", variant="primary")
                                yield Button("Save DESIGN", id="btn-deal-write")
                            yield Static("", id="deal-save-status")
                        with VerticalScroll(id="deal-preview"):
                            yield Static("Running design dealer…", id="deal-output")

                with TabPane("3 Contrast", id="tab-contrast"):
                    with Horizontal(id="contrast-top"):
                        yield Input(value="#6d6a74", placeholder="FG hex", id="pair-fg")
                        yield Input(value="#0b0618", placeholder="BG hex", id="pair-bg")
                        yield Button("Test Pair", id="btn-check-pair", variant="primary")
                        yield Static("[#8d98ab]Checking pair…[/]", id="pair-result")
                    with Horizontal(id="contrast-summary"):
                        yield Static("Ready to audit CSS color pairs…", id="contrast-summary-text")
                        yield Checkbox("Failures only", value=False, id="chk-failures-only", classes="toolbar-chk")
                        yield Button("Audit (r)", id="btn-contrast-run", variant="primary")
                    yield DataTable(id="contrast-table", cursor_type="row", zebra_stripes=True)

                with TabPane("4 Structure", id="tab-structure"):
                    with Horizontal(id="structure-top"):
                        yield Static("Asset telemetry…", id="structure-assets")
                        yield Button("Check (r)", id="btn-structure-run", variant="primary")
                    with Horizontal(id="structure-columns"):
                        with VerticalScroll(id="structure-present"):
                            yield Static("Loading landmarks…", id="structure-present-text")
                        with VerticalScroll(id="structure-missing"):
                            yield Static("Loading missing/warnings…", id="structure-missing-text")

                with TabPane("5 Benchmark", id="tab-benchmark"):
                    with Horizontal(id="bench-controls"):
                        corpus_opts = [("Synthetic (tests/corpus)", "tests/corpus")]
                        if (self.repo_root / "tests" / "corpus_realworld").is_dir():
                            corpus_opts.append(("Real-World (corpus_realworld)", "tests/corpus_realworld"))
                        yield Select(corpus_opts, value="tests/corpus", allow_blank=False, id="bench-corpus")
                        yield Input(value="85", placeholder="Min", id="bench-min-score")
                        yield Checkbox("Check Contrast", value=True, id="chk-bench-contrast", classes="toolbar-chk")
                        yield Button("Run Eval (r)", id="btn-bench-run", variant="primary")
                    with Horizontal(id="bench-telemetry"):
                        yield Static("Benchmark KPIs…", id="bench-kpis")
                        yield Static("Confusion Matrix…", id="bench-matrix")
                    yield DataTable(id="bench-table", cursor_type="row", zebra_stripes=True)

                with TabPane("6 Snapshot", id="tab-snapshot"):
                    with Vertical(id="snap-intake"):
                        with Horizontal(id="snap-row-1"):
                            yield Input(
                                placeholder="https://example.com (paste URL & press Enter)",
                                id="snap-url",
                            )
                            yield Select(
                                [("triage", "triage"), ("clean", "clean"), ("slop", "slop")],
                                value="triage",
                                allow_blank=False,
                                id="snap-label",
                            )
                            yield Select(
                                [("auto", "auto"), ("en", "en"), ("id", "id")],
                                value="auto",
                                allow_blank=False,
                                id="snap-lang",
                            )
                            yield Button("+ Add", id="btn-snap-add", variant="primary")
                            yield Button("Bulk Paste", id="btn-snap-bulk")
                            yield Button("Fetch (r)", id="btn-snap-fetch", variant="primary")
                        with Horizontal(id="snap-row-2"):
                            yield Checkbox("Strip >8KB data:", value=True, id="chk-snap-strip", classes="toolbar-chk")
                            yield Checkbox("Browser SPA", value=False, id="chk-snap-browser", classes="toolbar-chk")
                            yield Button("Manifest", id="btn-snap-manifest")
                            yield Button("Clean-Room", id="btn-snap-cleanroom", variant="primary")
                            yield Button("Clear", id="btn-snap-clear")
                            yield Static("", id="snap-corpus-badge")
                    yield DataTable(id="snap-table", cursor_type="row", zebra_stripes=True)
                    with Vertical(id="snap-inspector"):
                        yield Static(
                            "[#8d98ab]Add a URL above, press Bulk Paste (b), or Load Manifest to queue website snapshots.[/]",
                            id="snap-detail",
                        )
                        with Horizontal(id="snap-actions"):
                            yield Button("Clean (c)", id="btn-snap-save-clean", variant="success")
                            yield Button("Slop (s)", id="btn-snap-save-slop", variant="warning")
                            yield Button("Audit (Enter)", id="btn-snap-audit", variant="primary")
                            yield Button("Browser Retry", id="btn-snap-retry-browser")
                            yield Button("Drop (x)", id="btn-snap-drop", variant="error")
                            yield Static("", id="snap-action-status")

            yield Footer()

        def on_mount(self) -> None:
            ft = self.query_one("#findings-table", DataTable)
            ft.add_columns("Sev", "Line", "Rule", "Pts", "Message")

            ct = self.query_one("#contrast-table", DataTable)
            ct.add_columns("Sw", "Line", "Selector", "FG", "BG", "WCAG", "AA", "APCA", "Suggested Fix")

            bt = self.query_one("#bench-table", DataTable)
            bt.add_columns("File", "Exp", "Pred", "OK", "Score", "Gr", "Fnd", "Top Rules")

            st = self.query_one("#snap-table", DataTable)
            st.add_columns("Status", "Slug", "Lang", "Dest", "Size", "Words", "Score", "URL / Notes")
            self._refresh_snap_corpus_badge()

            self._sync_sidebar_selection()
            self.call_after_refresh(self._mark_ui_initialized)
            self.run_audit_worker()
            self.run_deal_worker()
            self.run_pair_check_worker()
            self.run_contrast_worker()
            self.run_structure_worker()

        def _mark_ui_initialized(self) -> None:
            self._ui_initialized = True

        def _sync_sidebar_selection(self) -> None:
            if self.active_target is None:
                return
            lv = self.query_one("#target-list", ListView)
            for idx, fp in enumerate(self.targets):
                if fp == self.active_target:
                    lv.index = idx
                    return

        def _typing_focused(self) -> bool:
            return isinstance(self.focused, (Input, TextArea))

        def on_unmount(self) -> None:
            try:
                self._snap_staging_dir.cleanup()
            except Exception:
                pass

        def action_switch_tab(self, tab_id: str) -> None:
            if self._typing_focused():
                return
            tabs = self.query_one("#tabs", TabbedContent)
            tabs.active = tab_id
            if tab_id == "tab-benchmark" and self.last_bench is None:
                self.run_benchmark_worker()

        def action_run_active(self) -> None:
            if self._typing_focused():
                return
            active = self.query_one("#tabs", TabbedContent).active
            if active == "tab-audit":
                self.run_audit_worker()
            elif active == "tab-deal":
                self.run_deal_worker()
            elif active == "tab-contrast":
                self.run_contrast_worker()
            elif active == "tab-structure":
                self.run_structure_worker()
            elif active == "tab-benchmark":
                self.run_benchmark_worker()
            elif active == "tab-snapshot":
                self.run_snapshot_queue_worker()

        def action_cycle_filter(self) -> None:
            if self._typing_focused():
                return
            if self.query_one('#tabs', TabbedContent).active != 'tab-audit':
                return
            idx = (SEVERITY_FILTERS.index(self.severity_filter) + 1) % len(SEVERITY_FILTERS)
            self._set_severity_filter(SEVERITY_FILTERS[idx])

        def _set_active_target(self, path: Path) -> None:
            self.active_target = path.resolve()
            rel = _safe_rel(self.active_target, self.repo_root)
            self.query_one("#active-target-label", Static).update(
                f"Target: [bold #e6ebf5]{rich_escape(rel)}[/]"
            )
            self._sync_sidebar_selection()
            self.run_audit_worker()
            self.run_contrast_worker()
            self.run_structure_worker()

        @on(ListView.Selected, "#target-list")
        def _on_target_selected(self, event: ListView.Selected) -> None:
            if event.item and event.item.name:
                self._set_active_target(Path(event.item.name))

        @on(Button.Pressed, "#btn-run-audit")
        def _on_btn_audit(self) -> None:
            self.run_audit_worker()

        @on(Checkbox.Changed, "#chk-contrast")
        @on(Checkbox.Changed, "#chk-agent")
        @on(Checkbox.Changed, "#chk-code")
        @on(Checkbox.Changed, "#chk-contracts")
        def _on_audit_flag_changed(self) -> None:
            if self._ui_initialized:
                self.run_audit_worker()

        @on(Button.Pressed, "#flt-all")
        def _on_flt_all(self) -> None:
            self._set_severity_filter("all")

        @on(Button.Pressed, "#flt-critical")
        def _on_flt_crit(self) -> None:
            self._set_severity_filter("critical")

        @on(Button.Pressed, "#flt-high")
        def _on_flt_high(self) -> None:
            self._set_severity_filter("high")

        @on(Button.Pressed, "#flt-medium")
        def _on_flt_med(self) -> None:
            self._set_severity_filter("medium")

        @on(Button.Pressed, "#flt-low")
        def _on_flt_low(self) -> None:
            self._set_severity_filter("low")

        @on(DataTable.RowHighlighted, "#findings-table")
        def _on_finding_highlighted(self, event: DataTable.RowHighlighted) -> None:
            self._render_inspector(event.cursor_row)

        @on(Button.Pressed, "#btn-random-seed")
        def _on_random_seed(self) -> None:
            self.query_one("#deal-seed", Input).value = str(random.randint(1, 99999))
            self.run_deal_worker()

        @on(Button.Pressed, "#btn-deal-run")
        def _on_deal_run(self) -> None:
            self.run_deal_worker()

        @on(Button.Pressed, "#btn-deal-write")
        def _on_deal_write(self) -> None:
            self.run_deal_worker(write_design=True)

        @on(Select.Changed, "#deal-kind")
        @on(Select.Changed, "#deal-hero")
        def _on_deal_select_changed(self) -> None:
            if self._ui_initialized:
                self.run_deal_worker()

        @on(Button.Pressed, "#btn-check-pair")
        @on(Input.Submitted, "#pair-fg")
        @on(Input.Submitted, "#pair-bg")
        def _on_check_pair(self) -> None:
            self.run_pair_check_worker()

        @on(Button.Pressed, "#btn-contrast-run")
        def _on_contrast_btn(self) -> None:
            self.run_contrast_worker()

        @on(Checkbox.Changed, "#chk-failures-only")
        def _on_contrast_chk(self) -> None:
            if self._ui_initialized:
                self.run_contrast_worker()

        @on(Button.Pressed, "#btn-structure-run")
        def _on_structure_run(self) -> None:
            self.run_structure_worker()

        @on(Button.Pressed, "#btn-bench-run")
        def _on_bench_run(self) -> None:
            self.run_benchmark_worker()

        @on(TabbedContent.TabActivated)
        def _on_tab_activated(self, event: TabbedContent.TabActivated) -> None:
            if event.pane.id == "tab-benchmark" and self.last_bench is None:
                self.run_benchmark_worker()

        @on(DataTable.RowSelected, "#bench-table")
        def _on_bench_row_selected(self, event: DataTable.RowSelected) -> None:
            if not self.last_bench:
                return
            files = self.last_bench.get("files", [])
            if 0 <= event.cursor_row < len(files):
                rel_file = files[event.cursor_row]["file"]
                target = (self.bench_corpus_dir / rel_file).resolve()
                if target.is_file():
                    self.query_one("#tabs", TabbedContent).active = "tab-audit"
                    self._set_active_target(target)

        # ---------------- Tab 1: Audit ----------------

        def _set_severity_filter(self, sev: str) -> None:
            self.severity_filter = sev
            for name in SEVERITY_FILTERS:
                btn = self.query_one(f"#flt-{name}", Button)
                btn.variant = "primary" if name == sev else "default"
            self._populate_findings_table()

        @work(thread=True, exclusive=True, group="audit")
        def run_audit_worker(self) -> None:
            if self.active_target is None or not self.active_target.is_file():
                self.call_from_thread(self._render_audit_error, "No valid target file selected.")
                return

            check_contrast = self.query_one("#chk-contrast", Checkbox).value
            check_agent = self.query_one("#chk-agent", Checkbox).value
            check_code = self.query_one("#chk-code", Checkbox).value
            auto_contracts = self.query_one("#chk-contracts", Checkbox).value

            args = [str(self.active_target), "--json"]
            if check_contrast:
                args.append("--check-contrast")
            if check_agent:
                args.append("--check-agent-read")
            if check_code:
                args.append("--check-code")

            design_used: Path | None = None
            facts_used: Path | None = None
            if auto_contracts:
                design_used = _find_sibling_contract(self.active_target, "DESIGN.md")
                facts_used = _find_sibling_contract(self.active_target, "FACTS.md")
                if design_used:
                    args.extend(["--design", str(design_used)])
                if facts_used:
                    args.extend(["--facts", str(facts_used)])

            script = self.repo_root / "scripts" / "slop_lint.py"
            _, data, err = _run_json_script(script, args, self.repo_root)
            if data is None:
                self.call_from_thread(self._render_audit_error, err)
                return
            data["_design_used"] = design_used.name if design_used else None
            data["_facts_used"] = facts_used.name if facts_used else None
            self.call_from_thread(self._render_audit_result, data)

        def _render_audit_error(self, message: str) -> None:
            self.query_one("#score-card", Static).update(f"[bold #ef4444]AUDIT ERROR[/]\n{rich_escape(message)}")
            self.query_one("#status-pill", Static).update("[bold #ef4444]ERROR[/]")

        def _render_audit_result(self, data: dict[str, Any]) -> None:
            self.last_audit = data
            score_val = float(data.get("score", 0.0))
            grade = str(data.get("grade", "?"))
            passed = bool(data.get("passed", False))
            color = _grade_color(grade, passed)
            verdict = "PASS" if passed else "FAIL"
            min_score = data.get("min_score", 85)
            words = data.get("words", 0)
            crit = data.get("critical", 0)
            total_f = len(data.get("findings", []))

            self.query_one("#status-pill", Static).update(
                f"[bold {color}]● {verdict} {score_val:.1f} ({grade})[/]"
            )

            contracts = []
            if data.get("_design_used"):
                contracts.append("DESIGN.md")
            if data.get("_facts_used"):
                contracts.append("FACTS.md")
            contract_line = (
                f"[#22c55e]Contracts: {', '.join(contracts)}[/]"
                if contracts
                else "[#8d98ab]Contracts: none in folder[/]"
            )
            score_markup = (
                f"[bold #9fb0c7]SLOP GATE[/]  [bold {color}]{verdict}[/]\n"
                f"[bold {color}]{score_val:5.1f}[/] [#8d98ab]/ 100[/]   "
                f"[bold #ffffff on {color}]  {grade}  [/]\n"
                f"[#8d98ab]Min:[/] {min_score:g}  [#8d98ab]Words:[/] {words}\n"
                f"[#8d98ab]Findings:[/] [bold]{total_f}[/]  "
                f"[#8d98ab]Crit:[/] [bold {'#ef4444' if crit else '#22c55e'}]{crit}[/]\n"
                f"{contract_line}"
            )
            self.query_one("#score-card", Static).update(score_markup)

            breakdown = data.get("breakdown", {})
            lines = ["[bold #9fb0c7]CATEGORY PENALTIES[/]"]
            for cat, cap in CATEGORY_CAPS.items():
                pts = float(breakdown.get(cat, 0.0))
                bar = _build_bar(pts, cap, width=18)
                bar_col = "#22c55e" if pts == 0 else ("#f59e0b" if pts < cap * 0.45 else "#ef4444")
                lines.append(
                    f"[#cbd5e1]{cat:<10}[/] [{bar_col}]{bar}[/] "
                    f"[bold {bar_col}]{pts:4.1f}[/][#8d98ab]/{cap:4.1f}[/]"
                )
            self.query_one("#breakdown-card", Static).update("\n".join(lines))
            self._populate_findings_table()

        def _populate_findings_table(self) -> None:
            ft = self.query_one("#findings-table", DataTable)
            ft.clear()
            if not self.last_audit:
                return
            findings = self.last_audit.get("findings", [])
            shown = (
                findings
                if self.severity_filter == "all"
                else [f for f in findings if f.get("severity") == self.severity_filter]
            )
            self.filtered_findings = shown

            for f in shown:
                sev = str(f.get("severity", "low"))
                scol = _severity_color(sev)
                sev_text = Text(sev.upper()[:4], style=f"bold {scol}")
                msg = str(f.get("message", ""))
                if len(msg) > 34:
                    msg = msg[:33] + "…"
                ft.add_row(
                    sev_text,
                    str(f.get("line", 0)),
                    str(f.get("rule", "")),
                    f"-{f.get('points', 0):.1f}",
                    msg,
                )

            self.query_one("#filter-summary", Static).update(
                f"Showing [bold #e6ebf5]{len(shown)}[/] / {len(findings)} findings  "
                f"([#8d98ab]Filter: {self.severity_filter}[/])"
            )
            if shown:
                self._render_inspector(0)
            else:
                self.query_one("#inspector-card", Static).update(
                    "[bold #22c55e]✓ Zero findings matching current filter.[/] "
                    "[#8d98ab]This target passes the active static rules cleanly.[/]"
                )

        def _render_inspector(self, row_idx: int) -> None:
            if not self.is_mounted:
                return
            try:
                card = self.query_one("#inspector-card", Static)
            except NoMatches:
                return
            if not (0 <= row_idx < len(self.filtered_findings)):
                return
            f = self.filtered_findings[row_idx]
            sev = str(f.get("severity", "low"))
            scol = _severity_color(sev)
            rule = rich_escape(str(f.get("rule", "")))
            hint = rich_escape(str(f.get("hint", "")))
            line_no = int(f.get("line", 1))
            header = (
                f"[bold {scol}]{sev.upper()}[/] [bold #e6ebf5]{rule}[/] "
                f"[#8d98ab]line {line_no} (-{f.get('points', 0):.1f} pts)[/]\n"
                f"[bold #38bdf8]Hint:[/] {hint}"
            )
            target_file = self.repo_root / str(f.get("file", ""))
            if not target_file.is_file() and self.active_target:
                target_file = self.active_target
            snippet = _read_source_snippet(target_file, line_no, radius=1)
            code_lines = []
            for ln, text_line, is_hit in snippet:
                trimmed = rich_escape(text_line[:82])
                if is_hit:
                    code_lines.append(f"[bold {scol}]▶ {ln:4d} │ {trimmed}[/]")
                else:
                    code_lines.append(f"[#64748b]  {ln:4d} │ {trimmed}[/]")
            if not code_lines:
                excerpt = rich_escape(str(f.get("excerpt", ""))[:82])
                code_lines.append(f"[#cbd5e1]Excerpt: {excerpt}[/]")
            card.update(header + "\n" + "\n".join(code_lines))

        # ---------------- Tab 2: Deal ----------------

        @work(thread=True, exclusive=True, group="deal")
        def run_deal_worker(self, write_design: bool = False) -> None:
            kind = str(self.query_one("#deal-kind", Select).value)
            seed_raw = self.query_one("#deal-seed", Input).value.strip()
            hero = str(self.query_one("#deal-hero", Select).value)
            name = self.query_one("#deal-name", Input).value.strip() or "My Project"
            out_path = self.query_one("#deal-out-path", Input).value.strip()

            args = ["--kind", kind, "--name", name, "--json"]
            if seed_raw.lstrip("-").isdigit():
                args.extend(["--seed", seed_raw])
            if hero:
                args.extend(["--hero", hero])
            saved_target: Path | None = None
            if write_design and out_path:
                saved_target = (self.repo_root / out_path).resolve()
                args.extend(["--write-design", str(saved_target)])

            script = self.repo_root / "scripts" / "deal.py"
            _, data, err = _run_json_script(script, args, self.repo_root)
            if data is None:
                self.call_from_thread(
                    self.query_one("#deal-output", Static).update,
                    f"[bold #ef4444]DEAL ERROR[/]\n{rich_escape(err)}",
                )
                return
            self.call_from_thread(self._render_deal_result, data, saved_target)

        def _render_deal_result(self, data: dict[str, Any], saved_target: Path | None) -> None:
            self.last_deal = data
            tokens: dict[str, str] = data.get("tokens", {})
            dials: dict[str, int] = data.get("dials", {})
            bg = tokens.get("--bg", "#111315")
            surface = tokens.get("--surface", "#ffffff")
            ink = tokens.get("--ink", "#111315")
            muted = tokens.get("--muted", "#4b5563")
            accent = tokens.get("--accent", "#1d4ed8")
            accent_ink = tokens.get("--accent-ink", "#ffffff")

            def _pips(val: int) -> str:
                return "[#3b82f6]" + ("● " * val) + "[/][#334155]" + ("○ " * max(0, 3 - val)) + "[/]"

            tok_items = list(tokens.items())
            swatch_rows = []
            for idx in range(0, len(tok_items), 2):
                k1, h1 = tok_items[idx]
                left = f"[on {h1}]    [/] [bold #e6ebf5]{k1:<12}[/] [#9fb0c7]{h1:<8}[/]"
                if idx + 1 < len(tok_items):
                    k2, h2 = tok_items[idx + 1]
                    right = f"   [on {h2}]    [/] [bold #e6ebf5]{k2:<12}[/] [#9fb0c7]{h2:<8}[/]"
                else:
                    right = ""
                swatch_rows.append("  " + left + right)

            moment_lines = "\n".join(
                f"  [#22c55e]•[/] {rich_escape(m)}" for m in data.get("moments", [])
            )
            webgl_badge = (
                f"[#22c55e]Allowed (max {data.get('webgl_max_contexts', 0)} ctx)[/]"
                if data.get("allow_webgl")
                else "[#f59e0b]Disallowed (CSS/SVG only)[/]"
            )

            rendered = (
                f"[bold #e6ebf5]{rich_escape(str(data.get('palette_label', '')))}[/]  "
                f"[#8d98ab](seed={data.get('seed')} · kind={data.get('kind')})[/]\n\n"
                f"[bold #9fb0c7]LIVE TOKEN SWATCHES & SURFACE PREVIEW[/]\n"
                + "\n".join(swatch_rows)
                + "\n\n"
                f"  [{ink} on {bg}]  BG CANVAS  [/] "
                f"[{ink} on {surface}]  SURFACE CARD · Body Text  [/] "
                f"[{muted} on {surface}] Muted [/] "
                f"[bold {accent_ink} on {accent}]  PRIMARY CTA  [/]\n\n"
                f"[bold #9fb0c7]TYPOGRAPHY STACK[/]  [#8d98ab]({rich_escape(str(data.get('font_pairing_id', '')))})[/]\n"
                f"  [#8d98ab]Display:[/] {rich_escape(str(data.get('font_display', '')))}\n"
                f"  [#8d98ab]Sans   :[/] {rich_escape(str(data.get('font_sans', '')))}\n"
                f"  [#8d98ab]Mono   :[/] {rich_escape(str(data.get('font_mono', '')))}\n\n"
                f"[bold #9fb0c7]HERO & INTERACTION CONTRACT[/]\n"
                f"  [#8d98ab]Layout :[/] [bold #38bdf8]{rich_escape(str(data.get('hero_layout', '')))}[/] — "
                f"{rich_escape(str(data.get('hero_structure', '')))}\n"
                f"  [#8d98ab]WebGL  :[/] {webgl_badge}\n"
                f"  [#8d98ab]Dials  :[/] ENERGY {_pips(int(dials.get('ENERGY', 1)))}  "
                f"RHYTHM {_pips(int(dials.get('RHYTHM', 1)))}  "
                f"MOTION {_pips(int(dials.get('MOTION', 1)))}\n\n"
                f"[bold #9fb0c7]REQUIRED SIGNATURE MOMENTS[/]\n"
                f"{moment_lines}"
            )
            self.query_one("#deal-output", Static).update(rendered)
            if saved_target is not None:
                self.query_one("#deal-save-status", Static).update(
                    f"[#22c55e]✓ Saved {_safe_rel(saved_target, self.repo_root)}[/]"
                )

        # ---------------- Tab 3: Contrast ----------------

        @work(thread=True, exclusive=True, group="pair")
        def run_pair_check_worker(self) -> None:
            fg = self.query_one("#pair-fg", Input).value.strip()
            bg = self.query_one("#pair-bg", Input).value.strip()
            if not fg or not bg:
                return
            script = self.repo_root / "scripts" / "token_contrast.py"
            _, data, err = _run_json_script(
                script, ["--pair", fg, bg, "--suggest", "--json"], self.repo_root
            )
            if data is None or "ratio" not in data:
                self.call_from_thread(
                    self.query_one("#pair-result", Static).update,
                    f"[#ef4444]{rich_escape(err or 'Invalid hex pair')}[/]",
                )
                return
            self.call_from_thread(self._render_pair_result, data)

        def _render_pair_result(self, r: dict[str, Any]) -> None:
            fg = str(r.get("fg", "#ffffff"))
            bg = str(r.get("bg", "#000000"))
            ratio = float(r.get("ratio", 0.0))
            aa = bool(r.get("aa_normal", r.get("aa_pass", False)))
            aa_large = bool(r.get("aa_large", False))
            aaa = bool(r.get("aaa_normal", r.get("aaa_pass", False)))
            sug = r.get("suggestion") or r.get("suggested_fg")
            if aaa:
                badge = "[bold #22c55e]AA+AAA PASS[/]"
            elif aa:
                badge = "[bold #22c55e]AA PASS[/]"
            elif aa_large:
                badge = "[bold #f59e0b]AA LARGE ONLY[/]"
            else:
                badge = "[bold #ef4444]AA FAIL[/]"
            sug_part = f"   [#f59e0b]Fix:[/] [{sug} on {bg}] Aa [/] [bold]{sug}[/]" if sug else ""
            self.query_one("#pair-result", Static).update(
                f"[{fg} on {bg}]  Aa  [/]  [bold]{ratio:.2f}:1[/]  {badge}{sug_part}"
            )

        @work(thread=True, exclusive=True, group="contrast")
        def run_contrast_worker(self) -> None:
            if self.active_target is None or not self.active_target.is_file():
                return
            failures_only = self.query_one("#chk-failures-only", Checkbox).value
            args = [str(self.active_target), "--suggest", "--json"]
            if failures_only:
                args.append("--failures-only")
            script = self.repo_root / "scripts" / "token_contrast.py"
            _, data, err = _run_json_script(script, args, self.repo_root)
            if data is None:
                self.call_from_thread(
                    self.query_one("#contrast-summary-text", Static).update,
                    f"[#ef4444]Contrast error: {rich_escape(err)}[/]",
                )
                return
            self.call_from_thread(self._render_contrast_result, data)

        def _render_contrast_result(self, data: dict[str, Any]) -> None:
            self.last_contrast = data
            checked = int(data.get("checked", 0))
            failures = int(data.get("failures", 0))
            passed = bool(data.get("passed", True))
            col = "#22c55e" if passed else "#ef4444"
            self.query_one("#contrast-summary-text", Static).update(
                f"[bold {col}]{'PASS' if passed else 'FAIL'}[/]  "
                f"Checked: [bold]{checked}[/] pairs  ·  "
                f"Failures: [bold {col}]{failures}[/]  ·  "
                f"[#8d98ab]{_safe_rel(self.active_target, self.repo_root) if self.active_target else ''}[/]"
            )
            ct = self.query_one("#contrast-table", DataTable)
            ct.clear()
            for r in data.get("results", []):
                fg = str(r.get("fg", "#ffffff"))
                bg = str(r.get("bg", "#000000"))
                swatch = Text(" Aa ", style=f"{fg} on {bg}")
                aa_pass = bool(r.get("aa_pass", False))
                aa_text = Text("PASS" if aa_pass else "FAIL", style="bold #22c55e" if aa_pass else "bold #ef4444")
                lc = float(r.get("apca_lc", 0.0))
                apca_pass = bool(r.get("apca_pass", True))
                apca_text = Text(f"{lc:+.1f}", style="#22c55e" if apca_pass else "#f59e0b")
                sug = r.get("suggestion") or r.get("suggested_fg")
                sug_text = Text(f" Aa {sug} ", style=f"{sug} on {bg}") if sug else Text("—", style="#64748b")
                ct.add_row(
                    swatch,
                    str(r.get("line", 0)),
                    str(r.get("selector", ""))[:24],
                    fg,
                    bg,
                    f"{float(r.get('ratio', 0.0)):.2f}:1",
                    aa_text,
                    apca_text,
                    sug_text,
                )

        # ---------------- Tab 4: Structure ----------------

        @work(thread=True, exclusive=True, group="structure")
        def run_structure_worker(self) -> None:
            if self.active_target is None or not self.active_target.is_file():
                return
            script = self.repo_root / "scripts" / "web_checker.py"
            _, data, err = _run_json_script(
                script, [str(self.active_target), "--json"], self.repo_root
            )
            if data is None or "static" not in data:
                self.call_from_thread(
                    self.query_one("#structure-assets", Static).update,
                    f"[#ef4444]Structure check error: {rich_escape(err)}[/]",
                )
                return
            self.call_from_thread(self._render_structure_result, data["static"])

        def _render_structure_result(self, st: dict[str, Any]) -> None:
            self.last_structure = st
            assets = st.get("assets", {})
            present = st.get("present", [])
            missing = st.get("missing", [])
            warnings = st.get("warnings", [])
            ctas = st.get("cta_count", 0)
            dup_ctas = st.get("duplicate_ctas", [])
            total_checks = len(present) + len(missing)

            self.query_one("#structure-assets", Static).update(
                f"[bold #38bdf8]{len(present)}/{total_checks}[/] landmarks  ·  "
                f"HTML [bold]{assets.get('html_kb', 0):.2f} KB[/]  ·  "
                f"CSS [bold]{assets.get('inline_css_kb', 0):.2f} KB[/]  ·  "
                f"JS [bold]{assets.get('inline_js_kb', 0):.2f} KB[/]  ·  "
                f"Images [bold]{assets.get('image_count', 0)}[/]  ·  "
                f"CTAs [bold]{ctas}[/] (dup: {len(dup_ctas)})"
            )

            pres_lines = [f"[bold #22c55e]PRESENT LANDMARKS ({len(present)})[/]\n"]
            for item in present:
                pres_lines.append(f"  [#22c55e]✓[/] {rich_escape(str(item))}")
            self.query_one("#structure-present-text", Static).update("\n".join(pres_lines))

            miss_lines = [f"[bold #f59e0b]MISSING / OPTIONAL ({len(missing)})[/]\n"]
            for item in missing:
                miss_lines.append(f"  [#f59e0b]○[/] {rich_escape(str(item))}")
            if warnings:
                miss_lines.append(f"\n[bold #ef4444]WARNINGS ({len(warnings)})[/]\n")
                for w in warnings:
                    miss_lines.append(f"  [#ef4444]![/] {rich_escape(str(w))}")
            if dup_ctas:
                miss_lines.append("\n[bold #f97316]DUPLICATE CTAs[/]")
                for d in dup_ctas:
                    miss_lines.append(f"  [#f97316]•[/] {rich_escape(str(d))}")
            self.query_one("#structure-missing-text", Static).update("\n".join(miss_lines))

        # ---------------- Tab 5: Benchmark ----------------

        @work(thread=True, exclusive=True, group="benchmark")
        def run_benchmark_worker(self) -> None:
            corpus_rel = str(self.query_one("#bench-corpus", Select).value)
            min_raw = self.query_one("#bench-min-score", Input).value.strip()
            use_contrast = self.query_one("#chk-bench-contrast", Checkbox).value

            self.bench_corpus_dir = (self.repo_root / corpus_rel).resolve()
            args = ["--corpus", corpus_rel, "--json"]
            try:
                float(min_raw)
                args.extend(["--min-score", min_raw])
            except ValueError:
                pass
            if not use_contrast:
                args.append("--no-contrast")

            self.call_from_thread(
                self.query_one("#bench-kpis", Static).update,
                "[#38bdf8]Running corpus evaluation…[/]",
            )
            script = self.repo_root / "scripts" / "eval_corpus.py"
            _, data, err = _run_json_script(script, args, self.repo_root, timeout=90)
            if data is None:
                self.call_from_thread(
                    self.query_one("#bench-kpis", Static).update,
                    f"[bold #ef4444]BENCHMARK ERROR[/]\n{rich_escape(err)}",
                )
                return
            self.call_from_thread(self._render_benchmark_result, data)

        def _render_benchmark_result(self, data: dict[str, Any]) -> None:
            self.last_bench = data
            m = data.get("metrics", {})
            c = data.get("counts", {})
            prec = float(m.get("precision", 0.0)) * 100
            rec = float(m.get("recall", 0.0)) * 100
            f1 = float(m.get("f1", 0.0)) * 100
            fpr = float(m.get("fpr", 0.0)) * 100
            fnr = float(m.get("fnr", 0.0)) * 100

            f1_col = "#22c55e" if f1 >= 90 else ("#f59e0b" if f1 >= 75 else "#ef4444")
            self.query_one("#bench-kpis", Static).update(
                f"[bold #9fb0c7]EVALUATION METRICS[/]  [#8d98ab]({rich_escape(str(data.get('corpus', '')))})[/]\n\n"
                f"  Precision [bold #e6ebf5]{prec:5.1f}%[/]    "
                f"Recall [bold #e6ebf5]{rec:5.1f}%[/]    "
                f"F1 [bold {f1_col}]{f1:5.1f}%[/]\n"
                f"  FPR       [bold {'#22c55e' if fpr == 0 else '#f59e0b'}]{fpr:5.1f}%[/]    "
                f"FNR    [bold {'#22c55e' if fnr == 0 else '#ef4444'}]{fnr:5.1f}%[/]    "
                f"[#8d98ab]Press Enter on any row to open in Audit[/]"
            )

            self.query_one("#bench-matrix", Static).update(
                f"[bold #9fb0c7]CONFUSION MATRIX[/]\n"
                f"           Pred Slop  Pred Clean\n"
                f"Act Slop   [bold #22c55e]{int(c.get('tp', 0)):>6} TP[/]   "
                f"[bold {'#ef4444' if c.get('fn', 0) else '#64748b'}]{int(c.get('fn', 0)):>6} FN[/]\n"
                f"Act Clean  [bold {'#f59e0b' if c.get('fp', 0) else '#64748b'}]{int(c.get('fp', 0)):>6} FP[/]   "
                f"[bold #22c55e]{int(c.get('tn', 0)):>6} TN[/]"
            )

            bt = self.query_one("#bench-table", DataTable)
            bt.clear()
            for item in data.get("files", []):
                ok = bool(item.get("correct", False))
                ok_txt = Text("✓", style="bold #22c55e") if ok else Text("✗", style="bold #ef4444")
                pred = str(item.get("predicted", ""))
                pred_txt = Text(pred, style="#22c55e" if pred == "clean" else "#ef4444")
                bt.add_row(
                    str(item.get("file", "")),
                    str(item.get("expected", "")),
                    pred_txt,
                    ok_txt,
                    f"{float(item.get('score', 0.0)):.1f}",
                    str(item.get("grade", "")),
                    str(item.get("findings", 0)),
                    ", ".join(item.get("top_rules", [])[:3]),
                )


        # ---------------- Tab 6: Snapshot ----------------

        def action_snap_commit_clean(self) -> None:
            if self._typing_focused() or self.query_one("#tabs", TabbedContent).active != "tab-snapshot":
                return
            self._commit_selected_snapshot("clean")

        def action_snap_commit_slop(self) -> None:
            if self._typing_focused() or self.query_one("#tabs", TabbedContent).active != "tab-snapshot":
                return
            self._commit_selected_snapshot("slop")

        def action_snap_drop(self) -> None:
            if self._typing_focused() or self.query_one("#tabs", TabbedContent).active != "tab-snapshot":
                return
            self._drop_selected_snapshot()

        def action_snap_bulk_paste(self) -> None:
            if self._typing_focused() or self.query_one("#tabs", TabbedContent).active != "tab-snapshot":
                return
            self._open_bulk_paste_modal()

        def action_snap_export_ref(self) -> None:
            if self._typing_focused() or self.query_one("#tabs", TabbedContent).active != "tab-snapshot":
                return
            self._export_selected_reference_card()

        def action_snap_cleanroom(self) -> None:
            if self._typing_focused() or self.query_one("#tabs", TabbedContent).active != "tab-snapshot":
                return
            self.run_cleanroom_study_worker()

        @on(Button.Pressed, "#btn-snap-cleanroom")
        def _on_snap_cleanroom(self) -> None:
            self.run_cleanroom_study_worker()

        @on(Button.Pressed, "#btn-snap-add")
        @on(Input.Submitted, "#snap-url")
        def _on_snap_add(self) -> None:
            url_inp = self.query_one("#snap-url", Input)
            raw_url = url_inp.value.strip()
            if not raw_url:
                self._set_snap_status("[#f59e0b]Enter a URL first.[/]")
                return
            label = str(self.query_one("#snap-label", Select).value)
            lang = str(self.query_one("#snap-lang", Select).value)
            added = self._enqueue_snapshot_items([{"url": raw_url, "label": label, "lang": lang}])
            url_inp.value = ""
            if added:
                self._set_snap_status(f"[#38bdf8]Queued {added} URL. Press Fetch (r).[/]")

        @on(Button.Pressed, "#btn-snap-bulk")
        def _on_snap_bulk(self) -> None:
            self._open_bulk_paste_modal()

        def _open_bulk_paste_modal(self) -> None:
            def _handle_result(items: list[dict[str, str]] | None) -> None:
                if not items:
                    return
                added = self._enqueue_snapshot_items(items)
                self._set_snap_status(f"[#38bdf8]Queued {added} URL(s) from bulk paste.[/]")

            self.push_screen(BulkPasteModal(), _handle_result)

        @on(Button.Pressed, "#btn-snap-manifest")
        def _on_snap_load_manifest(self) -> None:
            fw = _load_fetch_module(self.repo_root)
            manifest = fw.load_manifest(self.snap_corpus_dir)
            missing: list[dict[str, str]] = []
            for item in manifest:
                f = self.snap_corpus_dir / item["label"] / f"{item['slug']}.html"
                if not f.is_file():
                    missing.append(dict(item))
            if missing:
                added = self._enqueue_snapshot_items(missing)
                self._set_snap_status(f"[#38bdf8]Loaded {added} missing manifest site(s).[/]")
            else:
                # All manifest sites exist locally; load up to 6 recent entries for quick refresh
                sample = [dict(x) for x in manifest[-6:]]
                added = self._enqueue_snapshot_items(sample)
                self._set_snap_status(
                    f"[#22c55e]All {len(manifest)} manifest files exist.[/] [#8d98ab]Queued {added} for optional refresh.[/]"
                )

        @on(Button.Pressed, "#btn-snap-fetch")
        def _on_snap_fetch(self) -> None:
            self.run_snapshot_queue_worker()

        @on(Button.Pressed, "#btn-snap-clear")
        def _on_snap_clear(self) -> None:
            before = len(self.snap_queue)
            self.snap_queue = [q for q in self.snap_queue if q["status"] not in ("saved", "dup")]
            removed = before - len(self.snap_queue)
            self._refresh_snap_table()
            self._set_snap_status(f"[#8d98ab]Cleared {removed} completed item(s).[/]")

        @on(DataTable.RowHighlighted, "#snap-table")
        def _on_snap_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
            self.snap_selected_row = event.cursor_row
            self._render_snap_inspector(event.cursor_row)

        @on(DataTable.RowSelected, "#snap-table")
        def _on_snap_row_selected(self, event: DataTable.RowSelected) -> None:
            self.snap_selected_row = event.cursor_row
            self._open_selected_snapshot_in_audit()

        @on(Button.Pressed, "#btn-snap-save-clean")
        def _on_snap_save_clean(self) -> None:
            self._commit_selected_snapshot("clean")

        @on(Button.Pressed, "#btn-snap-save-slop")
        def _on_snap_save_slop(self) -> None:
            self._commit_selected_snapshot("slop")

        @on(Button.Pressed, "#btn-snap-audit")
        def _on_snap_open_audit(self) -> None:
            self._open_selected_snapshot_in_audit()

        @on(Button.Pressed, "#btn-snap-retry-browser")
        def _on_snap_retry_browser(self) -> None:
            item = self._get_selected_snap_item()
            if item is None:
                return
            item["status"] = "queued"
            item["force_browser"] = True
            item["error"] = ""
            self._refresh_snap_table()
            self.run_snapshot_queue_worker(only_ids={item["id"]})

        @on(Button.Pressed, "#btn-snap-drop")
        def _on_snap_drop_btn(self) -> None:
            self._drop_selected_snapshot()

        def _set_snap_status(self, markup: str) -> None:
            try:
                self.query_one("#snap-action-status", Static).update(markup)
            except NoMatches:
                pass

        def _refresh_snap_corpus_badge(self) -> None:
            fw = _load_fetch_module(self.repo_root)
            ev = fw.load_eval_log(self.snap_corpus_dir)
            sites = ev.get("sites", [])
            n_clean = sum(1 for s in sites if s.get("label") == "clean")
            n_slop = sum(1 for s in sites if s.get("label") == "slop")
            q_ready = sum(1 for q in self.snap_queue if q["status"] == "ready")
            q_total = len(self.snap_queue)
            try:
                self.query_one("#snap-corpus-badge", Static).update(
                    f"Corpus: [bold #e6ebf5]{len(sites)}[/] ([#22c55e]{n_clean}C[/]/[#ef4444]{n_slop}S[/]) · "
                    f"Queue: [bold #38bdf8]{q_total}[/] ({q_ready} ready)"
                )
            except NoMatches:
                pass

        def _get_selected_snap_item(self) -> dict[str, Any] | None:
            if 0 <= self.snap_selected_row < len(self.snap_queue):
                return self.snap_queue[self.snap_selected_row]
            return None

        def _enqueue_snapshot_items(self, raw_items: list[dict[str, str]]) -> int:
            fw = _load_fetch_module(self.repo_root)
            existing_slugs = {e.get("slug", "") for e in fw.load_manifest(self.snap_corpus_dir)}
            existing_slugs.update(q["slug"] for q in self.snap_queue)
            queued_urls = {fw.normalize_url(q["url"]).rstrip("/").lower() for q in self.snap_queue}

            added = 0
            for raw in raw_items:
                norm_url = fw.normalize_url(raw.get("url", ""))
                if not norm_url:
                    continue
                url_key = norm_url.rstrip("/").lower()
                if url_key in queued_urls:
                    continue
                lang = raw.get("lang") or "auto"
                label = raw.get("label") or "triage"
                slug = raw.get("slug") or fw.suggest_slug(
                    norm_url,
                    lang=("id" if lang == "id" else "en"),
                    existing_slugs=existing_slugs,
                )
                dup = fw.find_duplicate(self.snap_corpus_dir, url=norm_url)
                existing_slugs.add(slug)
                queued_urls.add(url_key)
                self.snap_queue.append(
                    {
                        "id": self.snap_next_id,
                        "url": norm_url,
                        "slug": slug,
                        "lang": lang,
                        "label": label,
                        "origin": raw.get("origin", ""),
                        "status": "queued",
                        "stage": "",
                        "record": None,
                        "html": "",
                        "staged_path": None,
                        "saved_path": None,
                        "dup": dup,
                        "error": "",
                        "force_browser": False,
                    }
                )
                self.snap_next_id += 1
                added += 1

            self._refresh_snap_table()
            return added

        def _refresh_snap_table(self) -> None:
            try:
                st = self.query_one("#snap-table", DataTable)
            except NoMatches:
                return
            prev_row = min(self.snap_selected_row, max(0, len(self.snap_queue) - 1))
            st.clear()
            status_styles = {
                "queued": ("QUEUED", "#8d98ab"),
                "fetching": ("FETCH…", "#38bdf8"),
                "inlining": ("INLINE", "#38bdf8"),
                "linting": ("LINT…", "#38bdf8"),
                "ready": ("READY", "#22c55e"),
                "saved": ("SAVED", "#10b981"),
                "dup": ("DUP", "#f59e0b"),
                "error": ("ERROR", "#ef4444"),
            }
            for item in self.snap_queue:
                rec = item.get("record")
                st_label, st_col = status_styles.get(item["status"], (item["status"].upper(), "#8d98ab"))
                status_cell = Text(st_label, style=f"bold {st_col}")

                slug_str = str(item.get("slug", ""))[:20]
                lang_str = str((rec or {}).get("lang") or item.get("lang") or "auto")[:4]
                dest = str((rec or {}).get("label") or item.get("label") or "triage")
                dest_col = "#22c55e" if dest == "clean" else ("#ef4444" if dest == "slop" else "#f59e0b")
                dest_cell = Text(dest[:6], style=dest_col)

                if rec:
                    sz = _format_bytes(int(rec.get("bytes", 0)))
                    if rec.get("size_warning"):
                        size_cell = Text(f"!{sz}", style="bold #f59e0b")
                    else:
                        size_cell = Text(sz, style="#cbd5e1")
                    words_str = str(int(rec.get("visible_words", 0)))
                    sc = float(rec.get("score", 0.0))
                    gr = str(rec.get("grade", ""))
                    sc_col = _grade_color(gr, sc >= 85.0 and not rec.get("critical"))
                    score_cell = Text(f"{sc:5.1f} {gr}", style=f"bold {sc_col}")
                else:
                    size_cell = Text("—", style="#64748b")
                    words_str = "—"
                    score_cell = Text("—", style="#64748b")

                if item.get("error"):
                    note = item["error"]
                    note_cell = Text(note[:42] + ("…" if len(note) > 42 else ""), style="#ef4444")
                elif item.get("dup") and item["status"] != "saved":
                    dup_slug = item["dup"]["existing"].get("slug", "?")
                    url_short = item["url"].replace("https://", "").replace("http://", "")
                    note_cell = Text(f"[dup:{dup_slug}] {url_short}"[:42], style="#f59e0b")
                else:
                    url_short = item["url"].replace("https://", "").replace("http://", "")
                    note_cell = Text(url_short[:42] + ("…" if len(url_short) > 42 else ""), style="#cbd5e1")

                st.add_row(status_cell, slug_str, lang_str, dest_cell, size_cell, words_str, score_cell, note_cell)

            if self.snap_queue:
                st.move_cursor(row=prev_row)
                self.snap_selected_row = prev_row
            self._render_snap_inspector(self.snap_selected_row)
            self._refresh_snap_corpus_badge()

        def _render_snap_inspector(self, row_idx: int) -> None:
            try:
                panel = self.query_one("#snap-detail", Static)
            except NoMatches:
                return
            if not (0 <= row_idx < len(self.snap_queue)):
                panel.update(
                    "[#8d98ab]Add a URL above, press Bulk Paste (b), or Load Manifest to queue website snapshots.[/]"
                )
                return
            item = self.snap_queue[row_idx]
            rec = item.get("record")
            dup = item.get("dup")
            dup_str = (
                f"[#f59e0b]Matches {rich_escape(str(dup['existing'].get('slug', '?')))} ({dup['reason']})[/]"
                if dup
                else "[#22c55e]New (no duplicate)[/]"
            )

            if item.get("error"):
                spa_hint = (
                    " [#38bdf8]Tip: Click Retry Browser to render client-side SPA with Chromium.[/]"
                    if "SPA" in item["error"] or "80" in item["error"]
                    else ""
                )
                panel.update(
                    f"[bold #e6ebf5]Slug:[/] {rich_escape(item['slug'])}  ·  [bold]URL:[/] {rich_escape(item['url'])}\n"
                    f"[bold #ef4444]Error:[/] {rich_escape(item['error'])}{spa_hint}\n"
                    f"[bold]Duplicate check:[/] {dup_str}"
                )
                return

            if not rec:
                panel.update(
                    f"[bold #e6ebf5]Slug:[/] {rich_escape(item['slug'])}  ·  [bold]URL:[/] {rich_escape(item['url'])}\n"
                    f"[bold]Status:[/] {item['status'].upper()}  ·  [bold]Target:[/] {item['label']} ({item['lang']})  ·  "
                    f"[bold]Duplicate check:[/] {dup_str}\n"
                    f"[#8d98ab]Press Fetch (r) to download, inline CSS, validate, and run slop_lint before committing.[/]"
                )
                return

            rules = rec.get("rules", [])
            rules_preview = ", ".join(rules[:6]) + (f" (+{len(rules) - 6})" if len(rules) > 6 else "")
            if not rules_preview:
                rules_preview = "none"
            warn_line = ""
            if rec.get("size_warning"):
                warn_line = f"  ·  [bold #f59e0b]⚠ Large snapshot ({_format_bytes(rec['bytes'])} > 750KB)[/]"
            saved_line = ""
            if item.get("saved_path"):
                saved_line = f"  ·  [bold #10b981]Saved: {rich_escape(_safe_rel(Path(item['saved_path']), self.repo_root))}[/]"
            sc_col = _grade_color(rec["grade"], rec["score"] >= 85.0 and not rec.get("critical"))
            panel.update(
                f"[bold #e6ebf5]{rich_escape(rec['slug'])}[/]  ·  [bold]URL:[/] {rich_escape(rec['url'])}  ·  "
                f"[#8d98ab]{rec.get('fetch_mode', 'http')} {rec.get('http_status', 200)}[/]{saved_line}\n"
                f"[bold]Size:[/] {_format_bytes(rec['bytes'])} (CSS {_format_bytes(rec['css_bytes'])}, {rec['inlined_sheets']} sheets)  ·  "
                f"[bold]Words:[/] {rec['visible_words']}  ·  [bold]SHA:[/] {rec['sha256']}  ·  {dup_str}{warn_line}\n"
                f"[bold]Lint:[/] [bold {sc_col}]{rec['score']:.1f} ({rec['grade']})[/] ({rec['findings_count']} findings)  ·  "
                f"[bold]Rules:[/] [#cbd5e1]{rich_escape(rules_preview)}[/]"
            )

        @work(thread=True, exclusive=True, group="snapshot")
        def run_snapshot_queue_worker(self, only_ids: set[int] | None = None) -> None:
            fw = _load_fetch_module(self.repo_root)
            strip_uris = self.query_one("#chk-snap-strip", Checkbox).value
            use_browser_default = self.query_one("#chk-snap-browser", Checkbox).value
            targets = [
                q
                for q in self.snap_queue
                if (only_ids is None and q["status"] in ("queued", "error"))
                or (only_ids is not None and q["id"] in only_ids)
            ]
            if not targets:
                self.call_from_thread(self._set_snap_status, "[#8d98ab]No queued or failed items to fetch.[/]")
                return

            self.call_from_thread(
                self._set_snap_status, f"[#38bdf8]Fetching {len(targets)} site(s) concurrently (3 workers)…[/]"
            )
            existing_slugs = {e.get("slug", "") for e in fw.load_manifest(self.snap_corpus_dir)}

            def _fetch_one(item: dict[str, Any]) -> None:
                def _prog(stage: str, detail: str) -> None:
                    if stage in ("fetching", "inlining", "linting"):
                        item["status"] = stage
                        self.call_from_thread(self._refresh_snap_table)

                use_browser = bool(item.get("force_browser") or use_browser_default)
                try:
                    rec, html = fw.capture_single_site(
                        item["url"],
                        slug=item["slug"] if item["lang"] != "auto" else "",
                        label=item["label"],
                        lang=item["lang"],
                        origin=item.get("origin", ""),
                        timeout=25,
                        strip_data_uris=strip_uris,
                        use_browser=use_browser,
                        existing_slugs=existing_slugs,
                        progress_cb=_prog,
                    )
                    staged = Path(self._snap_staging_dir.name) / f"{rec['slug']}.html"
                    staged.write_text(html, encoding="utf-8")
                    dup = fw.find_duplicate(self.snap_corpus_dir, url=rec["url"], sha256=rec["sha256"])
                    item["slug"] = rec["slug"]
                    item["lang"] = rec["lang"]
                    item["origin"] = rec["origin"]
                    item["record"] = rec
                    item["html"] = html
                    item["staged_path"] = staged
                    item["dup"] = dup
                    item["error"] = ""
                    item["status"] = "ready"
                except Exception as exc:
                    item["error"] = str(exc)
                    item["status"] = "error"
                finally:
                    item["force_browser"] = False
                    self.call_from_thread(self._refresh_snap_table)

            with ThreadPoolExecutor(max_workers=3) as pool:
                futs = [pool.submit(_fetch_one, item) for item in targets]
                for fut in as_completed(futs):
                    fut.result()

            ok_n = sum(1 for t in targets if t["status"] == "ready")
            err_n = sum(1 for t in targets if t["status"] == "error")
            self.call_from_thread(
                self._set_snap_status,
                f"[#22c55e]Done: {ok_n} ready[/] · [{'#ef4444' if err_n else '#8d98ab'}]{err_n} error[/] · Press c (clean) or s (slop)",
            )

        def _commit_selected_snapshot(self, label: str) -> None:
            item = self._get_selected_snap_item()
            if item is None:
                self._set_snap_status("[#f59e0b]Select a queue row first.[/]")
                return
            if not item.get("record") or not item.get("html"):
                self._set_snap_status("[#f59e0b]Fetch this URL before committing to corpus.[/]")
                return
            fw = _load_fetch_module(self.repo_root)
            try:
                saved_path, updated_rec = fw.commit_snapshot(
                    self.snap_corpus_dir,
                    item["record"],
                    item["html"],
                    label=label,
                    slug=item["slug"],
                    lang=item["lang"],
                    origin=item["origin"],
                )
            except Exception as exc:
                self._set_snap_status(f"[#ef4444]Commit failed: {rich_escape(str(exc))}[/]")
                return
            item["record"] = updated_rec
            item["label"] = label
            item["saved_path"] = saved_path
            item["status"] = "saved"
            item["dup"] = None
            self.last_bench = None  # Invalidate cached benchmark so Tab 5 reflects updated corpus
            self._refresh_snap_table()
            self._set_snap_status(
                f"[#22c55e]Saved -> {rich_escape(updated_rec['path'])} (manifest+logs synced)[/]"
            )

        def _open_selected_snapshot_in_audit(self) -> None:
            item = self._get_selected_snap_item()
            if item is None:
                return
            target = item.get("saved_path") or item.get("staged_path")
            if target and Path(target).is_file():
                tabs = self.query_one("#tabs", TabbedContent)
                self.set_focus(None)
                tabs.active = "tab-audit"
                self.call_after_refresh(setattr, tabs, "active", "tab-audit")
                self._set_active_target(Path(target))
            else:
                self._set_snap_status("[#f59e0b]Fetch this URL first to inspect it in Audit.[/]")

        def _export_selected_reference_card(self) -> Path | None:
            item = self._get_selected_snap_item()
            if item is None or not item.get("record") or not item.get("html"):
                self._set_snap_status("[#f59e0b]Fetch a URL first before exporting a Ref Card (e).[/]")
                return None
            fw = _load_fetch_module(self.repo_root)
            card_md = fw.extract_reference_card(item["record"], item["html"])
            drafts_dir = self.repo_root / "references" / "drafts"
            drafts_dir.mkdir(parents=True, exist_ok=True)
            out_path = drafts_dir / f"{item['slug']}.md"
            out_path.write_text(card_md, encoding="utf-8")
            rel = _safe_rel(out_path, self.repo_root)
            self._set_snap_status(f"[#38bdf8]Ref card -> {rich_escape(rel)}[/]")
            return out_path

        @work(thread=True, exclusive=True, group="cleanroom")
        def run_cleanroom_study_worker(self) -> None:
            item = self._get_selected_snap_item()
            if item is None:
                self.call_from_thread(self._set_snap_status, "[#f59e0b]Select a queue row for Clean-Room Study (w).[/]")
                return
            scripts_dir = str((self.repo_root / "scripts").resolve())
            if scripts_dir not in sys.path:
                sys.path.insert(0, scripts_dir)
            import cleanroom_study  # type: ignore[import-not-found]

            slug = item["slug"]
            out_dir = self.repo_root / "references" / "cleanroom" / slug
            local_target = item.get("saved_path") or item.get("staged_path")
            is_file = bool(local_target and Path(local_target).is_file())
            target = str(local_target) if is_file else item["url"]
            self.call_from_thread(
                self._set_snap_status,
                f"[#38bdf8]Clean-Room Study (1440/768/390px) -> {rich_escape(slug)}…[/]",
            )
            try:
                spec = cleanroom_study.run_cleanroom_study(
                    target,
                    out_dir=out_dir,
                    is_file=is_file,
                    capture_screenshots=True,
                )
            except Exception as exc:
                self.call_from_thread(
                    self._set_snap_status,
                    f"[#ef4444]Clean-Room error: {rich_escape(str(exc)[:52])}[/]",
                )
                return
            rel_bp = _safe_rel(out_dir / "DESIGN_BLUEPRINT.md", self.repo_root)
            n_tr = len(spec.get("motion", {}).get("transitions", []))
            n_sec = spec.get("viewports", {}).get("desktop", {}).get("section_count", 0)
            self.call_from_thread(
                self._set_snap_status,
                f"[#22c55e]Blueprint -> {rich_escape(rel_bp)} ({n_sec} sec, {n_tr} motion)[/]",
            )

        def _drop_selected_snapshot(self) -> None:
            if not (0 <= self.snap_selected_row < len(self.snap_queue)):
                return
            dropped = self.snap_queue.pop(self.snap_selected_row)
            self._refresh_snap_table()
            self._set_snap_status(f"[#8d98ab]Dropped {rich_escape(dropped['slug'])} from queue.[/]")

    return AntiSlopTUI(repo_root, initial_target, initial_tab)


def _run_textual_app(repo_root: Path, initial_target: Path | None, initial_tab: str = 'tab-audit') -> int:
    try:
        app = create_app(repo_root, initial_target, initial_tab=initial_tab)
    except ImportError:
        print(
            "anti-slop-web TUI requires the optional `textual` package.\n"
            "Install it with:\n"
            "    pip install textual\n"
            "Core CLI scripts (slop_lint.py, deal.py, token_contrast.py) remain zero-dependency.",
            file=sys.stderr,
        )
        return 2
    app.run()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="slop_tui",
        description="Interactive Textual TUI workbench for anti-slop-web (Audit, Deal, Contrast, Structure, Benchmark, Snapshot).",
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=None,
        help="Optional initial HTML/CSS/component file to audit",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Path to the anti-slop-web repository root (auto-detected by default)",
    )
    parser.add_argument(
        "--tab",
        choices=list(TAB_ALIASES.keys()),
        default="audit",
        help="Initial active tab (default: audit; use --tab snapshot for interactive website capture)",
    )
    parser.add_argument("--version", action="version", version=f"slop_tui {VERSION}")
    args = parser.parse_args(argv)

    repo_root = _detect_repo_root(args.root)
    initial = Path(args.target).resolve() if args.target else None
    return _run_textual_app(repo_root, initial, initial_tab=TAB_ALIASES[args.tab])


if __name__ == "__main__":
    raise SystemExit(main())
