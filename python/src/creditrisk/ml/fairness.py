"""Group fairness metrics for binary decisions."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class FairnessReport:
    approval_rate_group0: float
    approval_rate_group1: float
    demographic_parity_difference: float
    equal_opportunity_difference: float
    disparate_impact_ratio: float

    @property
    def passes_four_fifths_rule(self) -> bool:
        return self.disparate_impact_ratio >= 0.8


def fairness_report(approved: np.ndarray, repaid: np.ndarray, group: np.ndarray) -> FairnessReport:
    """``approved``: 1 if approved; ``repaid``: 1 if the applicant did not default."""
    if not (len(approved) == len(repaid) == len(group)):
        raise ValueError("arrays must have equal length")
    rates = []
    tprs = []
    for g in (0, 1):
        mask = group == g
        if not mask.any():
            raise ValueError("both groups must be present")
        rates.append(float(approved[mask].mean()))
        good = mask & (repaid == 1)
        tprs.append(float(approved[good].mean()) if good.any() else 0.0)
    low, high = sorted(rates)
    return FairnessReport(
        approval_rate_group0=rates[0],
        approval_rate_group1=rates[1],
        demographic_parity_difference=abs(rates[0] - rates[1]),
        equal_opportunity_difference=abs(tprs[0] - tprs[1]),
        disparate_impact_ratio=low / high if high > 0 else 1.0,
    )
