# Features and API

## What's implemented

- **Synthetic applicant generator** (`ml/data.py`): income, debt, utilisation, delinquencies, history and employment, with a known default process. It also includes a protected attribute that is **never used as a feature** and is used only for fairness auditing
- **Champion / challenger models** (`ml/model.py`): a scaled logistic regression (champion, explainable) and an isotonic-calibrated gradient-boosting challenger. The challenger is promoted only if it beats the champion on AUC and its Brier score is no worse
- **Metrics**: ROC-AUC, KS statistic and Brier score (calibration)
- **Reason codes**: logistic-regression contributions are mapped to adverse-action reason codes, such as `R01 High debt-to-income ratio`
- **Fairness audit** (`ml/fairness.py`): demographic parity difference, equal opportunity difference and the disparate impact ratio (four-fifths rule)
- **Risk grades** A-E from probability of default
- **Java lending policy**: affordability (DTI) hard rule plus PD thresholds, giving APPROVE / REFER / DECLINE with reason codes for adverse-action notices

## API

| Method | Path | Service | Purpose |
| --- | --- | --- | --- |
| POST | `/api/v1/applications/decide` | Java | Lending decision with reason codes |
| POST | `/v1/applications/score` | Python | Probability of default, grade and reason codes |
| GET | `/v1/model/report` | Python | Model metrics, champion choice and fairness report |
