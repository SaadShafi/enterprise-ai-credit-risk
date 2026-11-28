"""Loader for the Kaggle Credit Risk Dataset (laotse/credit-risk-dataset)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REAL_FEATURES: tuple[str, ...] = (
    "log_income",
    "emp_length",
    "loan_percent_income",
    "loan_int_rate",
    "loan_grade_ordinal",
    "prior_default",
    "cred_hist_length",
    "renter",
)
GRADES = {g: i for i, g in enumerate("ABCDEFG", start=1)}


def load_credit_risk(
    csv: Path, max_rows: int = 0, seed: int = 11
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return features, default labels (1 = default) and a fairness group (1 = age 40+)."""
    df = pd.read_csv(csv)
    df = df[(df["person_age"] >= 18) & (df["person_age"] <= 100)]
    if max_rows and len(df) > max_rows:
        df = df.sample(n=max_rows, random_state=seed)
    for col in ("person_emp_length", "loan_int_rate"):
        df[col] = df[col].fillna(df[col].median())
    x = np.column_stack(
        [
            np.log(df["person_income"].clip(lower=1)),
            df["person_emp_length"].clip(upper=60),
            df["loan_percent_income"],
            df["loan_int_rate"],
            df["loan_grade"].map(GRADES).fillna(4),
            (df["cb_person_default_on_file"] == "Y").astype(float),
            df["cb_person_cred_hist_length"],
            (df["person_home_ownership"] == "RENT").astype(float),
        ]
    ).astype(float)
    y = df["loan_status"].to_numpy(dtype=int)
    group = (df["person_age"] >= 40).to_numpy(dtype=int)
    return x, y, group
