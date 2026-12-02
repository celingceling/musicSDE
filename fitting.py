"""Fit the sampled Ornstein-Uhlenbeck (OU) model to melodies.

Sampled once per note, the OU process is a straight line:
    X_{n+1} = (1 - phi) * mu + phi * X_n + noise,   phi = exp(-theta)
We pool every consecutive pair (X_n, X_{n+1}) and fit that line by least squares.
"""
import numpy as np


def pooled_pairs(melodies):
    """Stack all consecutive pairs (X_n, X_{n+1}) from every melody."""
    x_now = np.concatenate([m[:-1] for m in melodies])
    x_next = np.concatenate([m[1:] for m in melodies])
    return x_now, x_next


def fit_ou(melodies):
    """Fit one line to the pooled pairs and convert it to OU parameters.

    Returns a dict with phi, theta, mu, sigma.
    theta, mu, sigma are NaN (undefined) when phi <= 0 or phi >= 1.
    """
    x_now, x_next = pooled_pairs(melodies)

    # Least-squares line: x_next = intercept + phi * x_now
    phi, intercept = np.polyfit(x_now, x_next, 1)

    # Residual variance s^2 (2 fitted parameters, so divide by N - 2)
    residuals = x_next - (intercept + phi * x_now)
    s2 = np.sum(residuals ** 2) / (len(residuals) - 2)

    # The OU interpretation only makes sense for 0 < phi < 1
    if phi <= 0 or phi >= 1:
        return {"phi": phi, "theta": np.nan, "mu": np.nan, "sigma": np.nan}

    theta = -np.log(phi)                                 # pull strength per note
    mu = intercept / (1 - phi)                           # resting pitch
    sigma = np.sqrt(2 * theta * s2 / (1 - phi ** 2))     # noise strength
    return {"phi": phi, "theta": theta, "mu": mu, "sigma": sigma}
