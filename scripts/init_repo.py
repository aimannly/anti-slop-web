#!/usr/bin/env python3
"""Replace the repository template `OWNER` placeholder with your GitHub handle.

Zero-dependency Python 3.11+ helper so you do not have to search-and-replace
`OWNER` manually across READMEs, translations, CONTRIBUTING.md, and GitHub
templates before publishing your fork or repository.

Usage:
    python3 scripts/init_repo.py --check
    python3 scripts/init_repo.py --owner your-github-handle --dry-run
    python3 scripts/init_repo.py --owner your-github-handle
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Sequence

VERSION = "2.5.0"

TARGET_FILES: tuple[str, ...] = (
    "README.md",
    "CONTRIBUTING.md",
    ".github/ISSUE_TEMPLATE/config.yml",
    "docs/i18n/README.id.md",
    "docs/i18n/README.zh-CN.md",
    "docs/i18n/README.ja.md",
    "docs/i18n/README.es.md",
    "docs/i18n/README.ko.md",
)

# Valid GitHub username / organization handle (1-39 chars, alphanumeric + single hyphens)
_HANDLE_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
_OWNER_CONTEXT_RE = re.compile(
    r"(github\.com/|workflow/status/|uses:\s+)OWNER(?=/anti-slop-web)"
)


def find_owner_placeholders(root: Path) -> list[tuple[str, int, str]]:
    """Return `(rel_path, line_no, line_text)` for every remaining OWNER URL/Action ref."""
    hits: list[tuple[str, int, str]] = []
    for rel in TARGET_FILES:
        p = root / rel
        if not p.is_file():
            continue
        for idx, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if _OWNER_CONTEXT_RE.search(line):
                hits.append((rel, idx, line.strip()))
    return hits


def apply_owner(root: Path, owner: str, *, dry_run: bool = False) -> dict[str, int]:
    """Replace OWNER placeholders across template files and return per-file counts."""
    counts: dict[str, int] = {}
    for rel in TARGET_FILES:
        p = root / rel
        if not p.is_file():
            continue
        original = p.read_text(encoding="utf-8")
        updated, n = _OWNER_CONTEXT_RE.subn(rf"\g<1>{owner}", original)
        # Also remove the first-time setup blockquote banner in READMEs once configured
        if n > 0:
            counts[rel] = n
            if not dry_run:
                p.write_text(updated, encoding="utf-8")
    return counts


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Configure your GitHub username/organization across repo template files."
    )
    parser.add_argument(
        "--owner",
        help="Your GitHub username or organization (replaces OWNER in URLs and Action refs).",
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Repository root directory (default: current directory).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 1 if any unconfigured OWNER placeholders remain; exit 0 if clean.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview replacements without modifying files.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    if args.check:
        hits = find_owner_placeholders(root)
        if not hits:
            print("OK: no unconfigured OWNER placeholders found.")
            return 0
        print(f"Found {len(hits)} unconfigured OWNER placeholder(s):")
        for rel, line_no, text in hits:
            print(f"  {rel}:{line_no}  {text}")
        print("\nRun: python3 scripts/init_repo.py --owner <your-github-handle>")
        return 1

    if not args.owner:
        parser.error("Provide --owner <github-handle> or --check.")

    owner = args.owner.strip()
    if not _HANDLE_RE.match(owner) or owner.upper() == "OWNER":
        print(
            f"Error: '{owner}' is not a valid GitHub handle (alphanumeric/hyphens, 1-39 chars, not 'OWNER').",
            file=sys.stderr,
        )
        return 2

    counts = apply_owner(root, owner, dry_run=args.dry_run)
    mode = "DRY-RUN" if args.dry_run else "UPDATED"
    total = sum(counts.values())
    print(f"[{mode}] Replaced {total} OWNER reference(s) with '{owner}' across {len(counts)} file(s).")
    for rel, n in counts.items():
        print(f"  {rel}: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
