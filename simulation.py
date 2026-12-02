"""Simulate melodies: synthetic OU melodies (and, later, the fake random-walk twins)."""
import numpy as np


def simulate_ou(theta, mu, sigma, length, x0, rng):
    """Simulate one OU melody of `length` notes with the exact AR(1) update.

    Exact update over one step (one note):
        X_{n+1} = mu + phi * (X_n - mu) + sqrt(sigma^2 * (1 - phi^2) / (2 theta)) * Z
    where phi = exp(-theta) and Z is a standard normal number.
    """
    phi = np.exp(-theta)
    step_sd = np.sqrt(sigma ** 2 * (1 - phi ** 2) / (2 * theta))

    x = np.empty(length)
    x[0] = x0
    for n in range(length - 1):
        x[n + 1] = mu + phi * (x[n] - mu) + step_sd * rng.standard_normal()
    return x


def simulate_ou_ensemble(theta, mu, sigma, n_melodies, length, rng):
    """Simulate many OU melodies.

    Each melody starts from the OU's long-run (stationary) distribution:
    mean mu, standard deviation sigma / sqrt(2 theta).
    """
    stationary_sd = sigma / np.sqrt(2 * theta)
    melodies = []
    for _ in range(n_melodies):
        x0 = mu + stationary_sd * rng.standard_normal()
        melodies.append(simulate_ou(theta, mu, sigma, length, x0, rng))
    return melodies


# ------------------------------------------------------------ fake twins

def step_sizes(melodies):
    """All absolute intervals |X_{n+1} - X_n| from a genre's real melodies.

    Repeated notes give a step of 0 and are kept, since they are real steps too.
    """
    return np.concatenate([np.abs(np.diff(m)) for m in melodies])


def reflect(x, lo, hi):
    """Bounce pitches that left [lo, hi] back inside, like a ball off a wall.

    A pitch 2 semitones above hi ends up 2 semitones below hi. A very large
    step can bounce off both walls, so we repeat until everything is inside.
    """
    x = x.copy()
    flat = hi == lo                 # melody with a single pitch: nowhere to go
    x[flat] = lo[flat]
    while True:
        above, below = x > hi, x < lo
        if not (above.any() or below.any()):
            return x
        x[above] = 2 * hi[above] - x[above]
        x[below] = 2 * lo[below] - x[below]


def fake_twins(melodies, steps, rng, range_limited):
    """Make one fake twin for every real melody: same length, same first note.

    Each step is a size drawn at random from `steps` (the genre's real
    intervals) with a random up/down direction.
    range_limited=False: free random walk, no limits.
    range_limited=True:  the walk reflects off the real melody's lowest and
                         highest notes.

    All twins are built together as rows of one table (one column per note),
    which is much faster than building them one at a time.
    """
    lengths = np.array([len(m) for m in melodies])
    n_melodies, max_len = len(melodies), lengths.max()

    # Random steps for every melody and note: size times direction (+1 or -1)
    sizes = rng.choice(steps, size=(n_melodies, max_len - 1))
    directions = rng.choice([-1.0, 1.0], size=(n_melodies, max_len - 1))
    moves = sizes * directions

    x = np.empty((n_melodies, max_len))
    x[:, 0] = [m[0] for m in melodies]          # same starting note as the real one

    if not range_limited:
        # free walk: position = start + running total of the moves
        x[:, 1:] = x[:, [0]] + np.cumsum(moves, axis=1)
    else:
        lo = np.array([m.min() for m in melodies])
        hi = np.array([m.max() for m in melodies])
        # take one step at a time, bouncing off the limits after each step
        for n in range(1, max_len):
            x[:, n] = reflect(x[:, n - 1] + moves[:, n - 1], lo, hi)

    # cut each row back to its real melody's length
    return [x[i, :lengths[i]] for i in range(n_melodies)]
