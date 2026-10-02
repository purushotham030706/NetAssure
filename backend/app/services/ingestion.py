"""Secure configuration ingestion service.

Orchestrates:
1. Input receipt (multipart file upload or pasted text)
2. Validation (2 MB limit, UTF-8 text verification, binary/NUL rejection, filename sanitization)
3. SHA-256 fingerprinting of original input
4. In-memory secret redaction (original unredacted content is NEVER persisted)
5. Deterministic vendor detection
6. Safe filesystem persistence using UUIDs
7. Relational database persistence (Device, Configuration, AuditRun)
8. Duplicate handling
"""

import hashlib
from pathlib import Path
import re
from typing import BinaryIO
import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.redaction import redact_config
from app.detection import detect_vendor
from app.models.orm import AuditRunModel, AuditStatus, ConfigStatus, ConfigurationModel, DeviceModel
from app.models.schemas import ConfigUploadResponse

ALLOWED_EXTENSIONS = {".txt", ".cfg", ".conf", ".log", ".set"}


class IngestionService:
    """Service handling configuration validation, secret redaction, and ingestion."""

    def __init__(self, db: Session) -> None:
        self.db = db
        # Ensure target storage directories exist
        self.storage_dir = Path(settings.DATA_DIR) / "configs"
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def validate_and_sanitize_filename(self, filename: str | None) -> str:
        """Sanitize filename and enforce extension whitelist."""
        if not filename or not filename.strip():
            return "config_pasted.cfg"

        # Strip path traversal elements and retain only basename
        clean_name = Path(filename).name.strip()
        # Remove any lingering path separators or null bytes
        clean_name = clean_name.replace("/", "").replace("\\", "").replace("\x00", "")

        if not clean_name:
            return "config_upload.cfg"

        # Check extension if an extension exists
        suffix = Path(clean_name).suffix.lower()
        if suffix and suffix not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file extension '{suffix}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
            )

        return clean_name

    def validate_content(self, content_bytes: bytes) -> str:
        """Validate byte length, UTF-8 encoding, and non-binary characteristics."""
        # 1. Size constraint
        if len(content_bytes) > settings.MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=f"Configuration file exceeds maximum permitted size of {settings.MAX_UPLOAD_BYTES // (1024 * 1024)} MB",
            )

        # 2. Non-empty check
        if not content_bytes or len(content_bytes.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Configuration content cannot be empty",
            )

        # 3. Binary / NUL byte rejection
        if b"\x00" in content_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Binary configuration content is not supported (NUL byte detected)",
            )

        # 4. UTF-8 decode validation
        try:
            raw_text = content_bytes.decode("utf-8")
        except UnicodeDecodeError as err:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid UTF-8 encoding in configuration: {err}",
            )

        if not raw_text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Configuration content cannot be empty or only whitespace",
            )

        return raw_text

    
    def extract_metadata(self, text: str, vendor: str) -> tuple[str | None, str | None, str | None]:
        """Extract OS version, model, and serial if available."""
        import re
        os_ver = None
        model = None
        serial = None
        
        if vendor == "cisco":
            v_match = re.search(r'^\s*version\s+([A-Za-z0-9_.-]+)', text, re.MULTILINE | re.IGNORECASE)
            if v_match:
                os_ver = v_match.group(1)
            m_match = re.search(r'^\s*!\s*Chassis type:\s*([A-Za-z0-9_.-]+)', text, re.MULTILINE | re.IGNORECASE)
            if m_match:
                model = m_match.group(1)
                
        elif vendor == "fortinet":
            v_match = re.search(r'config-version=[A-Za-z0-9_.-]+-([0-9]+\.[0-9]+\.[0-9]+)', text, re.IGNORECASE)
            if v_match:
                os_ver = v_match.group(1)
                
        elif vendor == "juniper":
            v_match = re.search(r'^\s*version\s+([A-Za-z0-9_.-]+);', text, re.MULTILINE | re.IGNORECASE)
            if v_match:
                os_ver = v_match.group(1)
                
        return os_ver, model, serial

    def extract_hostname(self, text: str, fallback: str) -> str:
        """Extract device hostname from configuration across vendors or use fallback."""
        # 1. Cisco standard hostname declaration
        cisco_match = re.search(r"^\s*(?:hostname|sysname)\s+([A-Za-z0-9_.-]+)", text, re.MULTILINE | re.IGNORECASE)
        if cisco_match:
            return cisco_match.group(1).strip()

        # 2. Fortinet FortiOS: set hostname "EDGE-FW-01" or set hostname EDGE-FW-01
        forti_match = re.search(r'^\s*set\s+hostname\s+["\']?([A-Za-z0-9_.-]+)["\']?', text, re.MULTILINE | re.IGNORECASE)
        if forti_match:
            return forti_match.group(1).strip()

        # 3. Juniper Junos: set system host-name EDGE-RTR-01
        juniper_match = re.search(r'^\s*set\s+system\s+host-name\s+["\']?([A-Za-z0-9_.-]+)["\']?', text, re.MULTILINE | re.IGNORECASE)
        if juniper_match:
            return juniper_match.group(1).strip()

        return fallback

    def ingest(
        self,
        raw_bytes: bytes,
        filename: str | None = None,
        custom_hostname: str | None = None,
    ) -> ConfigUploadResponse:
        """Execute ingestion pipeline.

        Returns structured response with generated IDs and status.
        Original unredacted configuration is never written to disk or database.
        """
        # Step 1: Validate filename
        safe_filename = self.validate_and_sanitize_filename(filename)

        # Step 2: Validate content
        raw_text = self.validate_content(raw_bytes)

        # Step 3: Compute original content SHA-256 fingerprint
        content_sha256 = hashlib.sha256(raw_bytes).hexdigest()

        # Step 4: Redact sensitive credentials in memory
        redaction_res = redact_config(raw_text)
        redacted_text = redaction_res.redacted_text

        # Step 5: Deterministic vendor detection
        detection = detect_vendor(redacted_text)
        detected_vendor = detection.vendor
        device_type = detection.device_type

        # Step 6: Resolve hostname
        hostname = (
            custom_hostname.strip()
            if custom_hostname and custom_hostname.strip()
            else self.extract_hostname(
                redacted_text,
                fallback=Path(safe_filename).stem or f"device-{content_sha256[:8]}",
            )
        )

        # Step 7: Check for duplicate configuration by SHA-256
        existing_config = (
            self.db.query(ConfigurationModel)
            .filter(ConfigurationModel.sha256 == content_sha256)
            .first()
        )

        if existing_config:
            # Duplicate handling: Initialize a new AuditRun against existing redacted configuration
            new_audit_run = AuditRunModel(
                id=str(uuid.uuid4()),
                configuration_id=existing_config.id,
                status=AuditStatus.PENDING.value,
                pipeline_stage="INGESTED",
            )
            self.db.add(new_audit_run)
            self.db.commit()

            return ConfigUploadResponse(
                configuration_id=existing_config.id,
                device_id=existing_config.device_id,
                audit_run_id=new_audit_run.id,
                detected_vendor=existing_config.vendor,
                filename=existing_config.filename,
                sha256=existing_config.sha256,
                size_bytes=existing_config.size_bytes,
                status=existing_config.status,
                duplicate=True,
                redaction_count=existing_config.redaction_count,
                message="Duplicate configuration detected. Initialized a new audit run.",
            )

        # Step 8: Persist redacted file to disk using UUID filename
        config_id = str(uuid.uuid4())
        safe_rel_path = f"configs/{config_id}.redacted.cfg"
        safe_abs_path = self.storage_dir / f"{config_id}.redacted.cfg"

        try:
            with open(safe_abs_path, "w", encoding="utf-8") as f:
                f.write(redacted_text)
        except OSError as err:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to safely persist redacted configuration: {err}",
            )

        # Step 9: Create or locate Device
        device = (
            self.db.query(DeviceModel)
            .filter(DeviceModel.hostname == hostname, DeviceModel.vendor == detected_vendor)
            .first()
        )
        os_ver, model, serial = self.extract_metadata(redacted_text, detected_vendor)
        if not device:
            device = DeviceModel(
                id=str(uuid.uuid4()),
                hostname=hostname,
                vendor=detected_vendor,
                device_type=device_type,
                version=os_ver,
                model=model,
            )
            self.db.add(device)
        else:
            if os_ver: device.version = os_ver
            if model: device.model = model
            self.db.flush()

        # Step 10: Create Configuration record
        config_record = ConfigurationModel(
            id=config_id,
            device_id=device.id,
            filename=safe_filename,
            sha256=content_sha256,
            size_bytes=len(raw_bytes),
            vendor=detected_vendor,
            storage_path=safe_rel_path,
            redacted_content=redacted_text,
            status=ConfigStatus.READY_FOR_AUDIT.value,
            redaction_count=redaction_res.redaction_count,
        )
        self.db.add(config_record)

        # Step 11: Create initial AuditRun record
        audit_run = AuditRunModel(
            id=str(uuid.uuid4()),
            configuration_id=config_id,
            status=AuditStatus.PENDING.value,
            pipeline_stage="INGESTED",
        )
        self.db.add(audit_run)

        self.db.commit()

        return ConfigUploadResponse(
            configuration_id=config_id,
            device_id=device.id,
            audit_run_id=audit_run.id,
            detected_vendor=detected_vendor,
            filename=safe_filename,
            sha256=content_sha256,
            size_bytes=len(raw_bytes),
            status=ConfigStatus.READY_FOR_AUDIT.value,
            duplicate=False,
            redaction_count=redaction_res.redaction_count,
            message="Configuration successfully validated, redacted, and stored.",
        )
