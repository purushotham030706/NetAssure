"""Tests for Audit inspection and compliance evaluation API endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.core.db import Base, SessionLocal, engine
from app.main import app
from app.models.orm import AuditRunModel, ConfigurationModel, DeviceModel

client = TestClient(app)

# Ensure database tables exist
Base.metadata.create_all(bind=engine)


@pytest.fixture(autouse=True)
def clean_test_db():
    """Clean database before each test run to ensure isolation."""
    db = SessionLocal()
    try:
        db.query(AuditRunModel).delete()
        db.query(ConfigurationModel).delete()
        db.query(DeviceModel).delete()
        db.commit()
    finally:
        db.close()
    yield


def test_audit_list_and_evaluate_workflow():
    """Verify ingestion -> list audits -> evaluate audit -> get results."""
    # 1. Ingest a Cisco config
    with open("sample_configs/cisco/cisco_ios_xe_partial.cfg", "r", encoding="utf-8") as f:
        cisco_text = f.read()

    files = {"file": ("cisco_ios_xe_partial.cfg", cisco_text.encode("utf-8"), "text/plain")}
    res = client.post("/configs", files=files)
    assert res.status_code == 201
    ingest_data = res.json()
    audit_run_id = ingest_data["audit_run_id"]
    config_id = ingest_data["configuration_id"]

    # 2. List audits
    list_res = client.get("/audits")
    assert list_res.status_code == 200
    audits = list_res.json()
    assert len(audits) >= 1
    target_audit = next(a for a in audits if a["id"] == audit_run_id)
    assert target_audit["vendor"] == "cisco"
    assert target_audit["configuration_id"] == config_id

    # 3. Trigger evaluation
    eval_res = client.post(f"/audits/{audit_run_id}/evaluate")
    assert eval_res.status_code == 200
    eval_data = eval_res.json()

    assert eval_data["audit_run_id"] == audit_run_id
    assert eval_data["status"] == "COMPLETED"
    assert eval_data["pipeline_stage"] == "COMPLETED"
    assert eval_data["total_rules"] == 19
    assert eval_data["pass_count"] > 0
    assert eval_data["compliance_score"] >= 0.0
    assert len(eval_data["findings"]) == 19

    # Verify complete evidence chain in findings
    ssh_finding = next(f for f in eval_data["findings"] if f["rule_id"] == "NET-MGMT-002")
    assert ssh_finding["verdict"] == "PASS"
    assert ssh_finding["actual"] == 2
    assert len(ssh_finding["evidence"]) >= 1
    assert "ip ssh version 2" in ssh_finding["evidence"][0]["raw"]
    assert len(ssh_finding["framework_references"]) >= 1

    # 4. GET /audits/{id}/results returns identical structured results
    results_res = client.get(f"/audits/{audit_run_id}/results")
    assert results_res.status_code == 200
    results_data = results_res.json()
    assert results_data["audit_run_id"] == audit_run_id
    assert results_data["status"] == "COMPLETED"
    assert results_data["pass_count"] == eval_data["pass_count"]


def test_audit_evaluation_404_handling():
    """Verify 404 for nonexistent audit run IDs."""
    res_eval = client.post("/audits/nonexistent-audit-id/evaluate")
    assert res_eval.status_code == 404

    res_results = client.get("/audits/nonexistent-audit-id/results")
    assert res_results.status_code == 404
