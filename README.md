# PulseML v3.0 — Model Registry, Promotion Gates & Drift Monitor

> **Unified MLOps control plane** providing automated model promotion gates, multi-feature Population Stability Index (`PSI`) & Kolmogorov-Smirnov (`KS`) drift auditing, Prometheus metrics, and containerized deployment.

---

## Why Use PulseML? (Benefits & Real-World Use)
- **Catches Silent Model Decay Early**: Production ML models degrade when customer behavior or input distributions shift. PulseML quantifies feature and prediction drift with **PSI** (`<0.10` stable, `0.10–0.25` moderate shift, `>=0.25` drift alert) and **KS p-values**.
- **Enforces Production Quality Gates**: Verifies that candidate models meet accuracy, latency, and artifact readiness thresholds before promotion.
- **Production Observability Out of the Box**: Exposes `/health`, `/ready`, and Prometheus `/metrics` (`pulseml_drift_checks_total`, `pulseml_latest_psi`) plus a dark Ops dashboard.

## Tech Stack
`Python 3.12` · `uv` · `FastAPI` · `MLflow` · `SciPy` · `Pandas` · `Prometheus Client` · `Docker Compose` · `pytest` · `ruff`

---

## Local PC Startup Guide

### Prerequisites
- Install [`uv`](https://docs.astral.sh/uv/getting-started/installation/).

### 1. Clone & Install
```bash
git clone https://github.com/VYOM-5894/pulseml-mlops-platform.git
cd pulseml-mlops-platform
uv sync
```

### 2. Launch the MLOps Console
```bash
uv run uvicorn mlops_platform.gateway:app --reload
```
Open **`http://127.0.0.1:8000`** in your browser to inspect model promotion gates, simulate **Multi-Feature PSI Drift** shifts, and view `/metrics` (`http://127.0.0.1:8000/metrics`).

> *(Optional: If you also clone the sibling portfolio repos into the same parent folder alongside `pulseml-mlops-platform`, `/v1/registry` and `/v1/services` detect their trained artifacts automatically.)*

### 3. Run Tests & Linter
```bash
uv run ruff check src tests && uv run pytest -v
```

### Docker / Compose Option
```bash
docker compose up --build
```
