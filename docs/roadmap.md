# Next steps: Credit-Risk Scoring

The core of this project is implemented and tested (see [Features and API](features.md)).
These are the production upgrades planned next:

- [ ] Train on the full public dataset (Home Credit Default Risk, Telco Customer Churn) and publish metrics in the model card
- [ ] Target architecture at scale: Batch training with an online scoring API; model registry with promotion gates on AUC, calibration and fairness metrics.
- [ ] Observability: OpenTelemetry traces, Grafana dashboards, load-test results
- [ ] Hardening: rate limiting, signed model artifacts, SBOM and signed releases
- [ ] Demo video and a hosted live demo

## Target stack

- scikit-learn
- LightGBM
- Optuna
- MLflow
- FastAPI
- PostgreSQL
- Streamlit
