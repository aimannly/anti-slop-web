# Contributing to anti-slop-web

Contributions are welcome, especially deterministic lint rules with low false-positive rates, false-positive fixes, language packs, and README translations.

## Design principles

1. **Zero external dependencies.** Everything inside `scripts/` must run on stock Python 3.11+ using only the standard library.
2. **Deterministic over probabilistic.** Rules must be observable, reproducible, and work offline without model calls.
3. **Every finding teaches the fix.** Never flag a pattern without providing a concrete replacement hint.
4. **No false-positive spam.** If a rule punishes legitimate craft on real-world reference sites, narrow the pattern or raise `count_over`.

## Local setup

```bash
git clone https://github.com/aimannly/anti-slop-web.git
cd anti-slop-web
make check-all
```

Verify Python 3.11+ syntax compatibility before committing (avoid backslashes inside f-string expressions so Python 3.11-3.14 stay green).

## Adding or updating a lint rule

1. Add the rule to `RULES` (regex-based) or `COMPUTED_RULES` (structural/count-based) in `scripts/slop_lint.py`.
2. Use a consistent ID prefix (`copy.*`, `copy.id.*`, `css.*`, `structure.*`, `proof.*`, `a11y.*`, `html.*`).
3. Include a **positive test** (must trigger) and a **false-positive guard** (legitimate usage that must NOT trigger) in `tests/test_slop_lint.py`.
4. Document the pattern in `references/slop-patterns.md` or `references/copy-rules.md` when adding a user-facing concept.
5. Run `make check-all` and confirm all examples and tests pass.

## Adding or updating a README translation

1. Keep the root `README.md` strictly in **English**.
2. Add translations under `docs/i18n/README.<locale>.md` (e.g. `README.fr.md`, `README.pt-BR.md`).
3. Mirror the section structure and code commands from `README.md`, and use `../../` prefixes for relative links to root files and images (for example, `../../docs/clean-landing.png`).
4. Add the new language to the switcher bar at the top of `README.md` and every `docs/i18n/README.*.md`.
5. Run `make test` to verify that all relative Markdown links resolve cleanly.

## Editing `SKILL.md`

- Keep `SKILL.md` concise (under 500 lines; target under 220 lines).
- Do not use em-dashes (`—`) or en-dashes (`–`) in `SKILL.md` (enforced by unit tests).
- Leave a blank line before every Markdown list.
- Confirm every relative link resolves (`SkillIntegrity` tests check this automatically).

## Pull request checklist

- [ ] `make check-all` passes locally without skipped checks.
- [ ] Zero third-party runtime dependencies added.
- [ ] New rules include both positive and false-positive unit tests.
- [ ] `CHANGELOG.md` updated under the next version heading.
- [ ] No `__pycache__/`, `*.pyc`, or temporary snapshot files committed.
