# Results report: melodies as random processes

> **How to update this file:** after each step is run, add or replace that step's section with its latest output (tables copied from `main.py`) and a short interpretation of two to four bullets. Base the interpretation only on the hypotheses and decision rule in `README.md`, and flag anything the user has not yet agreed to. If a rerun changes a number, update the table and note the change in `plans.md`.

NERS 590 term project. All numbers come from `.venv/bin/python main.py` with fixed seed 12345. Last updated 2026-12-04, through step 7.

**Notation.** φ is the fitted slope of X_{n+1} against X_n (0 to 1; lower means stronger pull). θ = −ln φ is the pull strength per note. μ is the resting pitch in semitones from the tonic. σ is the noise strength.

---

## Step 1: Synthetic check

300 simulated OU melodies of 50 notes each, per setting.

| true θ | true μ | true σ | fitted φ | fitted θ | fitted μ | fitted σ |
|---|---|---|---|---|---|---|
| 0.05 | 0.0 | 2.0 | 0.9525 | 0.0486 | 0.314 | 2.001 |
| 0.30 | 4.0 | 3.0 | 0.7458 | 0.2933 | 3.996 | 2.976 |
| 1.00 | −2.0 | 5.0 | 0.3652 | 1.0074 | −2.029 | 4.983 |

**Interpretation**
- The pooled line fit recovers θ and σ to within about 3% across weak, medium and strong pull, so the method can be trusted on data of this size.
- μ is least precise when the pull is weak (0.31 against a true 0.0 at θ = 0.05). With little pull, melodies wander far from μ, so the fit has less information about where μ is. Keep this in mind when reading μ for genres with weak pull.

## Step 2: Data loading

| Corpus | Loaded | Skipped | Median length (notes) | Notes on the tonic | Melodies ending on the tonic |
|---|---|---|---|---|---|
| Bach chorales (soprano) | 368 | 3 | 46 | 17.5% | 76% |
| Essen folk songs | 8,460 | 2 | 46 | 19% | 73% |
| Weimar jazz solos | 456 | 0 | 364 | 12.6% | 30% |

**Interpretation**
- If keys were detected at random, about 8% of notes (1 in 12 pitch classes) would land on the tonic. All three corpora are well above that, so the transposition to tonic = 0 looks correct.
- Jazz solos are about 8 times longer and land on the tonic less often, which fits chromatic improvisation that does not need to end on the home note.
- Essen dominates the note count (about 8,500 melodies), so its fit will be the most precise.

## Step 3: Pooled OU fit per genre

| Genre | Melodies | φ | θ | μ (semitones) | σ |
|---|---|---|---|---|---|
| Bach chorales | 368 | 0.8715 | 0.1375 | +0.468 | 2.467 |
| Essen folk songs | 8,460 | 0.7955 | 0.2288 | +0.953 | 3.262 |
| Weimar jazz | 456 | 0.8693 | 0.1401 | −0.269 | 3.704 |

Derived quantities, for intuition:

| Genre | Half-life ln 2 / θ (notes) | Typical distance from μ, σ / √(2θ) (semitones) |
|---|---|---|
| Bach chorales | 5.0 | 4.7 |
| Essen folk songs | 3.0 | 4.8 |
| Weimar jazz | 4.9 | 7.0 |

**Interpretation**
- φ < 1 in every genre, so on its face each genre has a pull back toward a resting pitch. Steps 4–5 check whether this is more than random walks and range limits would produce.
- μ lies within about one semitone of the tonic in all three genres, which is consistent with H1's "μ near the tonic".
- Folk songs show the strongest pull (θ ≈ 0.23); Bach and jazz are nearly tied (θ ≈ 0.14). The proposal predicted jazz would be weakest. Whether Bach and jazz really differ has to wait for the step 6 error bars.
- Jazz roams furthest from its resting pitch (about 7 semitones against about 5), because its random kicks (σ) are larger while its pull is similar to Bach's.

## Step 4: Fake random-walk twins

Each real melody gets a free-walk twin and a range-limited twin with the same length and first note. Steps are drawn from the genre's real interval sizes. 1000 repeats per genre.

| Genre | Real φ | Free walk: mean φ (middle 95%) | Range-limited: mean φ (middle 95%) |
|---|---|---|---|
| Bach chorales | 0.8715 | 0.9999 (0.9970–1.0025) | 0.9176 (0.9127–0.9222) |
| Essen folk songs | 0.7955 | 1.0000 (0.9995–1.0005) | 0.8840 (0.8827–0.8854) |
| Weimar jazz | 0.8693 | 1.0000 (0.9997–1.0002) | 0.9480 (0.9465–0.9493) |

**Interpretation**
- Free-walk twins give φ ≈ 1, which is what no pull looks like. The short-melody bias the proposal warned about is negligible here, because the fit pools thousands of pitch pairs.
- Range-limited twins give φ below 1 with no pull at all (0.88–0.95). So range limits explain part of each genre's apparent pull, as Von Hippel and Huron's work suggests.
- In every genre the real φ falls below the entire range-limited distribution, so range limits alone do not explain the pull.

## Step 5: Compare real φ to the fakes

Fraction of the 1000 fake φs that are lower than the real φ (decision rule: significant pull if the fraction is ≤ 0.05).

| Genre | Real φ | vs free walk | vs range-limited |
|---|---|---|---|
| Bach chorales | 0.8715 | 0.000 (0 of 1000) | 0.000 (0 of 1000) |
| Essen folk songs | 0.7955 | 0.000 (0 of 1000) | 0.000 (0 of 1000) |
| Weimar jazz | 0.8693 | 0.000 (0 of 1000) | 0.000 (0 of 1000) |

**Interpretation**
- Under the decision rule, every genre has significantly more pull than both H0 (free walk) and H0′ (range-limited walk). These results support H1 in all three genres.
- With 1000 repeats, 0 of 1000 means a fraction below 0.001; it cannot be resolved more finely.
- Since the pull shows up in all three genres, the proposal's framing suggests it may be a general feature of melody rather than a genre-specific one. That conclusion is yours to draw for the final write-up.

## Step 6: Error bars on θ

1000 resamples per genre. Each resample draws whole melodies with replacement, then refits the pooled line. The interval is the middle 95% of the resampled θs.

| Genre | θ | 95% interval | Half-life (notes) |
|---|---|---|---|
| Bach chorales | 0.1375 | 0.1279–0.1511 | 5.0 (4.6–5.4) |
| Essen folk songs | 0.2288 | 0.2240–0.2338 | 3.0 (3.0–3.1) |
| Weimar jazz | 0.1401 | 0.1323–0.1493 | 4.9 (4.6–5.2) |

**Interpretation**
- All three intervals lie well above 0, so θ > 0 in every genre. This agrees with step 5.
- Essen's interval does not overlap the other two: folk songs pull clearly harder than Bach and jazz, as the proposal predicted.
- Bach's and jazz's intervals overlap almost entirely, so the data cannot tell their pull strengths apart. The proposal predicted jazz would be weakest; these results do not support that part of the prediction.
- Essen's interval is the narrowest because it has about 20 times more melodies.

## Step 7: Summary table and figures

Summary table (`output/summary.csv`):

| Genre | Melodies | φ | θ (95% interval) | μ | σ | Fraction lower: free | Fraction lower: range-limited |
|---|---|---|---|---|---|---|---|
| Bach chorales | 368 | 0.8715 | 0.1375 (0.1279–0.1511) | +0.468 | 2.467 | 0.000 | 0.000 |
| Essen folk songs | 8,460 | 0.7955 | 0.2288 (0.2240–0.2338) | +0.953 | 3.262 | 0.000 | 0.000 |
| Weimar jazz | 456 | 0.8693 | 0.1401 (0.1323–0.1493) | −0.269 | 3.705 | 0.000 | 0.000 |

Figures, one per genre: `output/phi_bach_chorales.png`, `output/phi_essen_folk_songs.png`, `output/phi_weimar_jazz.png`. Each shows histograms of the 1000 fake φs for the free walk (blue) and the range-limited walk (orange), with a black line at the real φ.

**Interpretation**
- In every figure the real φ sits far to the left of both fake distributions: a visual version of the step 5 fractions.
- The gap between the free-walk spike (φ ≈ 1) and the range-limited spike shows how much apparent pull range limits produce alone. The gap from the range-limited spike to the real line is the pull that range limits do not explain.
- The fake distributions are very narrow (especially Essen's), because each fake φ pools thousands of pitch pairs.
