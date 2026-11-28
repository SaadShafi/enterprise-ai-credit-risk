"""ModelStrategy adapter for the credit model."""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from creditrisk.domain.models import AnalysisRequest, Prediction
from creditrisk.ml.data import FEATURES, generate
from creditrisk.ml.model import CreditModel


@lru_cache(maxsize=1)
def trained_model() -> CreditModel:
    x, y, _ = generate(n=8_000)
    return CreditModel.train(x, y)


class CreditModelStrategy:
    def __init__(self, model: CreditModel) -> None:
        self._model = model

    @property
    def version(self) -> str:
        return f"credit-{self._model.active}-1.0.0"

    def predict(self, request: AnalysisRequest) -> Prediction:
        row = np.array([[float(request.features.get(f, 0.0)) for f in FEATURES]])
        pd_value = float(self._model.probability_of_default(row)[0])
        return Prediction(
            score=min(max(pd_value, 0.0), 1.0),
            reasons=tuple(self._model.reason_codes(row[0])),
            model_version=self.version,
        )
