---
name: vercel-gated-deploy
description: Use when the user explicitly asks to deploy a finished static or frontend website (HTML, Next.js, Vite, Astro, SvelteKit, Nuxt, or Create React App) to Vercel with a pre-deploy anti-slop lint and WCAG contrast gate, either on an auto-generated *.vercel.app subdomain or a custom domain.
compatibility: Requires Python 3.11+ (stdlib only), Node.js 18+, Vercel CLI (`npm i -g vercel` or `npx` on PATH), a Vercel account (`vercel login` or `VERCEL_TOKEN` env var), and outbound network access to vercel.com for live deploys (`--doctor` and `--dry-run` run offline). Expects the full `anti-slop-web` repository layout (so `scripts/deploy_vercel.py` and `scripts/slop_lint.py` are present); if installed outside the repo, set `ANTI_SLOP_ROOT` to the `anti-slop-web` directory.
---

# vercel-gated-deploy

Optional companion skill to `anti-slop-web`. Use this skill **only** when the user explicitly asks to publish or deploy a website to Vercel.

> **Path resolution:** Run commands from the `anti-slop-web` repository root, or export `ANTI_SLOP_ROOT=/path/to/anti-slop-web` so commands do not depend on a hardcoded parent directory.

## Workflow

1. **Confirm prerequisites once:** verify the user has a Vercel account, local auth (`vercel login`) or `VERCEL_TOKEN` in their environment, Node.js 18+, and ask whether they want a custom domain or an auto-generated `*.vercel.app` subdomain. **Never** ask the user to paste tokens into source files or commit secrets to Git.
2. **Check readiness and preview safely (offline):**
   ```bash
   python3 "${ANTI_SLOP_ROOT:-.}/scripts/deploy_vercel.py" ./site --doctor
   python3 "${ANTI_SLOP_ROOT:-.}/scripts/deploy_vercel.py" ./site --dry-run --prod
   ```
   Ensure static sites have `index.html` at the deploy root to avoid 404s.
3. **Confirm before remote changes:** ask for explicit confirmation before pushing `--prod` or attaching a custom domain.
4. **Deploy:**
   ```bash
   # Auto-generated *.vercel.app subdomain (omit --name and --domain)
   python3 "${ANTI_SLOP_ROOT:-.}/scripts/deploy_vercel.py" ./site --prod --write-config

   # Custom domain (+ www) with DNS verification guidance
   python3 "${ANTI_SLOP_ROOT:-.}/scripts/deploy_vercel.py" ./site --prod --domain roster.id --with-www

   # Redesign-safe deploy (also enforces --kept snapshot)
   python3 "${ANTI_SLOP_ROOT:-.}/scripts/deploy_vercel.py" ./site --prod --kept .slop-before.json
   ```
5. **Return verification details:** share the live URL; if `--domain` was passed, return the exact project-specific `A` / `CNAME` / `TXT` record values from `vercel domains verify` (or Vercel `Settings -> Domains`) and remind the user to keep existing email `MX` records intact.

## References & Assets

- `references/vercel-deploy.md` (in `${ANTI_SLOP_ROOT:-.}`) - user preparation checklist, DNS table, and CI continuous-deploy guide.
- `assets/vercel.static.json` (in `${ANTI_SLOP_ROOT:-.}`) - security-hardened `vercel.json` starter for static websites.
- `assets/github-deploy-vercel.yml` (in `${ANTI_SLOP_ROOT:-.}`) - GitHub Actions workflow template for lint-gated Vercel deploys.
