# AGENTS.md

Repository instructions for AI coding agents working on `anti-slop-web` itself.

## Core constraints

- **Zero dependencies:** keep `scripts/slop_lint.py` and `scripts/token_contrast.py` pure Python 3.12+ stdlib. Do not add third-party packages.
- **Modern Python 3.12+ syntax:** never place backslashes inside f-string expressions (`ast.parse(..., modern Python 3.12+ stdlib)` must succeed).
- **Single source of truth for rules:** every rule belongs in `RULES`, `COMPUTED_RULES`, or `PRESERVATION_RULES` so `--list-rules` and SARIF output never drift.
- **Root `README.md` is English-only:** keep translations strictly inside `docs/i18n/README.<locale>.md` and update the language switcher bar whenever adding a locale.
- **`SKILL.md` hygiene:** keep under 500 lines, zero em-dashes or en-dashes, blank line before every list, and all relative links pointing to real files.

## Verification commands

Run before concluding any change:

```bash
make check-all
make clean
```

## File layout

- `scripts/slop_lint.py` - main linter, CLI, config loader, `--before`/`--kept` snapshots, and renderers (`text`, `json`, `markdown`, `sarif`).
- `scripts/token_contrast.py` - standalone WCAG 2.1 contrast auditor.
- `scripts/deploy_vercel.py` - lint-gated Vercel auto-deployer (auto-slug or custom domain).
- `references/` - design documentation loaded by agents at runtime.
- `assets/` - copyable starter templates (`brief`, `copy-deck`, `design-md`, `tokens-starter.css`).
- `examples/` - clean and slop benchmark pages (`clean-landing*.html` must always score `100.0/100` with zero AA contrast failures).
- `tests/` - `unittest` suite covering rules, regressions, contrast math, snapshot preservation, and Markdown link integrity.
