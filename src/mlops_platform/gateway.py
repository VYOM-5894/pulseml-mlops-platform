"""PulseML Unified FastAPI Gateway: registry gates, PSI drift & Prometheus metrics."""

import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, generate_latest

from mlops_platform.drift import run_drift_check, run_multi_feature_drift
from mlops_platform.registry import evaluate_promotion_gates

STATIC_DIR = Path(__file__).resolve().parent / "static"
DEFAULT_WORKSPACE = Path(os.getenv("PULSEML_WORKSPACE", "..")).resolve()

DRIFT_CHECKS = Counter("pulseml_drift_checks_total", "Total drift checks executed")
LATEST_PSI = Gauge("pulseml_latest_psi", "Latest measured PSI drift score")


def create_app(workspace_root: Path | None = None) -> FastAPI:
    root = Path(workspace_root) if workspace_root is not None else DEFAULT_WORKSPACE
    app = FastAPI(title="PulseML MLOps Platform", version="3.0.0")
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def serve_ui() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "version": "3.0.0", "workspace": str(root)}

    @app.get("/v1/services")
    def list_services() -> dict[str, Any]:
        projects = [
            "01-tabular-ml",
            "02-computer-vision",
            "03-nlp-rag-llm",
            "04-genai-agents",
            "05-mlops-capstone",
        ]
        services = [
            {
                "name": p,
                "configured": (root / p / "pyproject.toml").exists(),
                "docker_ready": (root / p / "Dockerfile").exists(),
            }
            for p in projects
        ]
        return {"services": services}

    @app.get("/ready")
    def ready() -> dict[str, Any]:
        return {"ready": True}

    @app.get("/metrics")
    def metrics() -> PlainTextResponse:
        return PlainTextResponse(generate_latest().decode("utf-8"), media_type=CONTENT_TYPE_LATEST)

    @app.get("/v1/registry")
    def registry_status() -> dict[str, Any]:
        gates = evaluate_promotion_gates(root)
        promoted = sum(1 for g in gates if g["status"] == "PROMOTED")
        return {"promoted_count": promoted, "total": len(gates), "models": gates}

    @app.get("/v1/drift/check")
    def drift_check(shift: float = Query(default=0.0, ge=0.0, le=0.5)) -> dict[str, Any]:
        DRIFT_CHECKS.inc()
        report = run_drift_check(shift=shift)
        LATEST_PSI.set(report["psi"])
        return report

    @app.get("/v1/drift/audit")
    def drift_audit(shift: float = Query(default=0.0, ge=0.0, le=0.5)) -> dict[str, Any]:
        DRIFT_CHECKS.inc()
        audit = run_multi_feature_drift(shift=shift)
        LATEST_PSI.set(audit["max_psi"])
        return audit

    return app


app = create_app()
