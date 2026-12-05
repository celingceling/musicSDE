"""Run the melody-as-random-process analysis.

Step 1: synthetic check that the OU fit recovers known parameters.
Step 2: load the three corpora.
Step 3: fit one pooled line per genre.
Step 4: fake random-walk twins, refit 1000 times per genre.
Step 5: compare the real phi with the fake phi distributions.
Step 6: bootstrap error bars on theta (resample whole melodies).
Step 7: summary table (printed + CSV) and one histogram figure per genre.
"""
import os

import matplotlib
matplotlib.use("Agg")              # draw straight to PNG files, no window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data_loading import load_bach, load_essen, load_weimar
from fitting import fit_ou
from simulation import fake_twins, simulate_ou_ensemble, step_sizes

SEED = 12345
OUTPUT_DIR = "output"     # where the CSV and PNG files are saved


def synthetic_check():
    """Simulate OU melodies with known parameters, fit them, compare."""
    rng = np.random.default_rng(SEED)

    # A few (theta, mu, sigma) settings: weak, medium and strong pull
    true_settings = [(0.05, 0.0, 2.0), (0.3, 4.0, 3.0), (1.0, -2.0, 5.0)]
    n_melodies, length = 300, 50   # roughly the size of a real corpus

    print("Synthetic check: %d OU melodies of %d notes each" % (n_melodies, length))
    print("%-8s %-8s %-8s | %-8s %-8s %-8s %-8s"
          % ("theta", "mu", "sigma", "phi_fit", "theta_fit", "mu_fit", "sigma_fit"))
    for theta, mu, sigma in true_settings:
        melodies = simulate_ou_ensemble(theta, mu, sigma, n_melodies, length, rng)
        fit = fit_ou(melodies)
        print("%-8.3f %-8.3f %-8.3f | %-8.4f %-9.4f %-8.3f %-8.3f"
              % (theta, mu, sigma, fit["phi"], fit["theta"], fit["mu"], fit["sigma"]))


def load_all():
    """Load every corpus into a dict: genre name -> list of melodies."""
    return {
        "Bach chorales": load_bach(),
        "Essen folk songs": load_essen(),
        "Weimar jazz": load_weimar(),
    }


def fit_all(corpora):
    """Fit the pooled OU line for each genre and print the results."""
    fits = {}
    print("\nPooled OU fit per genre")
    print("%-18s %-10s %-8s %-8s %-8s %-8s"
          % ("genre", "melodies", "phi", "theta", "mu", "sigma"))
    for genre, melodies in corpora.items():
        fit = fit_ou(melodies)
        fits[genre] = fit
        print("%-18s %-10d %-8.4f %-8.4f %-8.3f %-8.3f"
              % (genre, len(melodies), fit["phi"], fit["theta"], fit["mu"], fit["sigma"]))
    return fits


def fake_phi_distributions(corpora, n_repeats=1000):
    """For each genre, build fake twins n_repeats times and fit each fake set.

    Returns: genre -> {"free": array of phi, "limited": array of phi}.
    """
    rng = np.random.default_rng(SEED)   # fixed seed: same fakes on every run
    fake_phis = {}
    print("\nFake twins: %d repeats per genre" % n_repeats)
    print("%-18s %-14s %-8s %s" % ("genre", "fake case", "mean phi", "middle 95% of phi"))
    for genre, melodies in corpora.items():
        steps = step_sizes(melodies)    # this genre's real interval sizes
        free = np.empty(n_repeats)
        limited = np.empty(n_repeats)
        for r in range(n_repeats):
            free[r] = fit_ou(fake_twins(melodies, steps, rng, range_limited=False))["phi"]
            limited[r] = fit_ou(fake_twins(melodies, steps, rng, range_limited=True))["phi"]
        fake_phis[genre] = {"free": free, "limited": limited}
        for case, phis in [("free walk", free), ("range-limited", limited)]:
            low, high = np.percentile(phis, [2.5, 97.5])
            print("%-18s %-14s %-8.4f %.4f to %.4f" % (genre, case, phis.mean(), low, high))
    return fake_phis


def compare(fits, fake_phis):
    """Where does the real phi fall in each fake distribution?

    For each fake case we report the fraction of fake phis that are LOWER than
    the real phi. Lower phi means stronger pull, so a small fraction means the
    real melodies pull harder than almost every fake set.
    """
    fractions = {}
    print("\nComparison: fraction of fake phis lower than the real phi")
    print("%-18s %-10s %-22s %-22s" % ("genre", "real phi", "vs free walk", "vs range-limited"))
    for genre, fit in fits.items():
        real_phi = fit["phi"]
        fractions[genre] = {}
        columns = []
        for case in ["free", "limited"]:
            phis = fake_phis[genre][case]
            n_lower = np.sum(phis < real_phi)       # how many fakes pull harder
            fractions[genre][case] = n_lower / len(phis)
            columns.append("%.3f (%d of %d)" % (fractions[genre][case], n_lower, len(phis)))
        print("%-18s %-10.4f %-22s %-22s" % (genre, real_phi, columns[0], columns[1]))
    return fractions


def bootstrap_theta(corpora, n_resamples=1000):
    """95% interval for theta per genre, by resampling whole melodies.

    Each resample draws as many melodies as the genre has, with replacement
    (some melodies appear twice, some not at all), and refits the pooled line.
    Resampling whole melodies, not single notes, keeps each melody's notes
    together, since notes inside one melody are not independent.
    The 95% interval is the middle 95% of the resampled thetas.

    Returns: genre -> (low, high).
    """
    rng = np.random.default_rng(SEED)
    intervals = {}
    print("\nBootstrap: %d resamples of whole melodies per genre" % n_resamples)
    print("%-18s %s" % ("genre", "theta 95% interval"))
    for genre, melodies in corpora.items():
        thetas = np.empty(n_resamples)
        for r in range(n_resamples):
            picks = rng.integers(0, len(melodies), size=len(melodies))
            thetas[r] = fit_ou([melodies[i] for i in picks])["theta"]
        # nanpercentile skips any resample where theta was undefined (phi >= 1)
        low, high = np.nanpercentile(thetas, [2.5, 97.5])
        intervals[genre] = (low, high)
        print("%-18s %.4f to %.4f" % (genre, low, high))
    return intervals


def summary_table(corpora, fits, intervals, fractions):
    """Step 7a: one row per genre, printed and saved as CSV."""
    rows = []
    for genre, fit in fits.items():
        rows.append({
            "genre": genre,
            "n_melodies": len(corpora[genre]),
            "phi": fit["phi"],
            "theta": fit["theta"],
            "theta_low_95": intervals[genre][0],
            "theta_high_95": intervals[genre][1],
            "mu": fit["mu"],
            "sigma": fit["sigma"],
            "frac_fake_lower_free": fractions[genre]["free"],
            "frac_fake_lower_limited": fractions[genre]["limited"],
        })
    table = pd.DataFrame(rows)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, "summary.csv")
    table.to_csv(path, index=False)
    print("\nSummary table (saved to %s)" % path)
    print(table.to_string(index=False, float_format=lambda v: "%.4f" % v))
    return table


def plot_fake_phis(fits, fake_phis):
    """Step 7b: per genre, histograms of fake phi with a line at the real phi."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    blue, orange, ink = "#257de0", "#f47230", "#191919"
    for genre, fit in fits.items():
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for case, label, color in [("free", "Free random walk", blue),
                                   ("limited", "Range-limited walk", orange)]:
            phis = fake_phis[genre][case]
            # one solid filled shape per case: some distributions are so narrow
            # that separate outlined bars would hide the color
            counts, _, _ = ax.hist(phis, bins=30, color=color, histtype="stepfilled",
                                   linewidth=0, label=label)
            # name each histogram right above it, so color is not the only cue
            ax.text(np.median(phis), counts.max() * 1.03, label,
                    ha="center", va="bottom", fontsize=9, color=ink)
        real = fit["phi"]
        ax.axvline(real, color=ink, linewidth=2, label="Real melodies")
        ax.margins(x=0.08)                           # keep lines and labels off the edges
        ax.text(real, ax.get_ylim()[1] * 0.97, "  real φ = %.4f" % real,
                ha="left", va="top", fontsize=9, color=ink)

        n_sets = len(fake_phis[genre]["free"])
        ax.set_title("%s: fitted φ of %d fake sets vs. the real melodies" % (genre, n_sets),
                     fontsize=11, loc="left")
        ax.set_xlabel("φ (lower = stronger pull toward the resting pitch)")
        ax.set_ylabel("number of fake sets")
        ax.set_ylim(0, ax.get_ylim()[1] * 1.08)      # room for the labels
        ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ["top", "right"]:
            ax.spines[side].set_visible(False)
        # legend below the plot, where it cannot cover any marks or labels
        fig.legend(frameon=False, fontsize=9, loc="lower center", ncol=3)
        fig.tight_layout(rect=(0, 0.07, 1, 1))

        name = genre.lower().replace(" ", "_")
        path = os.path.join(OUTPUT_DIR, "phi_%s.png" % name)
        fig.savefig(path, dpi=150)
        plt.close(fig)
        print("saved %s" % path)


if __name__ == "__main__":
    synthetic_check()
    corpora = load_all()
    fits = fit_all(corpora)
    fake_phis = fake_phi_distributions(corpora)
    fractions = compare(fits, fake_phis)
    intervals = bootstrap_theta(corpora)
    summary_table(corpora, fits, intervals, fractions)
    plot_fake_phis(fits, fake_phis)
