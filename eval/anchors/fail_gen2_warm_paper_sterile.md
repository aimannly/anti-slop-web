# FAIL Anchor B — Gen-2 Sterile Warm-Paper ("Over-Sanitized Anti-Slop")

- **Expected Verdict:** `FAIL` (even if static text linter reports `100/100`)
- **Typical Scores:** Design Quality `5/10`, Originality `3/10`, Craft `7/10`, Functionality `5/10`
- **Observed Defects:**
  - Defaults to cream/warm-paper background (`#f5f2ea`), serif heading + sans body, and terracotta/moss accent without a `DESIGN.md` requesting it.
  - Stripped every visual risk until the page became a bare 1-heading, 1-paragraph, 1-button, 1-static-table skeleton.
  - Fails the **Brand Test**: hiding the navbar makes the first viewport indistinguishable across 10 different businesses.
  - Zero real interactive state changes in Before/During/After browser test.
- **Evaluator Rule:** Passing text lint is only the floor (`Layer 0`). Reject sterile, directionless pages under `Originality` and `Design Quality` and require a real `DESIGN.md` + dealt hero/moments.
