# 2. Architecture walkthrough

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

## Why two languages?

Python owns what it is best at: logistic regression baseline and gradient boosting, probability calibration and fairness checks (Fairlearn), streamlit monitoring dashboard.
Java owns the enterprise side: loan-application API that calls the scoring service, decision audit and adverse-action reason codes.
The boundary is a versioned HTTP contract (`POST /v1/predict`), recorded in
[ADR 0001](../adr/0001-polyglot-java-python.md).

## Hexagonal architecture in the Java service

| Package | Role | May depend on |
| --- | --- | --- |
| `domain.model`, `domain.policy` | Business rules, immutable records | Nothing outside the JDK |
| `domain.port.in` / `domain.port.out` | Interfaces the core offers and needs | Domain only |
| `application` | Use cases (`CreditRiskService`) | Domain only |
| `adapter.in.web` | REST controller and DTOs | Application, domain, Spring |
| `adapter.out.ml`, `adapter.out.audit` | Python client, audit trail | Domain, Spring |
| `config` | Composition root and security | Everything |

`ArchitectureTest` (ArchUnit) fails the build if the domain or application layer imports
Spring or an adapter. The rule is enforced, not just documented.

## Design patterns used in this project

- Template Method (training pipeline)
- Strategy (model choice)
- Facade (scoring API)
- Repository

In the starter code you can already see: **Adapter** (`PythonModelClient`), **Strategy**
(`RiskPolicy`, `ModelStrategy`), **Circuit Breaker** (Resilience4j), **Facade** (the use case),
**Dependency Injection** via the composition root, and **DTO** separation at the API edge.

## System design

Batch training with an online scoring API; model registry with promotion gates on AUC, calibration and fairness metrics.

**Big data:** Not needed: datasets fit in memory.

Next: [the Python model service](03-python-model-service.md).
