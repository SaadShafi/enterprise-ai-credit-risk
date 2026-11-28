from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from creditrisk.ml import train as train_mod
from creditrisk.ml.credit_risk_data import REAL_FEATURES, load_credit_risk


def write_credit_csv(folder: Path, n: int = 3_000, seed: int = 1) -> Path:
    """Exact schema of the Kaggle Credit Risk Dataset."""
    rng = np.random.default_rng(seed)
    grade = rng.choice(list("ABCDEFG"), n, p=[0.3, 0.3, 0.2, 0.1, 0.05, 0.03, 0.02])
    pct = rng.uniform(0.02, 0.6, n)
    prior = rng.choice(["Y", "N"], n, p=[0.2, 0.8])
    risk = -3 + 4 * pct + 0.4 * (np.array([ord(g) - 64 for g in grade])) + 0.8 * (prior == "Y")
    df = pd.DataFrame(
        {
            "person_age": rng.integers(20, 70, n),
            "person_income": rng.integers(10_000, 200_000, n),
            "person_home_ownership": rng.choice(["RENT", "OWN", "MORTGAGE", "OTHER"], n),
            "person_emp_length": np.where(rng.random(n) < 0.03, np.nan, rng.integers(0, 30, n)),
            "loan_intent": rng.choice(["EDUCATION", "MEDICAL", "VENTURE", "PERSONAL"], n),
            "loan_grade": grade,
            "loan_amnt": rng.integers(500, 35_000, n),
            "loan_int_rate": np.where(rng.random(n) < 0.1, np.nan, rng.uniform(5, 23, n)),
            "loan_status": (rng.random(n) < 1 / (1 + np.exp(-risk))).astype(int),
            "loan_percent_income": pct.round(2),
            "cb_person_default_on_file": prior,
            "cb_person_cred_hist_length": rng.integers(2, 30, n),
        }
    )
    df.loc[0, "person_age"] = 144  # the real file contains impossible ages
    path = folder / "credit_risk_dataset.csv"
    df.to_csv(path, index=False)
    return path


def test_loader_cleans_and_maps(tmp_path: Path) -> None:
    x, _, group = load_credit_risk(write_credit_csv(tmp_path))
    assert x.shape == (2_999, len(REAL_FEATURES))
    assert not np.isnan(x).any()
    assert set(np.unique(group)) == {0, 1}
    sampled, _, _ = load_credit_risk(write_credit_csv(tmp_path), max_rows=500)
    assert len(sampled) == 500


def test_cli_on_kaggle_schema(tmp_path: Path) -> None:
    write_credit_csv(tmp_path)
    metrics = tmp_path / "m.json"
    result = train_mod.main(
        ["--source", "kaggle", "--data", str(tmp_path), "--metrics", str(metrics)]
    )
    assert metrics.exists()
    assert float(result["model"]["auc_champion"]) > 0.6  # type: ignore[index]
    assert "disparate_impact_ratio" in result["fairness"]  # type: ignore[operator]
    assert all(not c.startswith("R99") for c in result["example_reason_codes"])  # type: ignore[union-attr]


def test_cli_synthetic_and_missing(tmp_path: Path) -> None:
    assert train_mod.main(["--rows", "3000"])["source"] == "synthetic"
    with pytest.raises(FileNotFoundError):
        train_mod.find_csv(tmp_path)
