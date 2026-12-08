---
name: vercel-gated-deploy
description: Use when the user explicitly asks to deploy a finished static or frontend website (HTML, Next.js, Vite, Astro, SvelteKit, Nuxt, or Create React App) to Vercel with a pre-deploy anti-slop lint and WCAG contrast gate, either on an auto-generated *.vercel.app subdomain or a custom domain.
compatibility: Requires Python 3.12+ (stdlib only), Node.js 18+, Vercel CLI (`npm i -g vercel` or `npx` on PATH), a Vercel account (`vercel login` or `VERCEL_TOKEN` env var), and outbound network access to vercel.com for live deploys (`--doctor` and `--dry-run` run offline).
---

# vercel-gated-deploy

Optional companion skill to `anti-slop-web`. Use this skill **only** when the user explicitly asks to publish or deploy a website to Vercel.

## Workflow

1. **Confirm prerequisites once:** verify the user has a Vercel account, local auth (`vercel login`) or `VERCEL_TOKEN` in their environment, Node.js 18+, and ask whether they want a custom domain or an auto-generated `*.vercel.app` subdomain. **Never** ask the user to paste tokens into source files or commit secrets to Git.
2. **Check readiness and preview safely (offline):**
   ```bash
   python3 ../../scripts/deploy_vercel.py ./site --doctor
   python3 ../../scripts/deploy_vercel.py ./site --dry-run --prod
   ```
   Ensure static sites have `index.html` at the deploy root to avoid 404s.
3. **Confirm before remote changes:** ask for explicit confirmation before pushing `--prod` or attaching a custom domain.
4. **Deploy:**
   ```bash
   # Auto-generated *.vercel.app subdomain (omit --name and --domain)
   python3 ../../scripts/deploy_vercel.py ./site --prod --write-config

   # Custom domain (+ www) with DNS verification guidance
   python3 ../../scripts/deploy_vercel.py ./site --prod --domain roster.id --with-www

   # Redesign-safe deploy (also enforces --kept snapshot)
   python3 ../../scripts/deploy_vercel.py ./site --prod --kept .slop-before.json
   ```
5. **Return verification details:** share the live URL; if `--domain` was passed, return the exact project-specific `A` / `CNAME` / `TXT` record values from `vercel domains verify` (or Vercel `Settings -> Domains`) and remind the user to keep existing email `MX` records intact.

## References & Assets

- [references/vercel-deploy.md](../../references/vercel-deploy.md) - user preparation checklist, DNS table, and CI continuous-deploy guide.
- [assets/vercel.static.json](../../assets/vercel.static.json) - security-hardened `vercel.json` starter for static websites.
- [assets/github-deploy-vercel.yml](../../assets/github-deploy-vercel.yml) - GitHub Actions workflow template for lint-gated Vercel deploys.
