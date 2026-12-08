# Page-Type Adaptations

Marketing landing pages are only one slice of web UI. Applying landing-page pacing (giant 64px hero, 96px section padding, storytelling flow) to a dashboard, docs site, or pricing grid creates a different kind of slop: theatrical emptiness.

Match the structure and density to the job of the page.

## 1. Dashboards & internal apps

- **Spine:** Utility. Put the data or action table above the fold; never waste 240px on a greeting banner ("Good morning, Sarah! ✨ Here are your AI insights").
- **Density:** Body 13-14px (`line-height: 1.45`), table rows 36-44px tall, `tabular-nums` on every numeric column, right-aligned numbers, left-aligned text.
- **KPI cards:** At most 3-5 top metrics that trigger a real action. Every delta needs a period ("+4.2% vs prior 7d"), never a floating green arrow with no baseline.
- **Colour:** Neutral surfaces (95%+). Reserve red/amber/green strictly for status thresholds, never for decoration.
- **Empty & error states:** Tell the user what is missing and provide the exact single action to fix it ("No invoices for December yet -> Import CSV").

## 2. Documentation & reference sites

- **Spine:** Catalogue + Utility. Three-column ceiling: sidebar tree (`240px`), readable article (`65-72ch`), optional on-page TOC (`200px`).
- **Lead paragraph:** Answer *what this command/endpoint does* and show the shortest working snippet in the first viewport. Skip philosophical introductions.
- **Code blocks:** Label language and filename, include copy button, mark expected output separately from input commands.
- **Linting note:** `slop_lint.py` skips `<code>` and `<pre>` text by default so example snippets are not penalized.

## 3. Pricing pages

- **Spine:** Catalogue. Two to four real plans max; highlight one recommended tier only with a crisp 1px accent border and a factual tag ("Most chosen by 10-40 person clinics"), not neon glow or floating scale transforms.
- **Clarity rules:** Show real billing units (`/staff/month`, `/1k requests`), currency, and annual vs. monthly totals plainly. Put "Contact sales" only on genuine custom-contract tiers.
- **Feature matrix:** Group by job, limit to rows where tiers actually *differ*. Repeat checkmarks on 25 identical rows waste reading time.
- **Objection killers right below:** Cancellation terms, data export policy, refund rule, and 3-5 literal FAQs (no marketing fluff).

## 4. Portfolios & personal sites

- **Spine:** Narrative or Artifact-led. Lead with the work itself (dates, role, concrete outcome, link to live artifact or code), not "Passionate creative technologist crafting seamless digital experiences."
- **Constraints:** Show 3-6 real projects deeply rather than 18 identical thumbnail cards. State clearly what *you* built versus the team.
- **Bio:** Three honest sentences plus location, availability, and direct email/links. No skill percentage bars (`React: 92%` is meaningless).

## 5. Auth, onboarding & forms

- **Spine:** Utility. Single centered column (`380-460px`) or crisp 2-column split (form + one real product artifact or factual guarantee, never stock photos of smiling office workers).
- **Accessibility:** Explicit visible `<label>` above every input (never placeholder-only labels), inline error messages tied via `aria-describedby`, real `autocomplete` attributes, generous tap targets (`>= 44px`).
- **Copy:** Plain button labels ("Create clinic account", "Send reset link"), never "Embark on your journey".

## 6. Interactive web tools & calculators

- **Spine:** Utility. The interactive control panel and live output must be visible immediately at `1440x900` without scrolling past a marketing hero.
- **Defaults:** Pre-populate realistic, clearly labelled sample values so users see a real calculation on first load.
- **Explanations:** Put methodology, formulas, and assumptions in a collapsible or below-the-fold reference section so the workspace stays calm.

## Quick density matrix

| Page type | H1 size | Body size | Section gap | Primary proof |
|---|---|---|---|---|
| Marketing landing | 48-72px | 16-19px | 64-120px | Live artifact, named customer, price |
| Pricing | 36-52px | 15-16px | 48-72px | Unit price, comparison table, terms |
| Docs / reference | 30-40px | 15-16px | 32-48px | Working code snippet, exact output |
| Dashboard / app | 20-26px | 13-14px | 16-24px | Dated baseline numbers, live table |
| Portfolio | 28-48px | 16-18px | 48-80px | Dated shipped work, concrete role |
| Auth / form | 24-32px | 14-16px | 16-24px | Privacy/export line, zero fluff |
