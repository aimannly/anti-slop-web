# Real-World Holdout Corpus Sources

This directory (`tests/corpus_realworld/clean/` and `tests/corpus_realworld/slop/`) is reserved strictly for **saved HTML snapshots of real, external websites** ("Save Page As", stripped of tracking scripts) used **only for measurement — never for tuning linter rules**.

> **Status (v2.6.0):** Not populated yet in this repository snapshot (built in an offline environment without network access). Do not add synthetic fixtures here; synthetic test pages belong in `tests/corpus/`.

## How to populate & measure

1. Save at least 10 clean (human-designed) and 10 slop (AI-template) real-world web pages into `clean/` and `slop/`.
2. Strip third-party analytics/tracking `<script>` tags while leaving layout, CSS, and copy intact.
3. Log every file's source URL and capture date in the tables below.
4. Run `make eval-realworld` and record the honest Precision, Recall, F1, FPR, and FNR numbers without adjusting rules to fit this holdout set.

## Clean pages (`clean/`)

| Filename | Source URL | Captured Date (YYYY-MM-DD) | Notes |
|---|---|---|---|
| *(empty — add real-world pages here)* | | | |

## Slop pages (`slop/`)

| Filename | Source URL | Captured Date (YYYY-MM-DD) | Notes |
|---|---|---|---|
| *(empty — add real-world pages here)* | | | |
