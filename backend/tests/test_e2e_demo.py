import pytest
from fastapi.testclient import TestClient

from app.core.db import SessionLocal, Base, engine
from app.models.orm import AuditRunModel, ConfigurationModel, DeviceModel
from app.main import app

client = TestClient(app)
Base.metadata.create_all(bind=engine)

@pytest.fixture(autouse=True)
def clean_db():
    db = SessionLocal()
    try:
        db.query(AuditRunModel).delete()
        db.query(ConfigurationModel).delete()
        db.query(DeviceModel).delete()
        db.commit()
    finally:
        db.close()
    yield

def test_judge_demo_workflow():
    """End-to-end test simulating the exact SIH Judge Demo."""
    
    # 1. Create/upload Cisco demo config
    cisco_config = """! NetAssure Cisco IOS-XE Demo Configuration
hostname border-rtr-01

aaa new-model
service password-encryption
ip ssh version 2
no ip domain lookup
ip http server
ip http secure-server
snmp-server community public RO
line vty 0 15
 transport input telnet ssh
 login local
"""
    
    upload_res = client.post("/configs", data={"text": cisco_config, "vendor": "cisco_iosxe"})
    assert upload_res.status_code == 201
    audit_data = upload_res.json()
    audit_run_id = audit_data["audit_run_id"]
    
    # 2 & 3 & 4 & 5. Evaluate Compliance (This parses, maps facts, and evaluates rules)
    eval_res = client.post(f"/audits/{audit_run_id}/evaluate")
    assert eval_res.status_code == 200
    eval_data = eval_res.json()
    
    # 6. Confirm PASS/FAIL/UNKNOWN results
    assert eval_data["pass_count"] > 0
    assert eval_data["fail_count"] > 0
    
    # 7. Retrieve a finding
    # Let's find NET-MGMT-001 which should be FAIL because telnet is allowed
    telnet_finding = next((f for f in eval_data["findings"] if f["rule_id"] == "NET-MGMT-001"), None)
    assert telnet_finding is not None
    assert telnet_finding["verdict"] == "FAIL"
    finding_id = telnet_finding["id"]
    
    # 8. Retrieve evidence chain
    ev_res = client.get(f"/audits/{audit_run_id}/findings/{finding_id}/evidence")
    assert ev_res.status_code == 200
    evidence_chain = ev_res.json()
    assert evidence_chain["finding_id"] == finding_id
    assert len(evidence_chain["raw_evidence"]) > 0
    
    # 9. Retrieve remediation
    assert len(evidence_chain["remediations"]) > 0
    cisco_remediation = evidence_chain["remediations"][0]
    
    # 10. Confirm no execution occurs (remediation action is strictly deterministic data)
    assert cisco_remediation["vendor"] == "cisco_iosxe" or cisco_remediation["vendor"] == "cisco"
    assert "commands" in cisco_remediation
    
    config_id = audit_data["configuration_id"]
    
    # 11. Harvest an unknown security-relevant statement
    # `aaa new-model` is in config but unmapped.
    harvest_res = client.post(f"/learning/harvest/{config_id}")
    assert harvest_res.status_code == 200
    candidates = harvest_res.json()
    aaa_candidate = next((c for c in candidates if "aaa new-model" in c["raw_line"]), None)
    assert aaa_candidate is not None
    
    # 12. Generate deterministic proposal
    prop_res = client.post(f"/learning/unknown/{aaa_candidate['id']}/propose")
    assert prop_res.status_code == 201
    aaa_proposal = prop_res.json()
    
    # 13. Approve proposal
    approve_res = client.post(f"/learning/proposals/{aaa_proposal['id']}/approve")
    assert approve_res.status_code == 200
    
    # 15. Re-run audit
    re_eval_res = client.post(f"/audits/{audit_run_id}/evaluate")
    assert re_eval_res.status_code == 200
    re_eval_data = re_eval_res.json()
    
    # The rule NET-AUTH-001 checks for aaa new-model. After learning, it should PASS.
    aaa_finding = next((f for f in re_eval_data["findings"] if f["rule_id"] == "NET-AUTH-001"), None)
    assert aaa_finding is not None
    assert aaa_finding["verdict"] == "PASS"
    
    # 16. Confirm learned provenance
    aaa_ev_res = client.get(f"/audits/{audit_run_id}/findings/{aaa_finding['id']}/evidence")
    assert aaa_ev_res.status_code == 200
    aaa_chain = aaa_ev_res.json()
    
    # Verify origin = "learned"
    canonical_facts = aaa_chain.get("canonical_facts", [])
    assert len(canonical_facts) > 0
    assert canonical_facts[0]["source"]["origin"] == "learned"
