package com.saadshafi.enterpriseai.creditrisk.domain.lending;

/** A loan application as seen by the lending policy. */
public record LoanApplication(String applicationId, double annualIncome, double monthlyDebtPayments,
        double requestedMonthlyPayment) {

    public LoanApplication {
        if (applicationId == null || applicationId.isBlank()) {
            throw new IllegalArgumentException("applicationId is required");
        }
        if (annualIncome <= 0 || monthlyDebtPayments < 0 || requestedMonthlyPayment <= 0) {
            throw new IllegalArgumentException("income and payment must be positive");
        }
    }

    /** Debt-to-income ratio including the new loan's payment. */
    public double debtToIncome() {
        return (monthlyDebtPayments + requestedMonthlyPayment) / (annualIncome / 12.0);
    }
}
