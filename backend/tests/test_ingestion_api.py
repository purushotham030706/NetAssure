"""Comprehensive security and API tests for configuration ingestion."""

import hashlib
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.db import Base, SessionLocal, engine
from app.main import app
from app.models.orm import AuditRunModel, ConfigurationModel, DeviceModel

client = TestClient(app)

# Ensure database tables exist for tests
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


def test_valid_config_multipart_upload():
    """Verify POST /configs accepts a valid multipart file upload."""
    content = (
        "version 16.12\n"
        "hostname Edge-Router-01\n"
        "ip ssh version 2\n"
        "snmp-server community MySecretPass RO\n"
    )
    files = {"file": ("edge_router.cfg", content.encode("utf-8"), "text/plain")}
    response = client.post("/configs", files=files)

    assert response.status_code == 201
    data = response.json()
    assert "configuration_id" in data
    assert "device_id" in data
    assert "audit_run_id" in data
    assert data["detected_vendor"] == "cisco"
    assert data["filename"] == "edge_router.cfg"
    assert data["sha256"] == hashlib.sha256(content.encode("utf-8")).hexdigest()
    assert data["size_bytes"] == len(content.encode("utf-8"))
    assert data["status"] == "READY_FOR_AUDIT"
    assert data["duplicate"] is False
    assert data["redaction_count"] == 1
    # Ensure original secret was NOT leaked in the API response
    assert "MySecretPass" not in str(data)


def test_valid_config_text_paste_json():
    """Verify POST /configs accepts pasted text via JSON payload."""
    content = (
        "version 16.12\n"
        "hostname Paste-Router-02\n"
        "enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0\n"
    )
    payload = {
        "text": content,
        "filename": "pasted_cisco.cfg",
        "hostname": "Paste-Router-02",
    }
    response = client.post("/configs", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["detected_vendor"] == "cisco"
    assert data["redaction_count"] == 1
    # Ensure secret hash was NOT leaked in response
    assert "$1$mERr$hx5rVt7rPNoS4wqbXKX7m0" not in str(data)


def test_empty_config_rejection():
    """Verify empty configuration upload is rejected with HTTP 400."""
    response = client.post("/configs", json={"text": "   \n\t  "})
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()

    files = {"file": ("empty.cfg", b"", "text/plain")}
    res_file = client.post("/configs", files=files)
    assert res_file.status_code == 400


def test_oversized_file_rejection():
    """Verify files exceeding 2 MB are rejected with HTTP 413."""
    oversized_bytes = b"A" * (settings.MAX_UPLOAD_BYTES + 1024)
    files = {"file": ("large.cfg", oversized_bytes, "text/plain")}
    response = client.post("/configs", files=files)

    assert response.status_code == 413
    assert "exceeds maximum permitted size" in response.json()["detail"]


def test_invalid_utf8_rejection():
    """Verify non-UTF-8 binary content is rejected with HTTP 400."""
    invalid_bytes = b"\xff\xfe\x00\x12version 16.12"
    files = {"file": ("bad_utf8.cfg", invalid_bytes, "text/plain")}
    response = client.post("/configs", files=files)

    assert response.status_code == 400
    assert "binary" in response.json()["detail"].lower() or "utf-8" in response.json()["detail"].lower()


def test_binary_nul_byte_rejection():
    """Verify binary content containing NUL bytes is rejected."""
    nul_bytes = b"version 16.12\x00\x01\x02hostname Router"
    files = {"file": ("binary.cfg", nul_bytes, "text/plain")}
    response = client.post("/configs", files=files)

    assert response.status_code == 400
    assert "binary" in response.json()["detail"].lower()


def test_path_traversal_filename_sanitization():
    """Verify path traversal characters in filename are sanitized."""
    content = "version 16.12\nhostname SanitizedBox\n"
    # Attempt directory traversal filename
    files = {"file": ("../../../../etc/passwd.cfg", content.encode("utf-8"), "text/plain")}
    response = client.post("/configs", files=files)

    assert response.status_code == 201
    data = response.json()
    assert ".." not in data["filename"]
    assert "/" not in data["filename"]
    assert "\\" not in data["filename"]
    assert data["filename"] == "passwd.cfg"


def test_secrets_never_persisted_in_db_or_filesystem():
    """Security verification: Raw secret must NEVER be written to DB or filesystem."""
    secret_token = "UltraTopSecretPassphrase999!"
    content = f"version 16.12\nhostname SecureBox\nsnmp-server community {secret_token} RW\n"
    files = {"file": ("securebox.cfg", content.encode("utf-8"), "text/plain")}

    response = client.post("/configs", files=files)
    assert response.status_code == 201
    config_id = response.json()["configuration_id"]

    # 1. Check SQLite database row
    db = SessionLocal()
    try:
        db_record = db.query(ConfigurationModel).filter_by(id=config_id).first()
        assert db_record is not None
        # Assert the secret token is NOT in the database
        assert secret_token not in db_record.redacted_content
        assert "[REDACTED]" in db_record.redacted_content

        # 2. Check stored filesystem file
        storage_file = Path(settings.DATA_DIR) / db_record.storage_path
        assert storage_file.exists()
        disk_content = storage_file.read_text(encoding="utf-8")
        assert secret_token not in disk_content
        assert "[REDACTED]" in disk_content
    finally:
        db.close()


def test_unknown_vendor_safely_handled():
    """Verify non-matching vendor syntax is classified as UNKNOWN."""
    content = (
        "device {\n"
        "  name CustomDevice;\n"
        "  port 8080;\n"
        "}\n"
    )
    response = client.post("/configs", json={"text": content, "filename": "custom.conf"})
    assert response.status_code == 201
    data = response.json()
    assert data["detected_vendor"] == "UNKNOWN"


def test_duplicate_hash_creates_new_audit_run():
    """Verify duplicate upload is recognized by SHA-256 and creates a new audit run."""
    content = "version 16.12\nhostname DedupeBox\n"
    payload = {"text": content, "filename": "dedupe.cfg"}

    # First upload
    res1 = client.post("/configs", json=payload)
    assert res1.status_code == 201
    d1 = res1.json()
    assert d1["duplicate"] is False

    # Second upload with identical content
    res2 = client.post("/configs", json=payload)
    assert res2.status_code == 201
    d2 = res2.json()

    assert d2["duplicate"] is True
    assert d2["configuration_id"] == d1["configuration_id"]
    assert d2["sha256"] == d1["sha256"]
    # New audit run created
    assert d2["audit_run_id"] != d1["audit_run_id"]


def test_get_configs_and_get_config_by_id():
    """Verify GET /configs and GET /configs/{id} endpoints."""
    # Seed a config
    seed = client.post("/configs", json={"text": "version 16.12\nhostname TestGet\n"})
    assert seed.status_code == 201
    target_id = seed.json()["configuration_id"]

    # List configs
    res_list = client.get("/configs")
    assert res_list.status_code == 200
    configs = res_list.json()
    assert isinstance(configs, list)
    assert len(configs) > 0

    # Get specific config
    res_detail = client.get(f"/configs/{target_id}")
    assert res_detail.status_code == 200
    detail = res_detail.json()
    assert detail["id"] == target_id
    assert "redacted_content" in detail
    assert "audit_runs" in detail
    assert isinstance(detail["audit_runs"], list)


def test_get_audit_by_id():
    """Verify GET /audits/{id} endpoint."""
    seed = client.post("/configs", json={"text": "version 16.12\nhostname TestAuditGet\n"})
    assert seed.status_code == 201
    target_id = seed.json()["configuration_id"]
    audit_run_id = seed.json()["audit_run_id"]

    res_audit = client.get(f"/audits/{audit_run_id}")
    assert res_audit.status_code == 200
    audit_data = res_audit.json()
    assert audit_data["id"] == audit_run_id
    assert audit_data["configuration_id"] == target_id
    assert "status" in audit_data


def test_get_nonexistent_ids_return_404():
    """Verify 404 is returned for non-existent configuration and audit run IDs."""
    res_conf = client.get("/configs/00000000-0000-0000-0000-000000000000")
    assert res_conf.status_code == 404

    res_audit = client.get("/audits/00000000-0000-0000-0000-000000000000")
    assert res_audit.status_code == 404


def test_get_configuration_statements_success_and_stage_transition():
    """Verify GET /configs/{id}/statements returns parsed statements and transitions audit stage to PARSED."""
    cisco_text = "version 16.12\nhostname StmtRouter\nline vty 0 4\n transport input ssh\n"
    seed = client.post("/configs", json={"text": cisco_text})
    assert seed.status_code == 201
    config_id = seed.json()["configuration_id"]
    audit_id = seed.json()["audit_run_id"]

    # Initial stage should be INGESTED
    res_audit_before = client.get(f"/audits/{audit_id}")
    assert res_audit_before.json()["pipeline_stage"] == "INGESTED"

    # Request statements
    res_stmts = client.get(f"/configs/{config_id}/statements")
    assert res_stmts.status_code == 200
    stmts_data = res_stmts.json()
    assert stmts_data["configuration_id"] == config_id
    assert stmts_data["vendor"] == "cisco"
    assert stmts_data["parser_type"] == "indent_cli"
    assert stmts_data["statement_count"] == 4
    assert len(stmts_data["statements"]) == 4

    # Verify statement provenance
    s_vty = stmts_data["statements"][3]
    assert s_vty["raw"] == " transport input ssh"
    assert s_vty["context"] == ["line vty 0 4"]
    assert s_vty["vendor"] == "cisco"
    assert s_vty["parser_type"] == "indent_cli"

    # Audit stage should now be updated to PARSED
    res_audit_after = client.get(f"/audits/{audit_id}")
    assert res_audit_after.json()["pipeline_stage"] == "PARSED"


def test_get_configuration_statements_unknown_vendor():
    """Verify GET /configs/{id}/statements gracefully returns empty list for UNKNOWN vendor."""
    unknown_text = "DEVICE_LABEL=GenericServer\nIP=10.0.0.1\n"
    seed = client.post("/configs", json={"text": unknown_text})
    assert seed.status_code == 201
    config_id = seed.json()["configuration_id"]

    res_stmts = client.get(f"/configs/{config_id}/statements")
    assert res_stmts.status_code == 200
    stmts_data = res_stmts.json()
    assert stmts_data["vendor"] == "UNKNOWN"
    assert stmts_data["parser_type"] == "GENERIC_TEXT"
    assert stmts_data["statement_count"] == 2
    assert len(stmts_data["statements"]) == 2


def test_multi_vendor_ingestion_fortinet_and_juniper():
    """Verify ingestion pipeline detects Fortinet and Juniper vendors and extracts hostnames."""
    # 1. Fortinet
    forti_text = "config system global\n    set hostname \"FW-ALPHA-01\"\nend\n"
    res_forti = client.post("/configs", json={"text": forti_text})
    assert res_forti.status_code == 201
    data_forti = res_forti.json()
    assert data_forti["detected_vendor"] == "fortinet"

    forti_detail = client.get(f"/configs/{data_forti['configuration_id']}").json()
    assert forti_detail["hostname"] == "FW-ALPHA-01"

    # 2. Juniper
    junos_text = "set version 21.4\nset system host-name J-EDGE-01\nset system services ssh\n"
    res_junos = client.post("/configs", json={"text": junos_text})
    assert res_junos.status_code == 201
    data_junos = res_junos.json()
    assert data_junos["detected_vendor"] == "juniper"

    junos_detail = client.get(f"/configs/{data_junos['configuration_id']}").json()
    assert junos_detail["hostname"] == "J-EDGE-01"


def test_get_configuration_facts_success_and_stage_transition():
    """Verify GET /configs/{id}/facts returns canonical facts and transitions stage to READY_FOR_AUDIT."""
    cisco_text = (
        "version 16.12\n"
        "hostname FactsRouter\n"
        "no ip http server\n"
        "ip ssh version 2\n"
        "snmp-server community [REDACTED] RO\n"
    )
    seed = client.post("/configs", json={"text": cisco_text})
    assert seed.status_code == 201
    config_id = seed.json()["configuration_id"]
    audit_id = seed.json()["audit_run_id"]

    res_facts = client.get(f"/configs/{config_id}/facts")
    assert res_facts.status_code == 200
    data = res_facts.json()

    assert data["configuration_id"] == config_id
    assert data["vendor"] == "cisco"
    assert data["total_statements"] == 5
    assert data["mapped_statements"] >= 2
    assert "management.http.enabled" in data["facts"]
    assert data["facts"]["management.http.enabled"]["value"] is False
    assert "coverage" in data
    assert "unrecognised" in data

    # Verify audit run pipeline stage transitioned to READY_FOR_AUDIT
    res_audit = client.get(f"/audits/{audit_id}")
    assert res_audit.status_code == 200
    assert res_audit.json()["pipeline_stage"] == "READY_FOR_AUDIT"


def test_get_configuration_facts_not_found():
    """Verify 404 is returned when querying facts for non-existent configuration."""
    res = client.get("/configs/00000000-0000-0000-0000-000000000000/facts")
    assert res.status_code == 404


