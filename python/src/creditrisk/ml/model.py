"""Champion/challenger credit models with calibration and reason codes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from creditrisk.ml.data import FEATURES

REASON_CODES: dict[str, str] = {
    "dti": "R01 High debt-to-income ratio",
    "utilization": "R02 High revolving credit utilisation",
    "delinquencies_2y": "R03 Recent delinquencies",
    "credit_history_years": "R04 Short credit history",
    "employment_years": "R05 Short employment history",
    "loan_to_income": "R06 Loan amount high relative to income",
    "income_log": "R07 Insufficient income",
    "loan_percent_income": "R06 Loan amount high relative to income",
    "loan_int_rate": "R08 High interest rate for the risk grade",
    "loan_grade_ordinal": "R09 Weak loan grade",
    "prior_default": "R03 Previous default on file",
    "cred_hist_length": "R04 Short credit history",
    "emp_length": "R05 Short employment history",
    "renter": "R11 No home ownership",
    "log_income": "R07 Insufficient income",
}

GRADES = ((0.05, "A"), (0.10, "B"), (0.20, "C"), (0.35, "D"), (1.01, "E"))


def grade(pd_value: float) -> str:
    return next(label for limit, label in GRADES if pd_value < limit)


def ks_statistic(y: np.ndarray, scores: np.ndarray) -> float:
    fpr, tpr, _ = roc_curve(y, scores)
    return float(np.max(tpr - fpr))


@dataclass
class CreditModel:
    champion: Any = None
    challenger: Any = None
    active: str = "champion"
    report: dict[str, float | str] = field(default_factory=dict)
    feature_names: tuple[str, ...] = FEATURES

    @classmethod
    def train(
        cls, x: np.ndarray, y: np.ndarray, seed: int = 11, feature_names: tuple[str, ...] = FEATURES
    ) -> CreditModel:
        x_tr, x_val, y_tr, y_val = train_test_split(
            x, y, test_size=0.3, stratify=y, random_state=seed
        )
        champion = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
        champion.fit(x_tr, y_tr)
        challenger = CalibratedClassifierCV(
            HistGradientBoostingClassifier(max_iter=150, random_state=seed),
            method="isotonic",
            cv=3,
        )
        challenger.fit(x_tr, y_tr)
        p_champ = champion.predict_proba(x_val)[:, 1]
        p_chall = challenger.predict_proba(x_val)[:, 1]
        auc_champ, auc_chall = roc_auc_score(y_val, p_champ), roc_auc_score(y_val, p_chall)
        brier_champ = brier_score_loss(y_val, p_champ)
        brier_chall = brier_score_loss(y_val, p_chall)
        promote = auc_chall > auc_champ + 0.005 and brier_chall <= brier_champ
        best = p_chall if promote else p_champ
        model = cls(
            champion=champion,
            challenger=challenger,
            active="challenger" if promote else "champion",
            feature_names=feature_names,
        )
        model.report = {
            "active_model": model.active,
            "auc_champion": round(float(auc_champ), 4),
            "auc_challenger": round(float(auc_chall), 4),
            "brier_champion": round(float(brier_champ), 4),
            "brier_challenger": round(float(brier_chall), 4),
            "ks": round(ks_statistic(y_val, best), 4),
            "default_rate": round(float(y.mean()), 4),
        }
        return model

    def probability_of_default(self, x: np.ndarray) -> np.ndarray:
        estimator = self.challenger if self.active == "challenger" else self.champion
        if estimator is None:
            raise RuntimeError("model is not trained")
        return np.asarray(estimator.predict_proba(x)[:, 1], dtype=float)

    def reason_codes(self, row: np.ndarray, top_k: int = 3) -> list[str]:
        """Adverse-action reasons from the explainable champion (contribution vs. average)."""
        scaler = self.champion.named_steps["standardscaler"]
        coefs = self.champion.named_steps["logisticregression"].coef_[0]
        contributions = coefs * scaler.transform(row.reshape(1, -1))[0]
        order = np.argsort(-contributions)
        names = self.feature_names
        return [
            REASON_CODES.get(names[i], f"R99 {names[i]}")
            for i in order[:top_k]
            if contributions[i] > 0
        ]
