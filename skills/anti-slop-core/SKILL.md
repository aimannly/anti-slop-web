---
name: anti-slop-core
description: Core 3-tier anti-slop filter, contract workflow (FACTS.md, DESIGN.md, SPRINT_CONTRACT.md), and deterministic Layer 0 gate for any website or UI task.
compatibility: Requires Python 3.11+ (zero external dependencies) and the anti-slop-web scripts/ directory.
---

# anti-slop-core

Use this core skill on every UI, landing page, or copy task. Load specialist skills (`anti-slop-ui`, `anti-slop-copy`, `anti-slop-eval`) only when the task needs them.

## 1. Filter != Style Guide != Factual Truth
- `FACTS.md` is the sole source of truth for numbers, prices, features, certifications, and quotes. Never invent missing proof; omit sections marked `none`. Mark interactive sample/demo blocks explicitly with `data-sample="true"` and a visible sample label.
- `DESIGN.md` holds the binding `:root` tokens, Brand Test, and Dials (`ENERGY`, `RHYTHM`, `MOTION`). If `DESIGN.md` is absent, run `python3 scripts/deal.py --kind <kind> --write-design DESIGN.md` or label the output **draft without direction**.
- `SPRINT_CONTRACT.md` locks the 4 grading weights (*Design Quality, Originality, Craft, Functionality*) before writing code.

## 2. Three-Tier Rules
1. **Hard Gate (blocking):** factual integrity (`--facts`), WCAG 2.2 + APCA contrast (`--check-contrast`), zero placeholders, zero dead controls, code/supply-chain hygiene (`--check-code`), and initial-HTML *Agent Read* parity (`--check-agent-read`).
2. **Purpose-Gate (requires rationale in `DESIGN.md`):** gradients, dark themes, cards, motion, or WebGL. Never ban blindly; reject only when decorative without purpose.
3. **Quality Locks:** `:root` token compliance (`--design`), slop density (<3 tells together), clean semantic HTML, and zero unhosted external font names.

## 3. Verified Reference Archetypes (`examples/v3/`)
Study all three Chromium-verified reference builds (do not anchor only on one vertical):
- `examples/v3/api-provider-kirimhook/`: Dark Software API Provider (interactive sandbox, dark scrollbars, stacked mobile table, ARIA tabs, `<noscript>` fallbacks, OG/Twitter preview).
- `examples/v3/service-bengkelcatat/`: Light Indonesian Service SaaS (split hero with live SPK board, branch pricing calculator, transparent shipped-vs-unbuilt section).
- `examples/v3/tech-meterlab/`: Dark Technical Audio Tool (product-first hero, live loudness target inspector, APCA-verified dark muted tokens).

## 4. Modes & Layer 0 Delivery Gate
- **`during` mode:** build against contracts, then run Layer 0 before handing off:
  ```bash
  python3 scripts/slop_lint.py <target> --design DESIGN.md --facts FACTS.md --check-contrast --check-agent-read --check-code
  ```
- **`after` mode:** run the audit first, present numbered findings with line numbers, and wait for user approval before editing.

## 5. Backend Default (Rust)
- Whenever a web project requires building a **backend** (REST/HTTP API, SSR server, database/auth layer, or static-asset server), default to **Rust** (e.g., `axum` or `actix-web` on `tokio`) for high throughput, compile-time memory safety, and low resource footprint—unless the user explicitly specifies a different backend stack or existing codebase runtime.
- Keep responses fast by enabling compression (`tower-http` gzip/brotli), proper `Cache-Control` headers, and zero unnecessary blocking I/O on async handlers; verify builds with `cargo check` / `cargo test` before hand-off.

## 6. Backend & State Integrity Checklist (Anti-Theater)
When building a full-stack app (not just a static mockup), guard against the most common AI-agent backend/state bugs before hand-off:
- **Unique Transaction IDs for Mutations:** Never mutate records by a non-unique business key (e.g., `POST /api/loans/:book_code/return`). Always key mutations by a unique primary key (`id`) so concurrent users sharing the same item/SKU never collide.
- **Atomic Stock, Quota & Concurrency Guards:** Validate inventory/quota (`available_copies > 0`, `active_count < limit`) inside an atomic transaction or lock together with the `INSERT`/`UPDATE`, and reject exhausted resources with `HTTP 409 Conflict`. Verify with a concurrent barrier race test.
- **No Hardcoded State or Single-User Identity:** Bind status labels (`days_overdue`, fines, stock counts) and active user views (`?user=` / account switcher) directly to live database fields—never hardcode strings like `"3 days late"` or lock the UI to a single demo ID.
- **Orthogonal State Transitions:** Keep historical flags independent (e.g., returning an item must not overwrite whether it was previously renewed).
- **Clear Role Separation:** Separate end-user views from admin/staff views so private records (IDs, other users' data) are never exposed on the public/user page.
