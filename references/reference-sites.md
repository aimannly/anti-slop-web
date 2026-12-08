# Reference Sites (Illustrative Case Studies)

A directional reference board for the concrete design decisions a page has to make: structure, typography, color, and proof.

> **Important caveat on freshness:** Live websites redesign frequently. Treat the notes below as **directional structural case studies**, *not* live DOM specifications. Whenever you need exact current font sizes, color tokens, or computed styles, inspect the live page in browser DevTools (or extract them into `DESIGN.md` with [assets/design-md-template.md](../assets/design-md-template.md)).

**Rule for using this file:** pick at most three references, one per job (structure, typography, proof). Log the three decisions before writing code. Copy the **decision**, never the surface.

These sites are not exempt from criticism. Several would trigger copy warnings on their own marketing headlines; borrow how Stripe proves things, not its buzzwords.

Looking for live galleries, `getdesign.md`, public design systems, or font foundries to browse directly? See [inspiration-sources.md](inspiration-sources.md).

## Contents

1. [Recurring structural patterns](#recurring-structural-patterns)
2. [Product-led SaaS](#product-led-saas)
3. [Editorial and personal](#editorial-and-personal)
4. [Public and utility](#public-and-utility)
5. [Website builders](#website-builders-what-their-house-style-teaches)
6. [Reference recipes](#reference-recipes)
7. [Template audit](#template-audit)
8. [The test that matters](#the-test-that-matters)

## Recurring structural patterns

| Dimension | Common pattern across mature references |
|---|---|
| Body text | Typically 16-19px on light or dark high-contrast surfaces |
| Display scale | Large contrast ratio on marketing pages; tighter scale on editorial/personal sites |
| Display line-height & tracking | Tight leading (~1.0-1.15) and negative tracking on large display headings; normal tracking below 24px |
| Distinct sizes | 3-6 content sizes carry the page; secondary UI labels stay compact |
| Surface radius | Small radii (2-8px) by default; up to ~12px for cards; pills reserved for small controls |
| Palette | Near-white or near-black base with one primary accent |
| Gradients | Confined to product renders or focal tiles rather than full-page background washes |
| Navigation | Literal product names (2-8 primary labels), avoiding vague "Solutions / Platform / Resources" buckets |

## Product-led SaaS

### Stripe (stripe.com)

Clean near-white surfaces, small tight radii, and a saturated accent concentrated on links and interactive product UI rather than a full-page hero wash.

**Take:** proof density (numbers, diagrams, live product surfaces, gradient confined inside the product artifact). **Don't take:** mega-navigation bars that only make sense for a huge multi-product catalog.

### Linear (linear.app)

Dark near-black surface with high-contrast white type, tight display leading, restrained radii, and a single accent on interactive controls.

**Take:** product UI as the hero, one accent, motion that explains state. **Don't take:** dark surface + Inter + soft glow (the most-cloned devtool look of the decade).

### Vercel (vercel.com)

High-contrast monochrome off-white/black layout, tight display tracking, small uniform radii, and monospace metadata for technical credibility.

**Take:** restraint, tight display tracking, and monospace metadata for technical credibility. **Don't take:** mega-menus or slogan-only heroes.

### Notion (notion.com)

Warm off-white neutrals rather than cold grey, crisp typographic hierarchy, and custom drawn illustrations instead of generic CSS gradients.

**Take:** warmth through tinted neutrals and custom visual objects. **Don't take:** oversized headlines unless the copy is edited tightly enough to carry them.

### Figma (figma.com)

Flat neutral black-and-white chrome with tight radii so the user work displayed on the page supplies all the color.

**Take:** flat neutral chrome so user work supplies the color. **Don't take:** dozens of stacked sections on a single landing page.

## Editorial and personal

### The Browser Company (thebrowser.company)

Editorial serif display voice on flat warm-neutral surfaces with minimal decoration and a single accent color.

**Take:** serif editorial voice on flat surfaces with very few elements. **Don't take:** extreme minimalism unless the writing alone can carry the page.

### Rauno Freiberg (rauno.me)

Neutral light-grey field, strong display-to-body scale contrast, and a single bold highlight accent.

**Take:** scale contrast as the primary layout system, plus one deliberate accent. **Don't take:** oversized display statements without careful kerning and spacing control.

### Basecamp (basecamp.com)

Direct white field, plain bold sans typography, pill buttons paired with modest card radii, and long-form direct writing.

**Take:** plain, confident long-form explanation and direct pricing letters. **Don't take:** dense utility navigation.

## Public and utility

### GOV.UK (gov.uk)

Zero border-radius, zero gradients, generous readable body text, unmistakable keyboard focus rings, and plain literal language.

**Take:** plain language, unmistakable keyboard focus, zero decoration; content is the interface. **Don't take:** total anonymity for a commercial brand that needs a voice.

### Apple (apple.com)

Generous vertical pacing, neutral light surfaces, crisp product renders, and one clear focal idea per viewport.

**Take:** one idea per viewport, crisp product renders, generous vertical space. **Don't take:** reliance on studio photography you do not have.

## Website builders: what their house style teaches

### Framer (framer.com)

Dark surfaces, prominent gradients, and motion-driven product demonstrations.

**Take:** motion used as a product demo and coherent token swaps. **Don't take:** dark gradient + heavily rounded card + blur (that is Framer's signature, not yours).

### Webflow (webflow.com)

High-contrast white field, strong display sans, one crisp blue accent, and literal feature navigation.

**Take:** one strong accent and dense, literal feature navigation. **Don't take:** an oversized hero carrying an abstract claim.

### Squarespace (squarespace.com)

Photography-first pacing, restrained radii, and coherent per-template font pairings.

**Take:** photography pacing and coherent per-template type families. **Don't take:** full-bleed stock photo + centered serif overlay.

### Wix (wix.com)

Broad template catalog with rapid visual theme switching, though marketing bands often stack many gradients.

**Take:** breadth of page patterns and rapid token swapping. **Don't take:** stacked gradients across every band.

## Reference recipes

| Page you are building | Structure | Type | Proof | Suggested token kit |
|---|---|---|---|---|
| Developer tool / API | Stripe | Vercel | Docs, live CLI/API output | Kit C (Chalk & Cobalt) |
| Productivity SaaS | Linear | Notion | Named customer + time saved | Kit C or Kit D |
| Physical product | Apple | Apple | Product render, spec table | Kit B or Kit F |
| Portfolio / personal | Rauno | Browser Company | Dated shipped work | Kit F (Bone & Oxblood) |
| Public service / docs | GOV.UK | GOV.UK | Policy text, zero marketing | Kit C (Chalk & Cobalt) |
| Clinic / local service | Basecamp | Basecamp | Named clinic, exact price | Kit A or Kit B |
| Logistics / hardware | Stripe | Vercel | Measured SLA, real schedule | Kit D (Slate & Ochre) |
| Dark utility / audio tool | Linear | Vercel | Live meter / waveform output | Kit E (Graphite & Amber) |

## Template audit

When starting from a Framer, Webflow, Squarespace, or Wix template, log six defaults before editing:

1. Typeface and number of distinct sizes.
2. Repeated radius values.
3. Accent color and where it appears.
4. Gradient count and placement.
5. Section count and order.
6. Hero content (claim, real screenshot, or stock photo?).

Replace at least two of the six (typeface, accent, hero artifact), delete at least one redundant section, rebuild the hero around something real, and run `slop_lint.py --min-score 85 --check-contrast`.

## The test that matters

Blur both pages until text is unreadable. If your page and the reference look identical, you copied the surface. If only the underlying grammar carries over (one artifact, one claim, one price, one action), you borrowed the decision.
