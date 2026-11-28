package com.saadshafi.enterpriseai.creditrisk.domain.model;

import java.util.List;

/** Outcome returned to callers and written to the audit trail. */
public record CreditRiskResult(
        String subjectId,
        double score,
        RiskLevel riskLevel,
        List<String> reasons,
        String modelVersion) {

    public CreditRiskResult {
        reasons = reasons == null ? List.of() : List.copyOf(reasons);
    }
}
