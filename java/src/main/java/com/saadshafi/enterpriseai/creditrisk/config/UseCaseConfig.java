package com.saadshafi.enterpriseai.creditrisk.config;

import com.saadshafi.enterpriseai.creditrisk.application.CreditRiskService;
import com.saadshafi.enterpriseai.creditrisk.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.creditrisk.domain.port.in.AnalyzeCreditRiskUseCase;
import com.saadshafi.enterpriseai.creditrisk.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.creditrisk.domain.port.out.ModelInferencePort;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Composition root: wires framework-free use cases to their adapters. */
@Configuration
public class UseCaseConfig {

    @Bean
    RiskPolicy riskPolicy(
            @Value("${risk.medium-threshold:0.5}") double medium,
            @Value("${risk.high-threshold:0.8}") double high) {
        return new RiskPolicy(medium, high);
    }

    @Bean
    AnalyzeCreditRiskUseCase analyzeCreditRiskUseCase(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        return new CreditRiskService(inference, audit, policy);
    }
}
