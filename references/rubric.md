# Review Rubric

The linter scores vocabulary, visual defaults, structure, and WCAG AA contrast. This rubric scores the product and editorial decisions a heuristic cannot see. Ship only when **linter >= 85** (zero critical findings) AND **rubric >= 13/16** (no dimension at 0).

Score each dimension `0`, `1`, or `2`. Be strict with `2`: it means a strong designer or editor would leave it unchanged.

## 1. Specificity (0 / 1 / 2)

- **0** - Copy could be pasted onto any product in the category. Nouns are abstract ("insights", "workflows", "solutions").
- **1** - Some concrete nouns, but the headline and subhead still lean on category language.
- **2** - Every section names a real thing: a role, place, file type, number, or time window. A visitor can describe the product to a colleague after one read.

## 2. Structure (0 / 1 / 2)

- **0** - Template order (hero, three equal cards, metric wall, stranger testimonials, CTA) disconnected from the buyer's questions.
- **1** - Relevant sections, but equal visual weight; at least one exists mainly to fill a template slot.
- **2** - Follows the buyer's questions in order; density alternates deliberately; deleting any section loses necessary information.

## 3. Typography (0 / 1 / 2)

- **0** - Unedited framework default font, unstructured scale (7+ arbitrary font sizes), centred body copy, or no clear hierarchy.
- **1** - Deliberate family and scale (3-6 content sizes), but awkward measure, inconsistent weights, or competing headings.
- **2** - One or two intentional families (plus mono where helpful), clear 3-6 size scale, 60-75 character body measure, restrained tracking on display type.

## 4. Colour and surface (0 / 1 / 2)

- **0** - Default purple/pink gradient, stacked glass cards, coloured glow shadows, or rebound anti-slop clone disconnected from the domain.
- **1** - Restrained palette without a domain rationale, or borderline contrast (`< 4.5:1` on secondary text).
- **2** - One accent on under 10% of the surface, tinted neutrals matched to the product's world, all text >= 4.5:1 AA contrast, hierarchy built with space and rules.

## 5. Imagery and artifacts (0 / 1 / 2)

- **0** - Placeholder photos (`placehold.co`, `picsum`), abstract 3D blobs, fake dashboards, or stock portraits.
- **1** - Real images, but decorative or uncaptioned; no artifact of the actual product output.
- **2** - At least one real artifact (screenshot, real data table, code snippet, output sample), cleanly captioned; every other image earns its place or is absent.

## 6. Proof and trust (0 / 1 / 2)

- **0** - Anonymous logo wall, "trusted by thousands", five-star rows, fake compliance badges, or invented metrics.
- **1** - Real but vague proof: logos without outcomes, metrics without baseline or date.
- **2** - Named customers with concrete outcomes, dated and scoped numbers, links to sources, and an honest statement of limits ("what it won't do").

## 7. Interaction and motion (0 / 1 / 2)

- **0** - Scroll-jacked reveals, decorative entrance animations on body copy, hover bounce everywhere, or motion ignoring user preference.
- **1** - Restrained motion, but inconsistent timing, missing `:focus-visible`, or missing `prefers-reduced-motion`.
- **2** - State-change motion only (120-240ms ease-out), clear `:focus-visible` ring, logical tab order, `@media (prefers-reduced-motion: reduce)` honoured.

## 8. Craft and accessibility (0 / 1 / 2)

- **0** - Dead links (`href="#"`), broken `#id` anchors, missing `alt`, duplicate/missing `<h1>`, or layout breaks under 400px.
- **1** - Mostly functional, but hidden mobile navigation with no fallback, small tap targets (`< 44px`), or unlabelled inputs.
- **2** - Semantic landmarks (`<header>`, `<main>`, `<footer>`), labelled form controls, descriptive `alt` text, usable mobile nav at 360px, clean at 360/768/1440, zero console errors.

## Score bands

| Total | Verdict |
|---|---|
| **13-16** (no `0`s) | **Ship** |
| **10-12** (or any `0`) | **Revise** the lowest two dimensions and re-score |
| **7-9** | **Rework** the spine and copy deck before touching CSS |
| **0-6** | **Rebuild** from the six-line brief |

## Quick triage worksheet

Copy this block into PR descriptions or audit replies:

```text
Specificity:    _/2   note:
Structure:      _/2   note:
Typography:     _/2   note:
Colour/Surface: _/2   note:
Artifacts:      _/2   note:
Proof/Trust:    _/2   note:
Motion/Focus:   _/2   note:
Craft/A11y:     _/2   note:
---------------------------
Total:         __/16  | Linter: __/100 (critical: _) | Contrast fails: _
```

## Review protocol

1. Open at `1440px` with a cold eye. Write down what the page sells and for whom before scrolling. If you cannot, dimension 1 fails.
2. Squint. Note the first, second, and third element your eye hits. That is the real hierarchy.
3. Read only the headings (`<h1>`-`<h3>`). They must form a coherent outline with no filler or skipped levels.
4. Open at `360px`. Confirm mobile navigation is reachable, tap targets are >= 44px, and tables/artifacts stay readable without breaking the viewport.
5. Tab through the entire page with a keyboard. Every interactive element must show visible focus in reading order.
6. Toggle "Reduce motion" in OS/DevTools. Nothing essential should break or stay invisible.
7. Run `python3 scripts/slop_lint.py . --min-score 85 --check-contrast` and verify zero critical findings.

## Sign-off

- [ ] `slop_lint.py` >= 85/100, zero critical findings
- [ ] `token_contrast.py` zero WCAG AA failures
- [ ] Rubric >= 13/16, no dimension at 0
- [ ] Three references declared (one per job); no surface copied
- [ ] Copy deck matches the built page (consistent EN or ID register)
- [ ] All links, internal `#id` anchors, images, and form actions resolve
- [ ] Verified at 360px, 768px, and 1440px with usable mobile navigation
- [ ] Keyboard `:focus-visible` and `prefers-reduced-motion` checks pass
