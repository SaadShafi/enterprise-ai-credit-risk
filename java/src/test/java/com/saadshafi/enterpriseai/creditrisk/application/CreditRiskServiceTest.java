package com.saadshafi.enterpriseai.creditrisk.application;

import static org.assertj.core.api.Assertions.assertThat;

import com.saadshafi.enterpriseai.creditrisk.domain.model.Prediction;
import com.saadshafi.enterpriseai.creditrisk.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskRequest;
import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskResult;
import com.saadshafi.enterpriseai.creditrisk.domain.policy.RiskPolicy;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class CreditRiskServiceTest {

    private final List<CreditRiskResult> audited = new ArrayList<>();

    private CreditRiskService serviceReturning(double score) {
        return new CreditRiskService(
                request -> new Prediction(score, List.of("feature_a"), "test-1"),
                (request, result) -> audited.add(result),
                new RiskPolicy(0.5, 0.8));
    }

    @Test
    void classifiesHighScoresAsHighRiskAndAuditsTheDecision() {
        CreditRiskResult result = serviceReturning(0.93).analyze(new CreditRiskRequest("abc-123", Map.of("amount", 950.0)));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(result.modelVersion()).isEqualTo("test-1");
        assertThat(audited).containsExactly(result);
    }

    @Test
    void classifiesLowScoresAsLowRisk() {
        CreditRiskResult result = serviceReturning(0.1).analyze(new CreditRiskRequest("abc-123", Map.of()));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.LOW);
    }
}
