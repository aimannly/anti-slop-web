#!/usr/bin/env python3
"""deploy_vercel.py - Zero-dependency Vercel deploy helper gated by slop_lint.

Runs anti-slop quality checks first, auto-detects the web framework and output
directory, auto-generates a clean kebab-case Vercel project slug when the user
omits --name / --domain, scaffolds a safe vercel.json for static sites if asked,
deploys via the Vercel CLI (or npx --yes vercel), and optionally binds + verifies
a custom domain.

Zero third-party Python packages (Python 3.11+ stdlib only). Never prints or
writes VERCEL_TOKEN to disk.

Examples:
    # Check local readiness (node, vercel CLI, auth, framework, auto slug)
    python3 scripts/deploy_vercel.py ./site --doctor

    # Preview exact deployment plan without touching Vercel (offline-safe)
    python3 scripts/deploy_vercel.py ./site --dry-run --prod

    # Auto-deploy with AI/auto-generated *.vercel.app subdomain
    python3 scripts/deploy_vercel.py ./site --prod

    # Auto-deploy and attach a custom domain (+ DNS verification instructions)
    python3 scripts/deploy_vercel.py ./site --prod --domain roster.id --with-www

    # Redesign-safe deploy (also verifies --kept wiring snapshot)
    python3 scripts/deploy_vercel.py ./site --prod --kept .slop-before.json

Exit codes: 0 = success, 1 = quality gate or deploy failure, 2 = usage/preflight error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

VERSION = "3.0.1"
HERE = Path(__file__).resolve().parent
SLOP_LINT = HERE / "slop_lint.py"

DEFAULT_STATIC_VERCEL_JSON = {
    "$schema": "https://openapi.vercel.sh/vercel.json",
    "cleanUrls": True,
    "trailingSlash": False,
    "headers": [
        {
            "source": "/(.*)",
            "headers": [
                {"key": "X-Content-Type-Options", "value": "nosniff"},
                {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
                {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                {
                    "key": "Permissions-Policy",
                    "value": "camera=(), microphone=(), geolocation=()",
                },
            ],
        },
        {
            "source": "/(.*)\\.(svg|png|jpg|jpeg|webp|woff2)",
            "headers": [
                {
                    "key": "Cache-Control",
                    "value": "public, max-age=31536000, immutable",
                }
            ],
        },
    ],
}

DOMAIN_RE = re.compile(
    r"^(?=.{3,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$"
)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)
H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S | re.I)
TAG_RE = re.compile(r"<[^>]+>")
GENERIC_NAMES = {
    "",
    "site",
    "web",
    "website",
    "app",
    "dist",
    "build",
    "out",
    "public",
    "src",
    "frontend",
    "project",
    "source",
    "html",
    "home",
    "index",
    "document",
    "untitled",
    "react-app",
    "vite-react",
    "next-app",
}
SENSITIVE_FILENAMES = {
    ".env",
    ".env.local",
    ".env.production",
    "id_rsa",
    "id_ed25519",
    "credentials.json",
    "service-account.json",
}


def slugify_project_name(raw: str, max_len: int = 48) -> str:
    """Normalize a raw title/domain/folder name into a valid Vercel project slug."""
    cleaned = raw.strip().lower()
    # Keep first segment before editorial separators ("Roster - staff scheduling" -> "Roster")
    cleaned = re.split(r"\s[-|–—·:]\s", cleaned, maxsplit=1)[0]
    cleaned = re.sub(r"[^a-z0-9]+", "-", cleaned)
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-")
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len].rstrip("-")
    if not cleaned:
        return "web-project"
    if cleaned[0].isdigit():
        cleaned = f"site-{cleaned}"[:max_len].rstrip("-")
    return cleaned


def validate_domain(domain: str) -> str:
    """Normalize and validate a hostname (no scheme, path, or port)."""
    d = domain.strip().lower()
    d = re.sub(r"^https?://", "", d)
    d = d.rstrip("/")
    if "/" in d or ":" in d or " " in d or not DOMAIN_RE.match(d):
        raise ValueError(
            f"invalid domain '{domain}' (expected bare hostname like example.com or app.example.com)"
        )
    return d


def is_apex_domain(domain: str) -> bool:
    """Heuristic check: 2 labels (example.com) or common 2-level ccTLD (example.co.id)."""
    parts = domain.lower().split(".")
    if len(parts) <= 2:
        return True
    second_level = {
        "co.id",
        "or.id",
        "ac.id",
        "go.id",
        "web.id",
        "my.id",
        "biz.id",
        "co.uk",
        "org.uk",
        "com.au",
        "com.sg",
        "com.my",
        "co.jp",
    }
    if len(parts) == 3 and ".".join(parts[-2:]) in second_level:
        return True
    return False


def detect_framework(project_dir: Path) -> dict:
    """Detect frontend framework, package name, and recommended lint/deploy paths."""
    pkg_path = project_dir / "package.json"
    pkg: dict = {}
    if pkg_path.is_file():
        try:
            pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            pkg = {}

    deps: dict = {}
    if isinstance(pkg, dict):
        deps.update(pkg.get("dependencies") or {})
        deps.update(pkg.get("devDependencies") or {})

    framework = "static"
    build_out: str | None = None
    if "next" in deps:
        framework = "nextjs"
        build_out = "out" if (project_dir / "out").is_dir() else None
    elif "astro" in deps:
        framework = "astro"
        build_out = "dist" if (project_dir / "dist").is_dir() else None
    elif "@sveltejs/kit" in deps:
        framework = "sveltekit"
        build_out = "build" if (project_dir / "build").is_dir() else None
    elif "nuxt" in deps:
        framework = "nuxtjs"
        build_out = ".output/public" if (project_dir / ".output/public").is_dir() else None
    elif "vite" in deps:
        framework = "vite"
        build_out = "dist" if (project_dir / "dist").is_dir() else None
    elif "react-scripts" in deps:
        framework = "create-react-app"
        build_out = "build" if (project_dir / "build").is_dir() else None

    has_index = (project_dir / "index.html").is_file()
    html_files = sorted(p.name for p in project_dir.glob("*.html"))
    lint_target = project_dir / build_out if build_out else project_dir

    return {
        "framework": framework,
        "package_name": str(pkg.get("name", "")).strip() if isinstance(pkg, dict) else "",
        "has_package_json": pkg_path.is_file(),
        "has_vercel_json": (project_dir / "vercel.json").is_file(),
        "has_vercel_link": (project_dir / ".vercel" / "project.json").is_file(),
        "has_index_html": has_index,
        "root_html_files": html_files[:10],
        "lint_target": str(lint_target),
    }


def infer_project_slug(
    project_dir: Path,
    meta: dict,
    explicit_name: str | None = None,
    domain: str | None = None,
) -> tuple[str, str]:
    """Infer a clean Vercel project slug and return (slug, source_reason)."""
    if explicit_name and explicit_name.strip():
        return slugify_project_name(explicit_name), "explicit --name"

    if domain:
        stem = domain.lower()
        if stem.startswith("www."):
            stem = stem[4:]
        first = stem.split(".")[0]
        return slugify_project_name(first), f"derived from --domain ({domain})"

    # 1. Existing .vercel/project.json
    linked = project_dir / ".vercel" / "project.json"
    if linked.is_file():
        try:
            pdata = json.loads(linked.read_text(encoding="utf-8"))
            if isinstance(pdata, dict) and pdata.get("projectName"):
                return slugify_project_name(str(pdata["projectName"])), ".vercel/project.json"
        except (OSError, json.JSONDecodeError):
            pass

    # 2. package.json name
    pkg_name = meta.get("package_name", "")
    if pkg_name:
        pkg_clean = pkg_name.split("/")[-1]  # strip @scope/
        slug = slugify_project_name(pkg_clean)
        if slug not in GENERIC_NAMES:
            return slug, "package.json name"

    # 3. index.html (or first root *.html) <title> or <h1>
    html_candidates: list[Path] = []
    if (project_dir / "index.html").is_file():
        html_candidates.append(project_dir / "index.html")
    else:
        html_candidates.extend(sorted(project_dir.glob("*.html"))[:1])

    for hp in html_candidates:
        try:
            raw = hp.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        m_title = TITLE_RE.search(raw)
        if m_title:
            txt = re.sub(r"\s+", " ", TAG_RE.sub("", m_title.group(1))).strip()
            slug = slugify_project_name(txt)
            if slug not in GENERIC_NAMES:
                return slug, f"{hp.name} <title>"
        m_h1 = H1_RE.search(raw)
        if m_h1:
            txt = re.sub(r"\s+", " ", TAG_RE.sub("", m_h1.group(1))).strip()
            words = txt.split()[:3]
            slug = slugify_project_name(" ".join(words))
            if slug not in GENERIC_NAMES:
                return slug, f"{hp.name} <h1>"

    # 4. Directory basename fallback
    dir_slug = slugify_project_name(project_dir.resolve().name)
    if dir_slug not in GENERIC_NAMES:
        return dir_slug, "directory name"
    return "anti-slop-site", "default fallback"


def find_sensitive_files(project_dir: Path) -> list[str]:
    """Warn if accidental secret files sit in the root of a static deploy directory."""
    found: list[str] = []
    for name in sorted(SENSITIVE_FILENAMES):
        if (project_dir / name).is_file():
            found.append(name)
    for p in sorted(project_dir.glob("*.pem")) + sorted(project_dir.glob("*.key")):
        found.append(p.name)
    return found


def detect_vercel_cli() -> dict:
    """Check whether vercel CLI or npx/node are installed (no network calls)."""
    vercel_bin = shutil.which("vercel")
    npx_bin = shutil.which("npx")
    node_bin = shutil.which("node")
    has_token = bool(os.environ.get("VERCEL_TOKEN", "").strip())
    has_org = bool(os.environ.get("VERCEL_ORG_ID", "").strip())
    has_proj = bool(os.environ.get("VERCEL_PROJECT_ID", "").strip())

    # Check common local auth.json paths created by `vercel login`
    auth_candidates = [
        Path.home() / ".local" / "share" / "com.vercel.cli" / "auth.json",
        Path.home() / "Library" / "Application Support" / "com.vercel.cli" / "auth.json",
        Path.home() / ".vercel" / "auth.json",
    ]
    has_local_auth = any(p.is_file() for p in auth_candidates)

    cmd_prefix: list[str] | None = None
    if vercel_bin:
        cmd_prefix = [vercel_bin]
    elif npx_bin:
        cmd_prefix = [npx_bin, "--yes", "vercel"]

    return {
        "vercel_bin": vercel_bin,
        "npx_bin": npx_bin,
        "node_bin": node_bin,
        "cmd_prefix": cmd_prefix,
        "has_token_env": has_token,
        "has_org_env": has_org,
        "has_project_env": has_proj,
        "has_local_login": has_local_auth,
        "auth_ready": has_token or has_local_auth,
    }


def build_dns_instructions(domain: str, with_www: bool = False) -> list[dict]:
    """Return accurate 2026 Vercel DNS guidance (referencing project-specific verify output)."""
    records: list[dict] = []
    apex = is_apex_domain(domain)
    if apex:
        records.append(
            {
                "host": domain,
                "type": "A",
                "name": "@",
                "value": "<A-record IP shown by `vercel domains verify` / Settings -> Domains>",
                "note": "Apex domains require an A record (keep existing MX records for email intact).",
            }
        )
        if with_www and not domain.startswith("www."):
            records.append(
                {
                    "host": f"www.{domain}",
                    "type": "CNAME",
                    "name": "www",
                    "value": "<CNAME target shown by `vercel domains verify` / Settings -> Domains>",
                    "note": "Optional: redirect apex <-> www in Vercel Settings -> Domains.",
                }
            )
    else:
        prefix = domain.split(".")[0]
        records.append(
            {
                "host": domain,
                "type": "CNAME",
                "name": prefix,
                "value": "<CNAME target shown by `vercel domains verify` / Settings -> Domains>",
                "note": "Enter only the subdomain prefix in your DNS provider's Name field.",
            }
        )
    return records


def build_command_plan(
    *,
    cmd_prefix: list[str],
    project_slug: str,
    prod: bool,
    domain: str | None,
    with_www: bool,
    scope: str | None,
    use_token_flag: bool,
) -> list[list[str]]:
    """Build exact argv command sequence (redacted token placeholder when printed)."""
    common: list[str] = []
    if scope:
        common.extend(["--scope", scope])
    if use_token_flag:
        common.extend(["--token", "$VERCEL_TOKEN"])

    plan: list[list[str]] = [
        [*cmd_prefix, "link", "--yes", "--project", project_slug, *common],
    ]
    deploy_cmd = [*cmd_prefix, "deploy", "--yes"]
    if prod:
        deploy_cmd.append("--prod")
    deploy_cmd.extend(common)
    plan.append(deploy_cmd)

    if domain:
        targets = [domain]
        if with_www and is_apex_domain(domain) and not domain.startswith("www."):
            targets.append(f"www.{domain}")
        for d in targets:
            plan.append([*cmd_prefix, "domains", "add", d, project_slug, *common])
            plan.append([*cmd_prefix, "domains", "verify", d, "--project", project_slug, *common])
    return plan


def _materialize_token(cmd: list[str]) -> list[str]:
    token = os.environ.get("VERCEL_TOKEN", "").strip()
    return [token if part == "$VERCEL_TOKEN" else part for part in cmd]


def run_quality_gate(
    lint_target: Path,
    min_score: float,
    check_contrast: bool,
    kept_snapshot: str | None,
    allow_drop: list[str],
) -> tuple[bool, dict | None, str]:
    """Run bundled slop_lint.py in JSON mode before deploying."""
    if not SLOP_LINT.is_file():
        return False, None, f"missing linter script: {SLOP_LINT}"
    cmd = [
        sys.executable,
        str(SLOP_LINT),
        str(lint_target),
        "--min-score",
        str(min_score),
        "--json",
    ]
    if check_contrast:
        cmd.append("--check-contrast")
    if kept_snapshot:
        cmd.extend(["--kept", kept_snapshot])
    for pat in allow_drop:
        cmd.extend(["--allow-drop", pat])

    proc = subprocess.run(cmd, capture_output=True, text=True)
    parsed: dict | None = None
    if proc.stdout.strip():
        try:
            parsed = json.loads(proc.stdout)
        except json.JSONDecodeError:
            parsed = None
    if proc.returncode == 0:
        return True, parsed, ""
    err = proc.stderr.strip() or (
        "; ".join(parsed.get("reasons", [])) if isinstance(parsed, dict) else "lint failed"
    )
    return False, parsed, err


def extract_deploy_url(output: str) -> str | None:
    urls = re.findall(r"https://[a-z0-9.-]+\.vercel\.app\b", output, re.I)
    return urls[-1] if urls else None


def render_human(report: dict) -> str:
    lines = [
        f"anti-slop-web deploy_vercel {VERSION}",
        "",
        f"Project dir:   {report['project_dir']}",
        f"Framework:     {report['framework']['framework']}",
        f"Project slug:  {report['project_slug']}  ({report['slug_source']})",
        f"Target mode:   {'production' if report['prod'] else 'preview'}",
        f"Default URL:   https://{report['project_slug']}.vercel.app"
        + ("" if report["prod"] else "  (preview URL assigned by Vercel)"),
    ]
    if report["domain"]:
        lines.append(f"Custom domain: {report['domain']}" + (" (+ www)" if report["with_www"] else ""))
    else:
        lines.append("Custom domain: (auto Vercel subdomain)")

    env = report["environment"]
    cli_lbl = "vercel" if env["vercel_bin"] else ("npx vercel" if env["npx_bin"] else "MISSING (install Node.js + vercel)")
    auth_lbl = (
        "VERCEL_TOKEN env"
        if env["has_token_env"]
        else ("local `vercel login`" if env["has_local_login"] else "NOT LOGGED IN")
    )
    lines.append(f"CLI / Auth:    {cli_lbl} · {auth_lbl}")

    if report.get("wrote_vercel_json"):
        lines.append("Scaffolded:    vercel.json (cleanUrls + security headers)")

    if report.get("sensitive_files"):
        lines.append(
            "WARNING:       sensitive files detected in deploy root: "
            + ", ".join(report["sensitive_files"])
            + " (add them to .vercelignore!)"
        )

    if report.get("single_html_warning"):
        lines.append(f"NOTE:          {report['single_html_warning']}")

    gate = report.get("quality_gate")
    if gate is not None:
        if gate.get("skipped"):
            lines.append("Quality gate:  SKIPPED (--skip-lint)")
        else:
            st = "PASS" if gate["passed"] else "FAIL"
            sc = gate.get("score")
            gr = gate.get("grade", "")
            lines.append(
                f"Quality gate:  {st}"
                + (f" ({sc}/100 {gr})" if sc is not None else "")
                + (f" - {gate['error']}" if gate.get("error") and not gate["passed"] else "")
            )

    if report.get("plan"):
        lines.extend(["", "Command plan:"])
        for step in report["plan"]:
            lines.append("  $ " + " ".join(step))

    if report.get("dns_instructions"):
        lines.extend(["", "DNS records to configure at your registrar (run verify for exact project values):"])
        for rec in report["dns_instructions"]:
            lines.append(f"  {rec['type']:<6} Name: {rec['name']:<6} Value: {rec['value']}")
            lines.append(f"         ({rec['note']})")

    if report.get("live_url"):
        lines.extend(["", f"Live URL:      {report['live_url']}"])

    if report.get("checklist"):
        lines.extend(["", "User preparation needed before live deploy:"])
        for item in report["checklist"]:
            lines.append(f"  - {item}")

    lines.append("-" * 68)
    lines.append(f"STATUS: {report['status'].upper()}  ({report['message']})")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            try:
                _s.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(
        prog="deploy_vercel",
        description="Lint-gated Vercel deployment helper with auto subdomain or custom domain support.",
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Website directory (or single .html file) to deploy (default: .)",
    )
    parser.add_argument("--name", help="Explicit Vercel project slug (auto-inferred if omitted)")
    parser.add_argument("--domain", help="Optional custom domain to attach (e.g. roster.id or app.roster.id)")
    parser.add_argument(
        "--with-www",
        action="store_true",
        help="When --domain is an apex domain, also attach www.<domain>",
    )
    parser.add_argument("--prod", action="store_true", help="Deploy to production (default: preview)")
    parser.add_argument("--scope", help="Optional Vercel team/org slug")
    parser.add_argument(
        "--write-config",
        action="store_true",
        help="Write a default security-hardened vercel.json for static sites if missing",
    )
    parser.add_argument("--min-score", type=float, default=85.0, help="Minimum slop_lint score (default: 85)")
    parser.add_argument(
        "--no-contrast",
        action="store_true",
        help="Disable --check-contrast during pre-deploy quality gate",
    )
    parser.add_argument("--kept", metavar="SNAPSHOT", help="Verify a --before snapshot before deploying")
    parser.add_argument(
        "--allow-drop",
        action="append",
        default=[],
        metavar="PATTERN",
        help="Passed through to slop_lint --allow-drop when using --kept",
    )
    parser.add_argument("--skip-lint", action="store_true", help="Skip pre-deploy slop_lint quality gate")
    parser.add_argument("--doctor", action="store_true", help="Inspect environment readiness and exit")
    parser.add_argument("--dry-run", action="store_true", help="Run gate & print exact command plan without deploying")
    parser.add_argument("--json", action="store_true", help="Machine-readable JSON output")
    parser.add_argument("--version", action="version", version=f"deploy_vercel {VERSION}")
    args = parser.parse_args(argv)

    target = Path(args.directory).resolve()
    if not target.exists():
        print(f"deploy_vercel: not found: {args.directory}", file=sys.stderr)
        return 2
    if target.is_file():
        print(
            "deploy_vercel: pass a directory containing index.html (not a single file)",
            file=sys.stderr,
        )
        return 2

    domain: str | None = None
    if args.domain:
        try:
            domain = validate_domain(args.domain)
        except ValueError as exc:
            print(f"deploy_vercel: {exc}", file=sys.stderr)
            return 2

    meta = detect_framework(target)
    slug, slug_source = infer_project_slug(target, meta, explicit_name=args.name, domain=domain)
    env = detect_vercel_cli()
    sensitive = find_sensitive_files(target)

    single_html_warning = None
    if meta["framework"] == "static" and not meta["has_index_html"]:
        if meta["root_html_files"]:
            single_html_warning = (
                f"No index.html in root (found {', '.join(meta['root_html_files'][:3])}). "
                "Rename or copy the entry file to index.html so '/' resolves without 404."
            )
        else:
            single_html_warning = "No index.html or package.json found in target directory."

    checklist: list[str] = []
    if not env["cmd_prefix"]:
        checklist.append("Install Node.js (18+) and Vercel CLI: `npm i -g vercel` (or ensure `npx` is on PATH).")
    if not env["auth_ready"]:
        checklist.append("Authenticate once via `vercel login` OR export `VERCEL_TOKEN=<token>` from https://vercel.com/account/tokens.")
    if domain:
        checklist.append(f"Keep DNS registrar access ready for `{domain}` to add the A/CNAME record shown after verification.")
    if sensitive:
        checklist.append(f"Add sensitive file(s) ({', '.join(sensitive)}) to `.vercelignore` before deploying.")
    if single_html_warning:
        checklist.append(single_html_warning)

    wrote_config = False
    if args.write_config and meta["framework"] == "static" and not meta["has_vercel_json"]:
        if not args.dry_run and not args.doctor:
            (target / "vercel.json").write_text(
                json.dumps(DEFAULT_STATIC_VERCEL_JSON, indent=2) + "\n",
                encoding="utf-8",
            )
            wrote_config = True

    cmd_prefix = env["cmd_prefix"] or ["npx", "--yes", "vercel"]
    plan = build_command_plan(
        cmd_prefix=cmd_prefix,
        project_slug=slug,
        prod=args.prod,
        domain=domain,
        with_www=args.with_www,
        scope=args.scope,
        use_token_flag=env["has_token_env"],
    )
    dns_info = build_dns_instructions(domain, with_www=args.with_www) if domain else []

    report: dict = {
        "tool": "deploy_vercel",
        "version": VERSION,
        "mode": "doctor" if args.doctor else ("dry-run" if args.dry_run else "deploy"),
        "project_dir": str(target),
        "framework": meta,
        "project_slug": slug,
        "slug_source": slug_source,
        "prod": bool(args.prod),
        "domain": domain,
        "with_www": bool(args.with_www),
        "environment": {k: v for k, v in env.items() if k != "cmd_prefix"},
        "sensitive_files": sensitive,
        "single_html_warning": single_html_warning,
        "wrote_vercel_json": wrote_config,
        "plan": plan,
        "dns_instructions": dns_info,
        "checklist": checklist,
        "quality_gate": None,
        "live_url": None,
        "status": "ready",
        "message": "",
    }

    if args.doctor:
        ready = bool(env["cmd_prefix"] and env["auth_ready"] and not single_html_warning)
        report["status"] = "ready" if ready else "needs_setup"
        report["message"] = "environment ready for deploy" if ready else "complete checklist items before deploying"
        print(json.dumps(report, indent=2) if args.json else render_human(report))
        return 0

    # Quality gate
    if args.skip_lint:
        report["quality_gate"] = {"skipped": True, "passed": True}
    else:
        ok, lint_data, err = run_quality_gate(
            Path(meta["lint_target"]),
            args.min_score,
            not args.no_contrast,
            args.kept,
            args.allow_drop,
        )
        report["quality_gate"] = {
            "skipped": False,
            "passed": ok,
            "score": lint_data.get("score") if isinstance(lint_data, dict) else None,
            "grade": lint_data.get("grade") if isinstance(lint_data, dict) else None,
            "findings": len(lint_data.get("findings", [])) if isinstance(lint_data, dict) else None,
            "error": err,
        }
        if not ok:
            report["status"] = "blocked"
            report["message"] = f"pre-deploy anti-slop gate failed: {err}"
            print(json.dumps(report, indent=2) if args.json else render_human(report))
            return 1

    if args.dry_run:
        report["status"] = "dry_run_ok"
        report["message"] = "quality gate passed; command plan generated (no remote changes made)"
        print(json.dumps(report, indent=2) if args.json else render_human(report))
        return 0

    # Live deploy preflight enforcement
    if not env["cmd_prefix"]:
        report["status"] = "error"
        report["message"] = "Vercel CLI / npx not found on PATH"
        print(json.dumps(report, indent=2) if args.json else render_human(report))
        return 2
    if not env["auth_ready"]:
        report["status"] = "error"
        report["message"] = "not authenticated (run `vercel login` or export VERCEL_TOKEN)"
        print(json.dumps(report, indent=2) if args.json else render_human(report))
        return 2
    if meta["framework"] == "static" and not meta["has_index_html"]:
        report["status"] = "error"
        report["message"] = "missing index.html in static deploy directory"
        print(json.dumps(report, indent=2) if args.json else render_human(report))
        return 2

    # Execute command plan safely (no shell=True, token never echoed)
    step_logs: list[dict] = []
    live_url: str | None = None
    for display_cmd in plan:
        real_cmd = _materialize_token(display_cmd)
        proc = subprocess.run(real_cmd, cwd=target, capture_output=True, text=True)
        combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
        found_url = extract_deploy_url(combined)
        if found_url:
            live_url = found_url
        step_logs.append(
            {
                "command": " ".join(display_cmd),
                "returncode": proc.returncode,
                "stdout": (proc.stdout or "").strip()[-1500:],
                "stderr": (proc.stderr or "").strip()[-1500:],
            }
        )
        # `domains verify` returns non-zero while waiting for registrar DNS propagation - treat as warning
        is_verify = len(display_cmd) >= 3 and "domains" in display_cmd and "verify" in display_cmd
        if proc.returncode != 0 and not is_verify:
            report["steps"] = step_logs
            report["status"] = "failed"
            report["message"] = f"command failed (exit {proc.returncode}): {' '.join(display_cmd[:3])}"
            print(json.dumps(report, indent=2) if args.json else render_human(report))
            return 1

    report["steps"] = step_logs
    report["live_url"] = live_url
    report["status"] = "deployed"
    report["message"] = (
        f"deployed to {live_url}" if live_url else "deployment command completed"
    )
    print(json.dumps(report, indent=2) if args.json else render_human(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
