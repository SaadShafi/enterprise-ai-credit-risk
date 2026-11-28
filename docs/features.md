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
- **Real data from Kaggle**: a loader for the Credit Risk Dataset (`ml/credit_risk_data.py`). It does median imputation, ordinal loan grades and a renter flag. Age is used **only** for the fairness audit (applicants aged 40+ vs under 40) and never as a model feature. The training CLI reports AUC, KS, Brier and four-fifths-rule fairness on the real data

## Train on real Kaggle data

**Run it in the browser:** the public Kaggle notebook [Fair and Calibrated Credit-Risk Scoring](https://www.kaggle.com/code/saadshafi/fair-and-calibrated-credit-risk-scoring) trains on the real data with this
repository's code and shows the results. Its source is in the `notebooks/` folder.

The tests and demos use built-in synthetic data, so everything runs offline. To train on the
real Kaggle dataset [`laotse/credit-risk-dataset`](https://www.kaggle.com/datasets/laotse/credit-risk-dataset):

**In GitHub Actions (no setup on your machine)**
1. On kaggle.com open **Settings, API, Create New Token** (downloads `kaggle.json`).
2. In this repository open **Settings, Secrets and variables, Actions** and add `KAGGLE_USERNAME`
   and `KAGGLE_KEY` from that file.
3. Open **Actions, Train on Kaggle data, Run workflow**. Metrics appear in the run summary and the
   trained model is attached as an artifact.

**Locally**
```bash
cd python
uv sync --group data            # installs the Kaggle client
uv run python -m creditrisk.ml.train --source kaggle --download --data data/raw --metrics metrics.json
```
