"""Synthetic loan applicants with a known default-generating process."""

from __future__ import annotations

import numpy as np

FEATURES: tuple[str, ...] = (
    "dti",
    "utilization",
    "delinquencies_2y",
    "credit_history_years",
    "employment_years",
    "loan_to_income",
    "income_log",
)


def generate(n: int = 10_000, seed: int = 11) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return features ``x``, default labels ``y`` and a protected group label ``g`` (0/1).

    ``g`` is correlated with income (as in real data) but is never a model feature.
    """
    rng = np.random.default_rng(seed)
    group = (rng.random(n) < 0.4).astype(int)
    income = rng.lognormal(mean=10.6 - 0.15 * group, sigma=0.45, size=n)
    debt = income * rng.beta(2, 5, size=n)
    loan = income * rng.uniform(0.1, 1.2, size=n)
    utilization = rng.beta(2, 3, size=n)
    delinquencies = rng.poisson(0.3 + 1.2 * utilization)
    history = rng.gamma(4, 2.5, size=n)
    employment = rng.gamma(2, 2.5, size=n)
    x = np.column_stack(
        [
            debt / income,
            utilization,
            delinquencies,
            history,
            employment,
            loan / income,
            np.log(income),
        ]
    )
    logit = (
        -3.2
        + 4.0 * x[:, 0]
        + 2.2 * x[:, 1]
        + 0.6 * x[:, 2]
        - 0.08 * x[:, 3]
        - 0.06 * x[:, 4]
        + 1.1 * x[:, 5]
        - 0.35 * (x[:, 6] - 10.5)
    )
    y = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    return x, y, group
