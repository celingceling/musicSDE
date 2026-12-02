"""Run the melody-as-random-process analysis.

Step 1: synthetic check that the OU fit recovers known parameters.
Step 2: load the three corpora.
Step 3: fit one pooled line per genre.
Step 4: fake random-walk twins, refit 1000 times per genre.
Step 5: compare the real phi with the fake phi distributions.
"""
import numpy as np

from data_loading import load_bach, load_essen, load_weimar
from fitting import fit_ou
from simulation import fake_twins, simulate_ou_ensemble, step_sizes

SEED = 12345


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


if __name__ == "__main__":
    synthetic_check()
    corpora = load_all()
    fits = fit_all(corpora)
    fake_phis = fake_phi_distributions(corpora)
    fractions = compare(fits, fake_phis)
