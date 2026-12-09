# GitHub Repository Settings & PR Review Checklist

GitHub repository metadata (About description, topics) and Pull Request actions live on GitHub's API rather than in Git files, so apply them once using either the `gh` CLI or the GitHub web UI.

## 1. Update repository description & topics

### Via `gh` CLI (fastest)

```bash
gh repo edit aimannly/anti-slop-web \
  --description "Agent skill and offline linter that keeps AI-built websites from looking AI-generated: buzzword copy, neon gradients, WCAG contrast, and redesign safety net." \
  --add-topic agent-skills \
  --add-topic web-design \
  --add-topic linter \
  --add-topic wcag \
  --add-topic accessibility \
  --add-topic tailwind \
  --add-topic svg-icons \
  --add-topic claude-skills
```

### Via GitHub Web UI

1. Open `https://github.com/aimannly/anti-slop-web`.
2. Click the gear icon next to **About** in the right sidebar.
3. Set **Description** to:
   `Agent skill and offline linter that keeps AI-built websites from looking AI-generated: buzzword copy, neon gradients, WCAG contrast, and redesign safety net.`
4. Add **Topics**:
   `agent-skills`, `web-design`, `linter`, `wcag`, `accessibility`, `tailwind`, `svg-icons`, `claude-skills`.
5. Click **Save changes**.

## 2. Review open Pull Requests

```bash
# List open PRs with CI status
gh pr list -R aimannly/anti-slop-web --state open

# Inspect each PR's checks and diff before deciding (never merge a PR with red CI)
gh pr checks <PR_NUMBER> -R aimannly/anti-slop-web
gh pr view <PR_NUMBER> -R aimannly/anti-slop-web
gh pr diff <PR_NUMBER> -R aimannly/anti-slop-web
```

Review checklist before merging any PR:
- All CI matrix jobs (`Python 3.11`, `3.12`, `3.13`, `3.14`) are green.
- Every new lint rule includes a positive test, a false-positive guard, a concrete replacement hint, and appears in `--list-rules`.
- Zero third-party dependencies were added to `scripts/`.
- Existing release tags (`v2.4.0`, `v2.5.0`, etc.) remain untouched.
