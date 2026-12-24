"""Tests for PulseML v3.0 multi-feature drift audit and 5-project service readiness."""

from pathlib import Path

from fastapi.testclient import TestClient

from mlops_platform.gateway import create_app


def test_v3_multi_feature_audit_and_services() -> None:
    workspace = Path(__file__).resolve().parents[2]
    client = TestClient(create_app(workspace_root=workspace))

    assert "3.0" in client.get("/").text
    assert client.get("/health").json()["version"] == "3.0.0"

    svc = client.get("/v1/services")
    assert svc.status_code == 200
    assert len(svc.json()["services"]) == 5

    audit_ok = client.get("/v1/drift/audit?shift=0.0")
    assert audit_ok.status_code == 200
    assert audit_ok.json()["overall_status"] == "STABLE"

    audit_bad = client.get("/v1/drift/audit?shift=0.25")
    assert audit_bad.status_code == 200
    assert audit_bad.json()["overall_status"] == "DRIFT_ALERT"
    assert len(audit_bad.json()["features"]) == 3
