---
name: anti-slop-eval
description: Independent Evaluator role for calibrated visual, keyboard, overflow, No-JS, and functional UI grading using Sprint Contracts, Fail Anchors, and 3-round Stop Hook discipline.
compatibility: Requires isolated evaluation context, contracts/SPRINT_CONTRACT.template.md, eval/anchors/, and scripts/browser_gate.py (optional Chromium/Playwright for Layer 1-2).
---

# anti-slop-eval

Run this skill in an **isolated context window** separate from the Generator to eliminate self-evaluation bias.

## 1. Pre-Coding Calibration
- Review and lock `SPRINT_CONTRACT.md` weights (*Design Quality 30%, Originality 25%, Craft 25%, Functionality 20%*; floor `7/10` per dimension) **before** Generator writes code.
- Load `eval/anchors/` (both Gen-1 neon-slop and Gen-2 sterile warm-paper Fail Anchors) so mediocre "safe" output is rejected, not rationalized.

## 2. Fail-Fast Strict Verification Protocol
1. **Layer 0 (0 Vision tokens):** Run `slop_lint.py --design DESIGN.md --facts FACTS.md --check-contrast --check-agent-read --check-code` and `token_contrast.py`. Must pass `>=85` (target `100`) with `0` AA failures.
2. **Layer 1 (Browser Deterministik: `scripts/browser_gate.py`):**
   - **Full-page viewports:** Audit `320`, `360`, `390`, `768`, `1024`, `1440`, and `1920 px` including footer; require `0` horizontal page overflow and `0` severe console errors.
   - **Smallest-text live contrast:** Measure live `getComputedStyle` WCAG 2.2 and APCA (`|Lc| >= 75` body, `>= 60` bold/accent) on smallest labels (`th`, captions, `.resp-box`, footer).
   - **Keyboard & ARIA:** Press `Tab` across nav links (`>=44px`), sandbox tabs (`role="tab"`, `aria-selected`, `ArrowLeft`/`ArrowRight`), scrollable `<pre tabindex="0">`, and calculator/form controls; verify `:focus-visible` outlines.
   - **Stress & Fallbacks:** Test `200%` zoom, long unwrapped JSON, long localized copy, `prefers-reduced-motion: reduce`, and JavaScript disabled (`<noscript>` fallbacks visible and tab bars still scrollable). Verify Network tab has `0` failed font requests.
3. **Layer 2 (Vision Judge & Swap Test: max 3 rounds):**
   - Inspect temporal **Before / During / After** interaction screenshots (`animations: 'disabled'`) proving real DOM mutation.
   - Run an honest **Swap Test**: if brand name and logo are replaced, does the page still feel specific to this product, or generic enough for any competitor?
   - On `FAIL`, emit a structured text handoff artifact and **evict old screenshots** before the next round. After **3 failed rounds**, trigger a full composition reset or escalate to human review.

## 3. Real User Critique & Non-Regression Fix Protocol
When a human reviewer critiques a rendered page (e.g., clipped mobile layout, cramped header, overlapping sticky bar, low contrast), execute this exact 5-step loop—never apply blind patches:

1. **Reproduce & Pinpoint:** Map the critique to exact CSS selectors and live DOM bounding boxes (`left`, `right`, `scrollWidth`, `height`) at the reported viewport before editing.
2. **Scoped Selector Patching Only:** Edit the exact CSS selector or HTML component block directly. Never use blind first-match string replacement (`str.replace(..., 1)`) that can silently mutate an unrelated rule.
3. **Hard Geometry & Wiring Gate:** Re-run `scripts/browser_gate.py` (enforcing `0` horizontal overflow, `>= 4px` mobile edge gutters, `0` clipped tables/containers, non-bloated mobile sticky headers, `0` console errors, `0` WCAG/APCA contrast failures) and `scripts/slop_lint.py --kept`.
4. **Mandatory Pixel Self-Audit Before Hand-Off:** Inspect the newly rendered desktop and mobile PNG screenshots yourself *before* showing them to the user. If any edge clip, overlap, or visual regression remains, fix and re-render first—never deliver a screenshot with a known visible defect.
5. **Point-by-Point Critique Resolution:** Report each user critique item alongside its verified before/after DOM measurement and visual result.
