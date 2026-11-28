package com.saadshafi.enterpriseai.creditrisk.domain.port.out;

import com.saadshafi.enterpriseai.creditrisk.domain.model.Prediction;
import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskRequest;

/** Outbound port (driven side): any model runtime (Python service, ONNX, DJL) can implement it. */
@FunctionalInterface
public interface ModelInferencePort {

    Prediction predict(CreditRiskRequest request);
}
