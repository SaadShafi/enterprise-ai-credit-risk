package com.saadshafi.enterpriseai.creditrisk.domain.lending;

import java.util.ArrayList;
import java.util.List;

/**
 * Lending decision policy: an affordability hard rule (maximum DTI) plus probability-of-default
 * thresholds. Every DECLINE carries reason codes for the adverse-action notice.
 */
public final class LendingPolicy {

    public enum Outcome { APPROVE, REFER, DECLINE }

    public record Decision(Outcome outcome, double probabilityOfDefault, double debtToIncome,
            List<String> reasonCodes) {
    }

    private final double maxDti;
    private final double approveBelowPd;
    private final double declineAbovePd;

    public LendingPolicy(double maxDti, double approveBelowPd, double declineAbovePd) {
        if (maxDti <= 0 || approveBelowPd <= 0 || approveBelowPd >= declineAbovePd || declineAbovePd > 1) {
            throw new IllegalArgumentException("invalid policy thresholds");
        }
        this.maxDti = maxDti;
        this.approveBelowPd = approveBelowPd;
        this.declineAbovePd = declineAbovePd;
    }

    public static LendingPolicy standard() {
        return new LendingPolicy(0.45, 0.10, 0.30);
    }

    public Decision decide(LoanApplication application, double probabilityOfDefault, List<String> modelReasons) {
        double dti = application.debtToIncome();
        List<String> reasons = new ArrayList<>();
        if (dti > maxDti) {
            reasons.add("R10 Debt-to-income above policy maximum");
            reasons.addAll(modelReasons);
            return new Decision(Outcome.DECLINE, probabilityOfDefault, dti, List.copyOf(reasons));
        }
        if (probabilityOfDefault >= declineAbovePd) {
            reasons.addAll(modelReasons);
            return new Decision(Outcome.DECLINE, probabilityOfDefault, dti, List.copyOf(reasons));
        }
        Outcome outcome = probabilityOfDefault < approveBelowPd ? Outcome.APPROVE : Outcome.REFER;
        if (outcome == Outcome.REFER) {
            reasons.addAll(modelReasons);
        }
        return new Decision(outcome, probabilityOfDefault, dti, List.copyOf(reasons));
    }
}
