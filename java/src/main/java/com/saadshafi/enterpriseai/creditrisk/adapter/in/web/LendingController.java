package com.saadshafi.enterpriseai.creditrisk.adapter.in.web;

import com.saadshafi.enterpriseai.creditrisk.domain.lending.LendingPolicy;
import com.saadshafi.enterpriseai.creditrisk.domain.lending.LoanApplication;
import com.saadshafi.enterpriseai.creditrisk.domain.model.CreditRiskRequest;
import com.saadshafi.enterpriseai.creditrisk.domain.model.Prediction;
import com.saadshafi.enterpriseai.creditrisk.domain.port.out.ModelInferencePort;
import jakarta.validation.Valid;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.PositiveOrZero;
import java.util.Map;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Lending decision: model PD from the Python service + Java lending policy. */
@RestController
@RequestMapping("/api/v1/applications")
public class LendingController {

    private final ModelInferencePort inference;
    private final LendingPolicy policy = LendingPolicy.standard();

    public LendingController(ModelInferencePort inference) {
        this.inference = inference;
    }

    @PostMapping("/decide")
    public LendingPolicy.Decision decide(@Valid @RequestBody DecideRequest body) {
        LoanApplication application = new LoanApplication(body.applicationId(), body.annualIncome(),
                body.monthlyDebtPayments(), body.requestedMonthlyPayment());
        Map<String, Double> features = Map.of(
                "dti", application.debtToIncome(),
                "utilization", body.utilization(),
                "delinquencies_2y", body.delinquencies2y(),
                "credit_history_years", body.creditHistoryYears(),
                "employment_years", body.employmentYears(),
                "loan_to_income", body.loanAmount() / body.annualIncome(),
                "income_log", Math.log(body.annualIncome()));
        Prediction prediction = inference.predict(new CreditRiskRequest(body.applicationId(), features));
        return policy.decide(application, prediction.score(), prediction.reasons());
    }

    public record DecideRequest(
            @NotBlank @Pattern(regexp = "[A-Za-z0-9._-]{1,64}") String applicationId,
            @Positive double annualIncome,
            @PositiveOrZero double monthlyDebtPayments,
            @Positive double requestedMonthlyPayment,
            @Positive double loanAmount,
            @DecimalMin("0.0") @DecimalMax("1.0") double utilization,
            @PositiveOrZero double delinquencies2y,
            @PositiveOrZero double creditHistoryYears,
            @PositiveOrZero double employmentYears) {
    }
}
