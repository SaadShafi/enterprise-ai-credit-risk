package com.saadshafi.enterpriseai.creditrisk.domain.port.in;

import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskRequest;
import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskResult;

/** Inbound port (driving side): what the outside world can ask this service to do. */
public interface AnalyzeCreditRiskUseCase {

    CreditRiskResult analyze(CreditRiskRequest request);
}
