# Copy Rules

Copy is where slop is easiest to detect and cheapest to fix. Write the plain-text deck before opening CSS: a polished layout with vague copy still reads as generated, while a plain layout with specific copy reads as human.

## The four jobs

Every commercial page does four things, in this order. If a section does none of them, delete it.

1. **Say what it is** - category, customer, and concrete change in the first two lines.
2. **Prove it** - mechanism, live artifact, dated number, or named customer.
3. **Price or scope it** - cost, effort, time, or what is required to start.
4. **Say what happens next** - one action and its immediate consequence.

## Headline formulas

Pick one; do not blend two together.

- **Outcome + qualifier:** "The schedule that stops changing at 9pm."
- **Category + audience:** "Staff scheduling for clinics of 10 to 40."
- **Mechanism:** "Your opening hours, licences, and leave turned into next month's roster."
- **Contrarian truth:** "Most scheduling tools are built for HR departments. This one is for the person doing it at night."
- **Number + promise:** "Fourteen clinics, one CSV, twenty minutes."

Every headline must survive three checks: it names a concrete thing (not a feeling), it fails on a competitor's site without edits, and a reader can recall it after one pass.

## Banned words and replacements (English)

All items below are mapped directly to deterministic rules in `scripts/slop_lint.py`.

| Banned | Replace with |
|---|---|
| `seamlessly`, `effortlessly` | The actual handoff: "imports CSV", "syncs every 15 min" |
| `supercharge`, `boost`, `elevate` | The measured change: "cut from 6 hours to 20 minutes" |
| `unlock`, `unleash`, `harness the power of` | What the user can now do directly |
| `revolutionize`, `game-changing`, `paradigm shift` | Before/after in one plain sentence |
| `cutting-edge`, `next-gen`, `state-of-the-art` | A version number, release date, or benchmark |
| `empower` | Who does what, without patronage |
| `leverage` (verb) | `use` |
| `enterprise-grade`, `military-grade`, `future-proof` | Concrete spec: "40 staff, 3 clinics" or "SOC 2 Type II, linked" |
| `world-class`, `best-in-class` | A named customer or measured benchmark |
| `one-stop shop`, `end-to-end solution`, `robust solution` | The three things it actually does |
| `AI-powered` | What the model reads and what it outputs |
| `delve into`, `rich tapestry`, `testament to`, `beacon of` | Plain everyday verb and noun |
| `trusted by thousands` | Three named customers, or a scoped count + place + year |
| `10x`, `100x` | Baseline plus real measurement |
| `In today's fast-paced world` | Delete the sentence |
| `It's not just X, it's Y` | State Y directly |
| `Whether you're a X or a Y` | Pick the real reader and speak to them |
| `We believe great teams deserve...` | State what you built and what you refuse to build |
| `Take it to the next level` | Name the next concrete operational state |

## Proof hierarchy

Use the highest tier you genuinely possess. Never fabricate a higher tier.

1. **Named customer + measured outcome + link** - "Klinik Sehat cut roster time from 6 hours to 20 minutes (Rani, ops manager)."
2. **Named customer + specific use** - verifiable even without a number.
3. **Dated, scoped metric** - "median across 14 clinics, 2025."
4. **Live artifact** - a real screenshot, sample schedule, spreadsheet export, or working CLI output.
5. **Small qualitative truth** - "Used daily by two clinics in Bandung."

If none exist yet, state what the product will do and when the first release ships. Honesty beats a ghost logo wall.

## CTA rules

- Name the action's result: "Build January's roster", "See a sample week", "Download the sample PDF".
- One primary CTA per viewport. Secondary actions are underlined text links, not twin buttons.
- Avoid generic fillers (flagged by `copy.generic-cta` / `copy.id.generic-cta`): "Get started", "Learn more", "Submit", "Click here", "Read more", "Mulai sekarang", "Pelajari lebih lanjut", "Hubungi kami".
- Place pricing or commitment right beside paid CTAs ("Rp 25.000/staf per bulan, batal kapan saja").
- Every button or link destination must resolve (`href="#"` fails lint).

## Sentence-level edits

- **Verb first:** replace nominalisations ("the implementation of" -> "we installed").
- **One number per claim:** if there is no number, use a specific noun.
- **Cut fluff adverbs:** `incredibly`, `truly`, `highly`, `extremely`, `effortlessly`, `dramatically`.
- **Vary sentence length:** pair short crisp sentences with an occasional longer explanation.
- **Concrete nouns beat adjectives:** "a 12-person clinic" beats "a small organisation".
- **No rhetorical question headlines:** "Ready to transform your business?" is flagged by `copy.question-headline`.
- **No em-dash pile-ups:** at most one per paragraph (heavy density triggers `copy.em-dash-overuse`).

## Three editing passes

1. **Substitution pass:** swap in a competitor's logo. Rewrite or delete every sentence that still works.
2. **Read-aloud pass:** mark every sentence you would never say to a customer's face and rewrite it plainly.
3. **Deletion pass:** remove the first sentence of each section and the last sentence of each paragraph. Keep it deleted if nothing is lost.

## Ten English rewrites

| Before | After |
|---|---|
| Supercharge your workflow with AI-powered insights | Roster writes next month's shifts from your opening hours and leave calendar |
| Seamlessly connect your favourite tools | Imports CSV, Google Calendar, and WhatsApp |
| Trusted by thousands of teams worldwide | Fourteen clinics in Bandung and Jakarta, since 2022 |
| Enterprise-grade security you can rely on | Data in Singapore, export anytime, deleted 30 days after cancellation |
| Unlock actionable insights | Flags shifts that break the 48-hour cap |
| Take your practice to the next level | Fill next month's roster before Friday |
| Get started in minutes | Send one CSV; the first draft arrives in 40 seconds |
| World-class support | WhatsApp, answered by the developer who wrote the scheduler |
| A revolutionary scheduling experience | Drag a shift to swap it; the other person gets a message |
| Ready to transform your business? | Send us next month's constraints |

## Indonesian copy rules (auto-checked by `--lang auto|id`)

`slop_lint.py` v2.0 automatically enables the `copy.id.*` rule pack when `<html lang="id">` or Indonesian prose is detected:

| Banned (`copy.id.*`) | Replace with |
|---|---|
| `Di era digital yang serba cepat` | Hapus kalimat pembuka tersebut |
| `Solusi terbaik/lengkap untuk bisnis Anda` | Apa yang dikerjakan, untuk siapa, dan dalam berapa lama |
| `Tingkatkan produktivitas Anda` | "Jadwal bulan depan selesai dalam 20 menit" |
| `Berbagai macam fitur canggih` | Sebutkan tiga fitur yang dipakai setiap hari |
| `Dipercaya ribuan` / `Terpercaya di seluruh Indonesia` | "14 klinik di Bandung dan Jakarta, sejak 2022" |
| `Revolusioner` / `berkelas dunia` / `teknologi terdepan` | Bandingkan sebelum dan sesudah dengan angka |
| `Mudah dan praktis` / `cepat dan mudah` / `tanpa ribet` | "Satu file CSV, satu kali setujui" |
| `Bukan sekadar X, melainkan Y` | Tulis klaim Y secara langsung |
| `Mulai sekarang` / `Pelajari lebih lanjut` / `Hubungi kami` | "Kirim jadwal Januari" / "Lihat contoh laporan" |

### Register consistency (`copy.id.mixed-register`)

Pick **one** pronoun register across the entire page and stick to it:

- **Formal (`Anda`):** B2B, klinik, keuangan, layanan publik, software kantor.
- **Kasual (`kamu`):** produk konsumen muda, komunitas, portofolio personal.

Mixing `Anda` and `kamu` on the same page triggers `copy.id.mixed-register` automatically.
