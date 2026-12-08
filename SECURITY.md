# Security Policy

## Architecture note

`anti-slop-web` runs **100% offline** using Python's standard library only. It performs read-only analysis of local HTML/CSS/JS/component files, except when `--before <path>` explicitly writes a JSON snapshot file requested by the user. Linting and contrast auditing make no network calls, execute no JavaScript, and send no telemetry. Only live `scripts/deploy_vercel.py` runs (without `--doctor` or `--dry-run`) invoke the Vercel CLI; `VERCEL_TOKEN` is read from the environment and never logged or written to disk.

## Supported versions

| Version | Supported |
|---|---|
| `2.3.x` | Yes |
| `2.0.x` - `2.2.x` | Security fixes only (upgrade to `2.3.x`) |
| `< 2.0.0` | No |

## Reporting a vulnerability

If you discover a security issue (for example, catastrophic regex backtracking / ReDoS on untrusted HTML/CSS, path traversal in config/snapshot loading, or command injection in `action.yml` / workflows):

1. **Do not** open a public GitHub issue with exploit details.
2. Open a private report using **GitHub Security Advisories** (`Security` -> `Advisories` -> `Report a vulnerability` on this repository).
3. Include the affected file, Python version, minimal reproduction sample, and potential impact.

Maintainers aim to acknowledge private reports within 3 business days and publish a fix as soon as verified.
