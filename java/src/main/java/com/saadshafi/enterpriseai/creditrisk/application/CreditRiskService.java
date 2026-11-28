package com.saadshafi.enterpriseai.creditrisk.application;

import com.saadshafi.enterpriseai.creditrisk.domain.model.Prediction;
import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskRequest;
import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskResult;
import com.saadshafi.enterpriseai.creditrisk.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.creditrisk.domain.port.in.AnalyzeCreditRiskUseCase;
import com.saadshafi.enterpriseai.creditrisk.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.creditrisk.domain.port.out.ModelInferencePort;
import java.util.Objects;

/**
 * Application service (use case). Framework-free: it only knows ports, which keeps it
 * testable without Spring and lets adapters be swapped (Adapter + Strategy patterns).
 */
public final class CreditRiskService implements AnalyzeCreditRiskUseCase {

    private final ModelInferencePort inference;
    private final AuditPort audit;
    private final RiskPolicy policy;

    public CreditRiskService(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        this.inference = Objects.requireNonNull(inference);
        this.audit = Objects.requireNonNull(audit);
        this.policy = Objects.requireNonNull(policy);
    }

    @Override
    public CreditRiskResult analyze(CreditRiskRequest request) {
        Prediction prediction = inference.predict(request);
        CreditRiskResult result = new CreditRiskResult(
                request.subjectId(),
                prediction.score(),
                policy.classify(prediction.score()),
                prediction.reasons(),
                prediction.modelVersion());
        audit.record(request, result);
        return result;
    }
}
