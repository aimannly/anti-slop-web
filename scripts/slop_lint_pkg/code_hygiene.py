"""Code hygiene and anti-slopsquatting checker (--check-code).

Detects:
  - code.js-empty-catch: silent JavaScript/TypeScript error masking (`catch (e) {}`).
  - code.py-error-masking: Python AST `except: pass` / silent exception swallowing.
  - supply.missing-lockfile: package.json dependencies present without a committed lockfile.
  - supply.unpinned-requirement: requirements.txt entries lacking exact version pin (==).

Zero external dependencies. Python 3.11+.
"""

from __future__ import annotations

import ast
import json
import re
from html.parser import HTMLParser
from pathlib import Path

from .models import Finding
from .parser import Doc


class _ScriptExtractor(HTMLParser):
    """Extract non-JSON-LD <script> bodies with 1-based start line numbers."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._in_script = False
        self._skip_script = False
        self._buf: list[str] = []
        self._start_line = 1
        self.blocks: list[tuple[int, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "script":
            attr_map = {k.lower(): (v or "").lower() for k, v in attrs}
            self._in_script = True
            self._skip_script = "application/ld+json" in attr_map.get("type", "")
            self._buf = []
            line, _ = self.getpos()
            self._start_line = line

    def handle_data(self, data: str) -> None:
        if self._in_script and not self._skip_script:
            self._buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._in_script:
            if not self._skip_script:
                body = "".join(self._buf)
                if body:
                    self.blocks.append((self._start_line, body))
            self._in_script = False
            self._skip_script = False
            self._buf = []


def _find_empty_js_catches(js: str) -> list[tuple[int, str]]:
    """Linear-time O(n) scanner for empty JS/TS catch blocks (immune to ReDoS)."""
    results: list[tuple[int, str]] = []
    n = len(js)
    for m in re.finditer(r"\bcatch\b", js):
        i = m.end()
        while i < n and js[i].isspace():
            i += 1
        if i < n and js[i] == "(":
            depth = 1
            i += 1
            while i < n and depth > 0:
                if js[i] == "(":
                    depth += 1
                elif js[i] == ")":
                    depth -= 1
                i += 1
            if depth != 0:
                continue
            while i < n and js[i].isspace():
                i += 1
        if i >= n or js[i] != "{":
            continue
        i += 1
        while i < n:
            if js[i].isspace():
                i += 1
            elif js.startswith("//", i):
                nl = js.find("\n", i + 2)
                i = n if nl == -1 else nl + 1
            elif js.startswith("/*", i):
                end_c = js.find("*/", i + 2)
                if end_c == -1:
                    i = n
                    break
                i = end_c + 2
            else:
                break
        if i < n and js[i] == "}":
            results.append((m.start(), js[m.start() : i + 1]))
    return results
_LOCKFILES = ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb")


def check_js_error_masking(doc: Doc) -> list[Finding]:
    findings: list[Finding] = []
    ext = doc.path.suffix.lower()
    blocks: list[tuple[int, str]] = []
    if ext in {".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx"}:
        blocks.append((1, doc.raw))
    else:
        ext_parser = _ScriptExtractor()
        try:
            ext_parser.feed(doc.raw)
            ext_parser.close()
        except Exception:
            pass
        blocks.extend(ext_parser.blocks)

    for base_line, js in blocks:
        for offset, excerpt_raw in _find_empty_js_catches(js):
            line = base_line + js[:offset].count("\n")
            findings.append(
                Finding(
                    rule="code.js-empty-catch",
                    category="structure",
                    severity="critical",
                    file=doc.rel,
                    line=line,
                    excerpt=re.sub(r"\s+", " ", excerpt_raw).strip()[:70],
                    message="Silent error masking: empty catch {} block swallows runtime failures.",
                    hint="Log or surface the error to the user state (error UI) instead of swallowing it silently.",
                    points=15.0,
                )
            )
    return findings


def check_python_error_masking(py_path: Path, rel: str | None = None) -> list[Finding]:
    findings: list[Finding] = []
    label = rel or str(py_path)
    try:
        src = py_path.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=label)
    except (OSError, SyntaxError):
        return findings

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler):
            is_pass_only = len(node.body) == 1 and isinstance(node.body[0], ast.Pass)
            is_ellipsis_only = (
                len(node.body) == 1
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and node.body[0].value.value is Ellipsis
            )
            if is_pass_only or is_ellipsis_only:
                findings.append(
                    Finding(
                        rule="code.py-error-masking",
                        category="structure",
                        severity="critical",
                        file=label,
                        line=node.lineno,
                        excerpt="except ...: pass",
                        message="Silent Python error masking: exception handler swallows errors with pass.",
                        hint="Handle the specific exception explicitly or log/re-raise instead of silently passing.",
                        points=15.0,
                    )
                )
    return findings


def check_supply_chain(project_dir: Path) -> list[Finding]:
    findings: list[Finding] = []
    pkg_json = project_dir / "package.json"
    if pkg_json.is_file():
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}
        deps = data.get("dependencies") or {}
        dev_deps = data.get("devDependencies") or {}
        if (deps or dev_deps) and not any((project_dir / lf).is_file() for lf in _LOCKFILES):
            findings.append(
                Finding(
                    rule="supply.missing-lockfile",
                    category="structure",
                    severity="high",
                    file=str(pkg_json.name),
                    line=1,
                    excerpt="package.json without lockfile",
                    message="Dependencies declared in package.json without a committed lockfile (slopsquatting/drift risk).",
                    hint="Commit package-lock.json / pnpm-lock.yaml and verify every new dependency on the registry before installing.",
                    points=5.0,
                )
            )

    req_txt = project_dir / "requirements.txt"
    if req_txt.is_file():
        for idx, raw_line in enumerate(req_txt.read_text(encoding="utf-8").splitlines(), start=1):
            line = raw_line.split("#", 1)[0].strip()
            if not line or line.startswith("-"):
                continue
            if "==" not in line:
                findings.append(
                    Finding(
                        rule="supply.unpinned-requirement",
                        category="structure",
                        severity="medium",
                        file=str(req_txt.name),
                        line=idx,
                        excerpt=line,
                        message=f'Unpinned Python requirement "{line}" increases slopsquatting and supply-chain drift risk.',
                        hint="Pin exact verified versions (package==X.Y.Z) and prefer pip --require-hashes in CI.",
                        points=3.0,
                    )
                )
    return findings
