# PASS Anchor — Contract-Grounded, Alive Brand Page

- **Expected Verdict:** `PASS`
- **Typical Scores:** Design Quality `8/10`, Originality `8/10`, Craft `9/10`, Functionality `9/10`
- **Verified Evidence:**
  - **Layer 0:** 0 findings with `--design DESIGN.md --facts FACTS.md --check-contrast --check-agent-read`; all prices/metrics match `FACTS.md` and JSON-LD 100%; sections marked `none` in `FACTS.md` are cleanly omitted.
  - **Layer 1:** Passes 5 viewports (`1440`..`390`) with 0 console errors, 0 overflow, 0 serious/critical `axe-core` issues, and APCA `|Lc| >= 75` body contrast.
  - **Layer 2:** Passes Brand Test without navbar, uses a deliberate non-slop layout + 1–2 dealt interactive moments whose DOM state visibly mutates across Before/During/After screenshots.
