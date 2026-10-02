import pytest
from fastapi.testclient import TestClient
from app.main import app

from app.core.db import SessionLocal, Base, engine
from app.models.orm import AuditRunModel, ConfigurationModel, DeviceModel

client = TestClient(app)
Base.metadata.create_all(bind=engine)

@pytest.fixture(autouse=True)
def clean_test_db():
    db = SessionLocal()
    try:
        db.query(AuditRunModel).delete()
        db.query(ConfigurationModel).delete()
        db.query(DeviceModel).delete()
        db.commit()
    finally:
        db.close()
    yield

def test_get_evidence_chain_integration():
    """Test retrieving full evidence chain for an existing finding."""
    # Note: Requires an existing audit run with a known finding ID.
    # We will upload a config, run evaluation, and fetch evidence.
    
    # 1. Upload
    config_text = "hostname test-rtr\nip ssh version 1\nline vty 0 15\n transport input telnet\n"
    response = client.post("/configs", data={"text": config_text, "vendor": "cisco_iosxe"})
    assert response.status_code == 201
    audit_run_id = response.json()["audit_run_id"]
    
    # 2. Evaluate
    eval_resp = client.post(f"/audits/{audit_run_id}/evaluate")
    assert eval_resp.status_code == 200
    results = eval_resp.json()
    
    # Find a FAIL finding
    failing = next((f for f in results["findings"] if f["verdict"] == "FAIL"), None)
    assert failing is not None
    
    # 3. Get Evidence Chain
    ev_resp = client.get(f"/audits/{audit_run_id}/findings/{failing['id']}/evidence")
    assert ev_resp.status_code == 200
    chain = ev_resp.json()
    
    assert chain["finding_id"] == failing["id"]
    assert chain["rule_id"] == failing["rule_id"]
    assert "canonical_facts" in chain
    assert "parsed_statements" in chain
    assert "raw_evidence" in chain
    assert "condition_evaluations" in chain
    assert "remediations" in chain

def test_get_evidence_chain_not_found():
    """Test 404 for unknown audit or finding."""
    resp = client.get("/audits/fake-id/findings/fake-finding/evidence")
    assert resp.status_code == 404
