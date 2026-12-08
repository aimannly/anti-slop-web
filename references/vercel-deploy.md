# Deploying to Vercel (Automated Workflow)

`scripts/deploy_vercel.py` lets an AI agent take a finished, lint-verified website straight from local files to a live HTTPS URL on **Vercel** with zero third-party Python dependencies.

It enforces `slop_lint.py --min-score 85 --check-contrast` (and optional `--kept` redesign snapshots) **before** running any remote Vercel command.

## 1. What the user prepares (one-time checklist)

Ask the user to complete only the missing items below before running a live deploy:

1. **Vercel account** (free Hobby or Pro/Team at https://vercel.com/).
2. **Authentication (pick one):**
   - **Local terminal (recommended):** run `vercel login` once (no token handling in chat).
   - **CI / headless agent:** create a token at https://vercel.com/account/tokens and export it as an environment variable (`export VERCEL_TOKEN=...`). **Never paste tokens into source files, `.env` committed to Git, or `vercel.json`.**
3. **Node.js 18+** installed locally (`vercel` CLI installed via `npm i -g vercel`, or `npx` available on `PATH`).
4. **Domain choice (optional — leave blank for automatic subdomain):**
   - **No custom domain?** The AI automatically derives a clean kebab-case slug from `<title>`, `<h1>`, `package.json`, or the folder name and deploys straight to `https://<auto-slug>.vercel.app`.
   - **Custom domain?** Provide the bare hostname (e.g. `roster.id` or `app.roster.id`) and keep your domain registrar DNS panel open.
5. **Environment variables (dynamic apps only):** If the site calls an API/database, share the required env var *names* so they can be added in Vercel `Settings -> Environment Variables`.

## 2. Step-by-step commands for AI agents

Always run **`--doctor`** or **`--dry-run`** first, and confirm with the user before mutating `--prod` or attaching a custom domain.

```bash
# Step A: Check readiness (offline, safe, never exits 1)
python3 scripts/deploy_vercel.py ./site --doctor

# Step B: Dry-run (runs anti-slop lint + contrast gate, prints exact plan)
python3 scripts/deploy_vercel.py ./site --dry-run --prod

# Step C1: Deploy preview URL (default, safe staging link)
python3 scripts/deploy_vercel.py ./site --write-config

# Step C2: Deploy production with auto-generated *.vercel.app subdomain
python3 scripts/deploy_vercel.py ./site --prod --write-config

# Step C3: Deploy production with explicit slug (https://notabengkel.vercel.app)
python3 scripts/deploy_vercel.py ./site --prod --name notabengkel --write-config

# Step C4: Deploy production + attach custom domain (+ www)
python3 scripts/deploy_vercel.py ./site --prod --domain notabengkel.id --with-www

# Step C5: Redesign-safe deploy (enforces --kept wiring snapshot first)
python3 scripts/deploy_vercel.py ./site --prod --kept .slop-before.json
```

## 3. Custom domain DNS setup (official Vercel flow)

When `--domain` is passed, `deploy_vercel.py` runs:

1. `vercel domains add <domain> <project>`
2. `vercel domains verify <domain> --project <project>`

Vercel issues **project-specific** DNS targets during verification (and inside **Project Settings -> Domains**). Reference: https://vercel.com/docs/domains/set-up-custom-domain

| Domain type | Example | DNS record type | Name field | Value field |
|---|---|---|---|---|
| **Apex / root domain** | `example.com` | `A` | `@` | Project-specific IPv4 shown by `vercel domains verify` / `Settings -> Domains` |
| **Subdomain** | `www.example.com` or `app.example.com` | `CNAME` | `www` or `app` *(prefix only)* | Project-specific hostname shown by `vercel domains verify` / `Settings -> Domains` |
| **Ownership conflict** | Domain used on another Vercel team | `TXT` | `_vercel` | Verification token shown in Vercel dashboard |

> **Important rules:**
> - **Never delete existing `MX` or email `TXT` (SPF/DKIM) records** when connecting your domain — adding an `A` or `CNAME` for web hosting leaves email untouched.
> - **Never place a `CNAME` at the zone apex** unless your DNS provider explicitly flattens it; use an `A` record for `@`.
> - TLS/HTTPS certificates are provisioned automatically once DNS propagates (`vercel certs list` to verify; `dig A example.com +short` / `dig CNAME www.example.com +short` to inspect).
> - Reference troubleshooting doc: https://vercel.com/docs/domains/troubleshooting

## 4. Framework detection & static config

`deploy_vercel.py` automatically inspects `package.json` and root files:

- **Next.js, Astro, SvelteKit, Nuxt, Vite, Create React App:** detected automatically from `dependencies` / `devDependencies`. Lints the built directory (`dist/`, `build/`, `out/`, `.output/public/`) when present, otherwise lints the project root.
- **Static HTML/CSS/JS:** checks that `index.html` exists at the directory root (warns if only `clean-landing.html` exists so `/` does not return 404). Passing `--write-config` creates a security-hardened `vercel.json` (template also stored at [`assets/vercel.static.json`](../assets/vercel.static.json)) with `cleanUrls: true`, security headers, and immutable caching for `.svg`/`.png`/`.webp`/`.woff2`.

## 5. GitHub Actions auto-deploy

For continuous deployment on every push to `main` (gated by `anti-slop-web`), copy [`assets/github-deploy-vercel.yml`](../assets/github-deploy-vercel.yml) into `.github/workflows/deploy-vercel.yml` and add three repository secrets:

- `VERCEL_TOKEN`
- `VERCEL_ORG_ID`
- `VERCEL_PROJECT_ID`

*(Find `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` inside `.vercel/project.json` after running `vercel link` once locally.)*

## 6. Security hygiene

- Add `.env`, `.env.*`, `*.pem`, `*.key`, and `.vercel` to both `.gitignore` and `.vercelignore`. `deploy_vercel.py` warns automatically if secret files sit in the deploy root.
- `deploy_vercel.py` **never** prints `VERCEL_TOKEN` in stdout, stderr, or `--json` output (command logs always show `$VERCEL_TOKEN` placeholder).
- Never pass `--skip-lint` unless the user explicitly asks to bypass the `>= 85` anti-slop gate.
