# Credit-Risk Scoring

[![Java CI](https://github.com/SaadShafi/enterprise-ai-credit-risk/actions/workflows/java-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-credit-risk/actions/workflows/java-ci.yml) [![Python CI](https://github.com/SaadShafi/enterprise-ai-credit-risk/actions/workflows/python-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-credit-risk/actions/workflows/python-ci.yml) [![CodeQL](https://github.com/SaadShafi/enterprise-ai-credit-risk/actions/workflows/codeql.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-credit-risk/actions/workflows/codeql.yml) ![License](https://img.shields.io/badge/license-Apache--2.0-blue) ![Java](https://img.shields.io/badge/Java-21-orange) ![Python](https://img.shields.io/badge/Python-3.12-blue)

> **Project 2 of 16** in [**Enterprise AI Lab**](https://github.com/SaadShafi/enterprise-ai-lab): open-source, production-grade AI in Java + Python.
> Category: **Machine Learning** - Lead language: **Python**

Calibrated, fair and explainable credit-risk scoring (probability of default) behind an auditable loan-decision API.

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


## Architecture

```mermaid
flowchart LR
    client["Client / upstream system"] -->|HTTPS + OAuth2 JWT| api
    subgraph java["Java 21 - Spring Boot (hexagonal)"]
        api["REST adapter<br/>/api/v1/applications"] --> uc["Use case<br/>CreditRiskService"]
        uc --> policy["RiskPolicy<br/>(domain)"]
        uc --> audit["Audit adapter<br/>(masked)"]
        uc --> mlc["ML client adapter<br/>circuit breaker"]
    end
    subgraph py["Python 3.12 - FastAPI (clean architecture)"]
        ep["/v1/predict<br/>service token"] --> svc["PredictionService"] --> strat["ModelStrategy<br/>baseline, then trained model"]
    end
    mlc -->|REST, X-Service-Token| ep
```

| | Java (enterprise) | Python (AI) |
| --- | --- | --- |
| Role | Loan-application API that calls the scoring service<br/>Decision audit and adverse-action reason codes | Logistic regression baseline and gradient boosting<br/>Probability calibration and fairness checks (Fairlearn)<br/>Streamlit monitoring dashboard |
| Framework | Spring Boot 3, Java 21 | FastAPI, Python 3.12 |
| Architecture | Hexagonal (ports and adapters), enforced by ArchUnit | Clean architecture |

**Target stack:** scikit-learn, LightGBM, Optuna, MLflow, FastAPI, PostgreSQL, Streamlit

**Design patterns:** Template Method (training pipeline), Strategy (model choice), Facade (scoring API), Repository

**System design:** Batch training with an online scoring API; model registry with promotion gates on AUC, calibration and fairness metrics.

**Big data:** Not needed: datasets fit in memory.

## Quick start

```bash
git clone https://github.com/SaadShafi/enterprise-ai-credit-risk.git && cd enterprise-ai-credit-risk

# Python model service
cd python && uv sync && uv run pytest
ML_ENVIRONMENT=dev uv run uvicorn creditrisk.main:app --reload   # http://localhost:8000/docs

# Java enterprise service (new terminal)
cd java && ./gradlew test bootRun                                  # http://localhost:8080

# Or the whole stack
cp .env.example .env && docker compose up --build
```

## Security

Security is a prerequisite here, not an afterthought:

- OAuth2/OIDC JWT with the `ai.analyze` scope, deny-by-default authorisation
- Validation at every boundary, request size limits, no internal errors leaked
- Service-to-service token (constant-time check); the service refuses to start without secrets outside dev
- Fail-safe circuit breaker: a model outage routes cases to manual review, never auto-approves
- Masked identifiers in the audit trail; non-root, minimal container images
- CodeQL, Dependabot, dependency review and pip-audit on every change

Project focus: Bias and fairness reporting; Model card; Protected-attribute handling.
See the [threat model](docs/security/threat-model.md) and [SECURITY.md](SECURITY.md).

## Tutorial

A step-by-step tutorial lives in [`docs/`](docs/index.md) (MkDocs Material):
[setup](docs/tutorial/01-setup.md) - [architecture](docs/tutorial/02-architecture.md) -
[Python service](docs/tutorial/03-python-model-service.md) - [Java service](docs/tutorial/04-java-service.md) -
[security](docs/tutorial/05-security.md) - [deploy and extend](docs/tutorial/06-deploy-and-extend.md)

```bash
pip install mkdocs-material && mkdocs serve   # http://localhost:8000
```

## Repository layout

```text
java/      Spring Boot service (domain, application, adapter, config)
python/    FastAPI model service (domain, application, adapters)
docs/      Tutorial, system design, ADRs, threat model, model card
.github/   CI (Java, Python, CodeQL, docs, dependency review), Dependabot, templates
```

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[Apache License 2.0](LICENSE). Built by [Muhammad Saad Shafi](https://saadshafi.com) as part of [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab).
