"""Credit-risk endpoints."""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from creditrisk.adapters.strategies.credit_model import trained_model
from creditrisk.ml.data import generate
from creditrisk.ml.fairness import fairness_report
from creditrisk.ml.model import grade


class ApplicationIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    annual_income: float = Field(gt=0, le=1e8)
    total_debt: float = Field(ge=0, le=1e9)
    loan_amount: float = Field(gt=0, le=1e9)
    utilization: float = Field(ge=0, le=1)
    delinquencies_2y: int = Field(ge=0, le=100)
    credit_history_years: float = Field(ge=0, le=80)
    employment_years: float = Field(ge=0, le=60)


class ScoreOut(BaseModel):
    probability_of_default: float
    grade: str
    reason_codes: list[str]
    model: str


@lru_cache(maxsize=1)
def model_report() -> dict[str, object]:
    model = trained_model()
    x, y, group = generate(n=4_000, seed=99)
    approved = (model.probability_of_default(x) < 0.2).astype(int)
    fairness = fairness_report(approved, 1 - y, group)
    return {
        **model.report,
        "fairness": {
            **fairness.__dict__,
            "passes_four_fifths_rule": fairness.passes_four_fifths_rule,
        },
    }


def build_router() -> APIRouter:
    router = APIRouter(prefix="/v1")

    @router.post("/applications/score", response_model=ScoreOut)
    def score(app_in: ApplicationIn) -> ScoreOut:
        model = trained_model()
        row = np.array(
            [
                [
                    app_in.total_debt / app_in.annual_income,
                    app_in.utilization,
                    app_in.delinquencies_2y,
                    app_in.credit_history_years,
                    app_in.employment_years,
                    app_in.loan_amount / app_in.annual_income,
                    math.log(app_in.annual_income),
                ]
            ]
        )
        pd_value = float(model.probability_of_default(row)[0])
        return ScoreOut(
            probability_of_default=round(pd_value, 4),
            grade=grade(pd_value),
            reason_codes=model.reason_codes(row[0]),
            model=model.active,
        )

    @router.get("/model/report")
    def report() -> dict[str, object]:
        return model_report()

    return router
