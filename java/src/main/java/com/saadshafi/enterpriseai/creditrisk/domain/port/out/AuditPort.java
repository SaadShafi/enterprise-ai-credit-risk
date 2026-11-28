package com.saadshafi.enterpriseai.creditrisk.domain.port.out;

import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskRequest;
import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskResult;

/** Outbound port for the audit trail (log, database or event store). */
@FunctionalInterface
public interface AuditPort {

    void record(CreditRiskRequest request, CreditRiskResult result);
}
