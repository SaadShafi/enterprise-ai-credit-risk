package com.saadshafi.enterpriseai.creditrisk.domain.lending;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.List;
import org.junit.jupiter.api.Test;

class LendingPolicyTest {

    private final LendingPolicy policy = LendingPolicy.standard();
    private final LoanApplication affordable = new LoanApplication("a1", 120_000, 500, 800);

    @Test
    void approvesLowRiskAffordableLoans() {
        assertThat(policy.decide(affordable, 0.03, List.of("R02")).outcome())
                .isEqualTo(LendingPolicy.Outcome.APPROVE);
    }

    @Test
    void refersMediumRiskWithReasons() {
        var decision = policy.decide(affordable, 0.2, List.of("R02 High revolving credit utilisation"));
        assertThat(decision.outcome()).isEqualTo(LendingPolicy.Outcome.REFER);
        assertThat(decision.reasonCodes()).isNotEmpty();
    }

    @Test
    void declinesUnaffordableLoansEvenWithLowRisk() {
        var unaffordable = new LoanApplication("a2", 24_000, 900, 500);
        var decision = policy.decide(unaffordable, 0.01, List.of());
        assertThat(decision.outcome()).isEqualTo(LendingPolicy.Outcome.DECLINE);
        assertThat(decision.reasonCodes()).first().asString().startsWith("R10");
    }

    @Test
    void rejectsInvalidThresholds() {
        assertThatThrownBy(() -> new LendingPolicy(0.4, 0.5, 0.3)).isInstanceOf(IllegalArgumentException.class);
    }
}
