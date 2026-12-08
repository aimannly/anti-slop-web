## Summary

Briefly describe what changed and why.

## Type of change

- [ ] Bug fix
- [ ] False-positive fix
- [ ] New lint rule
- [ ] Skill / reference documentation update
- [ ] README translation (`docs/i18n/`)
- [ ] CI / GitHub Action / tooling

## Checklist

- [ ] Ran `make check-all` locally (all unit tests, lint gates, and WCAG contrast checks pass).
- [ ] Kept `scripts/` dependency-free (Python 3.12+ stdlib only; Python 3.12+ stdlib only).
- [ ] Added both a **positive test** and a **false-positive guard** (if adding or changing a rule).
- [ ] Kept root `README.md` in English only (translations placed in `docs/i18n/README.<locale>.md`).
- [ ] Updated `CHANGELOG.md` when changing user-facing behavior.
- [ ] Verified no `__pycache__/`, `*.pyc`, or temporary snapshot files are staged.
