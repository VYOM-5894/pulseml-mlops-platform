"""Tests for PulseML: promotion gates, PSI drift alerts, Prometheus metrics & UI."""

from pathlib import Path

from fastapi.testclient import TestClient

from mlops_platform.drift import run_drift_check
from mlops_platform.gateway import create_app


def test_psi_drift_detection_thresholds() -> None:
    stable = run_drift_check(shift=0.0)
    assert stable["status"] == "STABLE"
    assert stable["psi"] < 0.10

    alert = run_drift_check(shift=0.20)
    assert alert["status"] == "DRIFT_ALERT"
    assert alert["psi"] >= 0.25


def test_gateway_registry_drift_and_metrics() -> None:
    workspace = Path(__file__).resolve().parents[2]
    client = TestClient(create_app(workspace_root=workspace))

    assert client.get("/").status_code == 200
    assert client.get("/ready").json()["ready"] is True

    reg = client.get("/v1/registry")
    assert reg.status_code == 200
    assert reg.json()["total"] == 4

    drift = client.get("/v1/drift/check?shift=0.18")
    assert drift.status_code == 200
    assert drift.json()["psi"] > 0.10

    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert "pulseml_drift_checks_total" in metrics.text
