# Evaluator Calibration Anchors (`eval/anchors/`)

Human-curated few-shot reference anchors for `skills/anti-slop-eval/SKILL.md`.
Uncalibrated LLM judges rationalize mediocre output; anchoring on explicit **FAIL** and **PASS** archetypes keeps scoring strict and reproducible.

## Anchors
- `fail_gen1_neon_slop.md` — Classic Gen-1 AI slop (purple neon gradients, 3 icon cards, fabricated stats). Expected verdict: **FAIL**.
- `fail_gen2_warm_paper_sterile.md` — Gen-2 over-sanitized "anti-slop" (sterile cream/serif/terracotta, 100/100 text lint score, zero brand identity or interactive life). Expected verdict: **FAIL**.
- `pass_grounded_brand.md` — Contract-bound page (`FACTS.md` + `DESIGN.md` + `SPRINT_CONTRACT.md`) with verified interactive state transitions and Agent-Read parity. Expected verdict: **PASS**.
