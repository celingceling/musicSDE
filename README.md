# Melodies as Random Processes

NERS 590 term project.

Do melodies behave like a **free random walk**, a **range-limited random walk**, or an
**Ornstein-Uhlenbeck (OU) process** pulled toward the tonic? This project fits a simple
OU model to three corpora (Bach chorales, Essen folk songs, Weimar jazz solos) and
compares each fit against fake "twin" melodies built from random walks.

## Motivation

Most tonal music has a home note, the **tonic**. A melody wanders away from it and
seems to be pulled back. Music psychologists describe this "tonal gravity" in words.
This project instead writes it as a stochastic differential equation, the OU process:

    dX = theta * (mu - X) dt + sigma * dW

Read it as a Brownian particle in a harmonic trap. The "particle" is the pitch, the
bottom of the trap is the tonic, theta is the strength of the pull and sigma sets the
size of the random kicks. If theta = 0 there is no pull and the melody is a free
random walk.

Range limits alone can make a melody look pulled back. Von Hippel and Huron showed
that the tendency of large skips to be followed by a change of direction can be
explained by range limits. Short melodies also make the fitted slope come out
smaller than the true phi, even for a pure random walk. For both reasons, the
real melodies are compared against fake random-walk melodies with no pull, both
with and without range limits.

Why it matters:
- **Music theory.** A fitted theta turns "tonal gravity" into a number that can
  be compared across genres. Comparing mu with the tonic checks whether the tonic
  really is where melodies are pulled.
- **SDE fitting.** It is a small, complete case of fitting an SDE to real data and
  testing whether the restoring term is actually needed.
- **Melody generation.** Generative music models (such as diffusion models) are
  built from SDEs. A fitted theta, mu and sigma could be used to check whether such
  a model gets long-range pitch behavior right.

## Hypothesis

Three competing models for each genre:

- **H0, free random walk:** theta = 0.
- **H0', range-limited random walk:** no pull, but the pitch cannot leave the
  melody's range.
- **H1, OU process:** theta > 0, with mu near the tonic (mu ≈ 0).

**Prediction:** theta is largest for folk songs, similar or slightly smaller for
chorales, and smallest for jazz. If theta > 0 in all three genres, the pull may
be a general feature of melody. If it appears only in some genres, it depends on
the genre.

**Decision rule.** For each genre and each fake case, we report the fraction of
fake phis that are **lower** than the real phi. The real melodies have
significantly more pull than that fake case when the real phi is lower than at
least 95% of the fake phis, meaning this fraction is **at most 0.05** (a one-sided
5% level). The fractions themselves are always reported, not just pass or fail.

## Method

Each melody is a sequence of pitches X_n in semitones relative to the tonic
(tonic = 0), one value per note. Rhythm is ignored.

Sampled once per note, the OU process is a straight line:

    X_{n+1} = (1 - phi) * mu + phi * X_n + noise,    phi = exp(-theta)

- **phi** is the fitted slope. phi near 1 means little pull (random-walk-like).
  Smaller phi means a stronger pull back toward mu.
- **theta** = -ln(phi) is the pull strength per note.
- **mu** = intercept / (1 - phi) is the resting pitch the melody is pulled toward.
- **sigma** = sqrt(2 * theta * s^2 / (1 - phi^2)) is the noise strength, where
  s^2 is the residual variance of the line fit.
- If phi <= 0 or phi >= 1, only phi is reported and theta is undefined.

Steps:

1. **Synthetic check.** Simulate OU melodies with known theta, mu and sigma, then
   confirm that the fit recovers them.
2. **Load data.** Load each corpus and transpose every melody so its tonic is 0.
3. **Fit.** Pool every consecutive pair (X_n, X_{n+1}) in a genre and fit one line.
4. **Fake twins.** For each real melody, make two fake melodies with the same length
   and starting note, using steps drawn from the genre's real interval sizes:
   - a free random walk, and
   - a random walk that reflects off the real melody's lowest and highest notes.

   Refit 1000 times to get a distribution of phi for each fake case.
5. **Compare.** Report the fraction of fake phis that are lower than the real phi.
6. **Error bars.** Resample whole melodies 1000 times to get a 95% interval for theta.
7. **Output.** Write a summary table (CSV) and one histogram figure per genre.

**Status:** all seven steps are built and checked.

### Data-handling choices

- **Key.** The key written in the corpus is used when there is one. Otherwise
  music21's key analysis is used. Only the tonic matters, not the mode.
- **Which octave is 0.** Every octave has a tonic, so 0 is set to the tonic closest
  to each melody's median pitch.
- **What counts as a note.** Rests, chords and grace notes are skipped, and tied
  notes are merged into one note. Melodies with fewer than 10 notes are skipped.
- **Weimar pitches** are stored as fractional MIDI numbers (for bends) and are
  rounded to the nearest semitone.

## Data

| Corpus | Source | Where it goes |
|---|---|---|
| Bach chorales (soprano) | Built into music21 (371 numbered chorales) | Nothing to download |
| Essen Folksong Collection | Built into music21 (`essenFolksong`, 27 ABC files, about 8,500 tunes; music21's 4 test files are excluded) | Nothing to download |
| Weimar Jazz Database v2.1 | `wjazzd.db` from https://jazzomat.hfm-weimar.de/download/download.html | `data/weimar/wjazzd.db` |

The Essen tunes bundled with music21 are a subset of the full collection, mainly
the German and other European parts.

Loaded melodies (step 2):

| Corpus | Loaded | Skipped |
|---|---|---|
| Bach chorales | 368 | 3 |
| Essen folk songs | 8,460 | 2 |
| Weimar jazz solos | 456 | 0 |

## Usage

Requires Python 3.10 or newer, because current music21 does not support older versions.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

`main.py` runs all seven steps and writes its outputs to `output/`. The first run
is slow: about 38 minutes, mostly music21 parsing the Essen ABC files. Later runs
take about 7.5 minutes in total, since music21 seems to reuse its parsed files.

## Files

| File | Purpose |
|---|---|
| `main.py` | Runs the analysis: `synthetic_check()` (step 1), `load_all()` (step 2), `fit_all()` (step 3), `fake_phi_distributions()` (step 4), `compare()` (step 5), `bootstrap_theta()` (step 6), and `summary_table()` and `plot_fake_phis()` (step 7). |
| `fitting.py` | `fit_ou()`: pools consecutive pitch pairs and fits the line, returning phi, theta, mu and sigma. |
| `simulation.py` | `simulate_ou()` and `simulate_ou_ensemble()` simulate OU melodies for the synthetic check. `step_sizes()`, `reflect()` and `fake_twins()` build the free and range-limited random-walk twins. |
| `data_loading.py` | `load_bach()`, `load_essen()`, `load_weimar()`: each returns a list of numpy arrays of pitches relative to the tonic, and prints how many melodies were loaded and skipped. |
| `requirements.txt` | Python packages: numpy, matplotlib, pandas, music21. |
| `NERS_590_Project_Proposal-2.pdf` | The project proposal: background, hypotheses and planned method. |
| `data/weimar/wjazzd.db` | Weimar Jazz Database. Not included; download it as described above. |
| `output/summary.csv` | Step 7 summary table: one row per genre. Written by `main.py`. |
| `output/phi_<genre>.png` | Step 7 figures: histograms of fake φ for both fake cases, with a line at the real φ. Written by `main.py`. |
| `plans.md` | Dated progress log. |
| `report.md` | Results of each step with a short interpretation. |

## Results

Summary table (`output/summary.csv`). The fractions are the share of 1000 fake φs
lower than the real φ.

| Genre | Melodies | φ | θ (95% interval) | μ (semitones) | σ | Fraction lower: free walk | Fraction lower: range-limited |
|---|---|---|---|---|---|---|---|
| Bach chorales | 368 | 0.8715 | 0.1375 (0.1279–0.1511) | +0.468 | 2.467 | 0.000 | 0.000 |
| Essen folk songs | 8,460 | 0.7955 | 0.2288 (0.2240–0.2338) | +0.953 | 3.262 | 0.000 | 0.000 |
| Weimar jazz | 456 | 0.8693 | 0.1401 (0.1323–0.1493) | −0.269 | 3.705 | 0.000 | 0.000 |

Figures: `output/phi_bach_chorales.png`, `output/phi_essen_folk_songs.png`,
`output/phi_weimar_jazz.png`. See `report.md` for each step's results and a
short interpretation.

_TODO: your discussion and conclusions._
