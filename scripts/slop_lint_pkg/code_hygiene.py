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
from pathlib import Path

from .models import Finding
from .parser import Doc

_SCRIPT_BLOCK_RE = re.compile(r"<script\b(?![^>]*application/ld\+json)[^>]*>(.*?)</script>", re.S | re.I)
_JS_EMPTY_CATCH_RE = re.compile(
    r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*(?://[^\n]*\s*|/\*.*?\*/\s*)*\}",
    re.S,
)
_LOCKFILES = ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb")


def check_js_error_masking(doc: Doc) -> list[Finding]:
    findings: list[Finding] = []
    ext = doc.path.suffix.lower()
    blocks: list[tuple[int, str]] = []
    if ext in {".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx"}:
        blocks.append((1, doc.raw))
    else:
        for m in _SCRIPT_BLOCK_RE.finditer(doc.raw):
            base_line = doc.raw[: m.start(1)].count("\n") + 1
            blocks.append((base_line, m.group(1)))

    for base_line, js in blocks:
        for m in _JS_EMPTY_CATCH_RE.finditer(js):
            line = base_line + js[: m.start()].count("\n")
            findings.append(
                Finding(
                    rule="code.js-empty-catch",
                    category="structure",
                    severity="critical",
                    file=doc.rel,
                    line=line,
                    excerpt=re.sub(r"\s+", " ", m.group(0)).strip()[:70],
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
