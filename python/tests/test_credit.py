import numpy as np
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from creditrisk.adapters.api.app import create_app
from creditrisk.adapters.strategies.credit_model import trained_model
from creditrisk.config import Settings
from creditrisk.ml.fairness import fairness_report
from creditrisk.ml.model import CreditModel, grade

TOKEN = "c" * 40
H = {"X-Service-Token": TOKEN}


def client() -> TestClient:
    return TestClient(create_app(Settings(environment="test", service_token=SecretStr(TOKEN))))


def test_model_quality_gates() -> None:
    report = trained_model().report
    assert report["active_model"] in {"champion", "challenger"}
    assert float(report["auc_champion"]) > 0.7
    assert float(report["ks"]) > 0.3


def test_grades_are_monotonic() -> None:
    assert [grade(p) for p in (0.01, 0.07, 0.15, 0.3, 0.9)] == ["A", "B", "C", "D", "E"]


def test_fairness_metrics() -> None:
    approved = np.array([1, 1, 0, 0, 1, 0])
    repaid = np.array([1, 1, 1, 0, 1, 1])
    group = np.array([0, 0, 0, 1, 1, 1])
    report = fairness_report(approved, repaid, group)
    assert report.demographic_parity_difference == pytest.approx(1 / 3)
    assert report.disparate_impact_ratio == pytest.approx(0.5)
    assert not report.passes_four_fifths_rule
    with pytest.raises(ValueError):
        fairness_report(approved, repaid, np.zeros(6))


def test_untrained_model_refuses() -> None:
    with pytest.raises(RuntimeError):
        CreditModel().probability_of_default(np.zeros((1, 7)))


def test_risky_applicant_gets_reason_codes() -> None:
    risky = {
        "annual_income": 30_000,
        "total_debt": 21_000,
        "loan_amount": 40_000,
        "utilization": 0.95,
        "delinquencies_2y": 4,
        "credit_history_years": 1,
        "employment_years": 0.5,
    }
    safe = {
        **risky,
        "total_debt": 1_000,
        "loan_amount": 5_000,
        "utilization": 0.1,
        "delinquencies_2y": 0,
        "credit_history_years": 15,
        "employment_years": 10,
        "annual_income": 120_000,
    }
    r = client().post("/v1/applications/score", json=risky, headers=H).json()
    s = client().post("/v1/applications/score", json=safe, headers=H).json()
    assert r["probability_of_default"] > s["probability_of_default"]
    assert r["grade"] > s["grade"]
    assert "R01 High debt-to-income ratio" in r["reason_codes"]


def test_report_includes_fairness() -> None:
    body = client().get("/v1/model/report", headers=H).json()
    assert "disparate_impact_ratio" in body["fairness"]
