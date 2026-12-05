# Progress log: OU model of melodic pitch

> **How to update this file (for Claude or anyone working on the project):**
> After finishing a step or any meaningful piece of work, add a new entry at the bottom headed `## YYYY-MM-DD: <short title>`, using the local date. In a few bullets, say what was built or changed, the key results (as a table if there are numbers), and any decisions the user made. Then tick the step in the Plan checklist and update the **Current status** line. Don't rewrite or delete earlier entries. If a later result corrects an earlier one, say so in the new entry. Keep entries short and factual, and don't add interpretation the user hasn't agreed to.

Dated log of work on the NERS 590 term project. Newest entry at the bottom.

**Current status:** all 7 steps done. Remaining: your discussion and conclusions in the README Results section.

## Plan (from the original spec)

1. [x] Synthetic check: simulate OU melodies with known θ, μ, σ, fit, and confirm recovery.
2. [x] Data loading: Bach chorales (soprano), Essen folk songs, Weimar jazz solos; tonic → 0.
3. [x] Fit one pooled line per genre → φ, θ, μ, σ.
4. [x] Fake twins: free and range-limited random walks, 1000 repeats each, fixed seed.
5. [x] Compare: fraction of fake φ lower than the real φ, per genre and fake case.
6. [x] Error bars: resample whole melodies, 95% interval for θ (1000 resamples).
7. [x] Output: summary table (printed + CSV) and one histogram figure per genre (PNG).

---

## 2026-11-26: Step 1, synthetic check

- Wrote `fitting.py` (`fit_ou`) and the exact AR(1) OU simulator.
- 300 melodies × 50 notes per setting, fixed seed. Fit recovers the true values:

| true θ | true μ | true σ | fitted θ | fitted μ | fitted σ |
|---|---|---|---|---|---|
| 0.05 | 0.0 | 2.0 | 0.0486 | 0.31 | 2.00 |
| 0.30 | 4.0 | 3.0 | 0.2933 | 4.00 | 2.98 |
| 1.00 | −2.0 | 5.0 | 1.0074 | −2.03 | 4.98 |

- θ and σ come back within about 3%. μ is less precise when the pull is weak (θ = 0.05), as expected.

## 2026-11-26: Environment

- Created `.venv/` with Python 3.11.13 (Homebrew). Installed music21 10.5.2, numpy, matplotlib, pandas.
- Run with `.venv/bin/python main.py`.

## 2026-11-26: Step 2, data loading (Bach, Essen)

- Wrote `data_loading.py` with one loader per corpus.
- Bach: 368 loaded, 3 skipped. Essen: 8,460 loaded, 2 skipped.
- Tonic sanity check: about 17–19% of notes land on the tonic and about 75% of melodies end on it (chance would be about 8%).

## 2026-11-30: Step 2, Weimar jazz

- Moved the database to `data/weimar/wjazzd.db`.
- 456 solos loaded, 0 skipped. 12.6% of notes on the tonic and 30% ending on it: lower than the other corpora, as expected for chromatic improvisation.

## 2026-12-02: README

- Wrote `README.md`: summary, motivation and hypotheses (from the proposal), method, usage, and file descriptions.
- Decisions: Results stays TODO until step 7. Decision rule uses a 0.05 cutoff on the "fraction lower" (equivalent to a 95% level), and every fraction is reported. The course is NERS 590 (the proposal PDF header wrongly says NERS 515).

## 2026-12-02: Step 3, pooled fit per genre

| Genre | Melodies | φ | θ | μ (semitones) | σ |
|---|---|---|---|---|---|
| Bach chorales | 368 | 0.8715 | 0.1375 | +0.47 | 2.47 |
| Essen folk songs | 8,460 | 0.7955 | 0.2288 | +0.95 | 3.26 |
| Weimar jazz | 456 | 0.8693 | 0.1401 | −0.27 | 3.70 |

- φ < 1 in every genre. Folk songs pull hardest (half-life ln 2/θ ≈ 3 notes, against ≈ 5 notes for Bach and jazz).

## 2026-12-02: Step 4, fake twins

- Added `step_sizes`, `fake_twins` and `reflect` to `simulation.py`. Twins for a whole genre are built at once as one array, so 1000 repeats run in minutes.
- Checked: each twin matches its real melody's length and first note, and the range-limited twins stay inside the real range.
- Full run took about 7 minutes (1000 repeats per genre).

| Genre | Real φ | Free walk: mean (middle 95%) | Range-limited: mean (middle 95%) |
|---|---|---|---|
| Bach chorales | 0.8715 | 0.9999 (0.9970–1.0025) | 0.9176 (0.9127–0.9222) |
| Essen folk songs | 0.7955 | 1.0000 (0.9995–1.0005) | 0.8840 (0.8827–0.8854) |
| Weimar jazz | 0.8693 | 1.0000 (0.9997–1.0002) | 0.9480 (0.9465–0.9493) |

- In every genre the real φ falls below both fake distributions. Range limits account for part of the pull, but not all of it.

## 2026-12-02: Housekeeping

- Renamed the project folder from `NERS 590/project` to `NERS 590/musicSDE`. Moved the Claude session over to the new folder.
- Started this log.

## 2026-12-02: Step 5, compare real φ to the fake twins

- Added `compare()` to `main.py`. For each genre and fake case it reports the fraction of the 1000 fake φs that are lower than the real φ, along with the raw count.
- Full rerun: steps 1–4 reproduced exactly (same seed).

| Genre | Real φ | Fraction lower: free walk | Fraction lower: range-limited |
|---|---|---|---|
| Bach chorales | 0.8715 | 0.000 (0 of 1000) | 0.000 (0 of 1000) |
| Essen folk songs | 0.7955 | 0.000 (0 of 1000) | 0.000 (0 of 1000) |
| Weimar jazz | 0.8693 | 0.000 (0 of 1000) | 0.000 (0 of 1000) |

- Every fraction is at or below the 0.05 cutoff in the README's decision rule. With 1000 repeats the smallest fraction that can be resolved is 1/1000, so 0 means "below 0.001".

## 2026-12-02: Results report

- Created `report.md`: results tables for steps 1–5, each with a short interpretation. Steps 6–7 are placeholders.
- From now on, update `report.md` alongside this log after each step.

## 2026-12-04: Step 6, bootstrap error bars on θ

- Added `bootstrap_theta()` to `main.py`: 1000 resamples of whole melodies (with replacement, fixed seed), refit, middle 95% of θ.
- Smoke test on synthetic OU melodies (true θ = 0.2): interval 0.187–0.228, which contains the true value.

| Genre | θ | 95% interval |
|---|---|---|
| Bach chorales | 0.1375 | 0.1279–0.1511 |
| Essen folk songs | 0.2288 | 0.2240–0.2338 |
| Weimar jazz | 0.1401 | 0.1323–0.1493 |

## 2026-12-04: Step 7, summary table and figures

- Added `summary_table()` (printed, and saved to `output/summary.csv`) and `plot_fake_phis()` (`output/phi_<genre>.png`, one per genre).
- First version of the figures: the Essen and jazz histograms were almost invisible, because their distributions are so narrow that the white bar outlines covered the color. Switched to solid filled histograms and moved the legend below the plot.
- Full run takes about 7.5 minutes. Steps 1–5 reproduced exactly.
- README updated: status, usage, files, and the Results table. Discussion is left as a TODO for the user.
