"""Configuration ingestion and retrieval endpoints."""

from typing import Any
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.orm import AuditRunModel, ConfigurationModel
from app.models.schemas import (
    BulkUploadResult,
    AuditRunSummary,
    ConfigDetailResponse,
    ConfigFactsResponse,
    ConfigStatementsResponse,
    ConfigUploadResponse,
)
from app.mapping.engine import default_mapping_engine
from app.parsers.registry import get_parser
from app.services.ingestion import IngestionService

router = APIRouter(prefix="", tags=["Configurations"])


@router.post("/configs/bulk", response_model=list[BulkUploadResult], status_code=status.HTTP_201_CREATED)
async def ingest_configurations_bulk(
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
) -> list[BulkUploadResult]:
    """Ingest multiple network device configurations safely without failing the entire batch on a single error."""
    service = IngestionService(db)
    responses = []
    
    for file in files:
        if file.filename:
            raw_bytes = await file.read()
            try:
                # Manage transaction safely per file
                resp = service.ingest(
                    raw_bytes,
                    filename=file.filename,
                    custom_hostname=None,
                )
                responses.append(BulkUploadResult(filename=file.filename, success=True, configuration=resp))
            except Exception as e:
                db.rollback()
                error_msg = getattr(e, 'detail', str(e))
                responses.append(BulkUploadResult(filename=file.filename, success=False, error=error_msg))
            
    return responses


@router.post("/configs", response_model=ConfigUploadResponse, status_code=status.HTTP_201_CREATED)
async def ingest_configuration(
    request: Request,
    file: UploadFile | None = File(None),
    text: str | None = Form(None),
    hostname: str | None = Form(None),
    db: Session = Depends(get_db),
) -> ConfigUploadResponse:
    """Ingest a network device configuration via multipart file upload or text paste.

    Validates file constraints, redacts sensitive secrets in-memory before storage,
    computes SHA-256 fingerprint, and initializes device and audit tracking records.
    """
    service = IngestionService(db)
    content_type = request.headers.get("content-type", "")

    # Handle application/json payloads for text paste
    if "application/json" in content_type:
        try:
            body: dict[str, Any] = await request.json()
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Malformed JSON body",
            )
        config_text = body.get("text")
        if not config_text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing 'text' parameter in configuration payload",
            )
        filename = body.get("filename", "config_pasted.cfg")
        custom_hostname = body.get("hostname")
        return service.ingest(
            config_text.encode("utf-8"),
            filename=filename,
            custom_hostname=custom_hostname,
        )

    # Handle multipart/form-data file upload or form text paste
    if file and file.filename:
        raw_bytes = await file.read()
        return service.ingest(
            raw_bytes,
            filename=file.filename,
            custom_hostname=hostname,
        )
    elif text is not None and text.strip():
        return service.ingest(
            text.encode("utf-8"),
            filename="config_pasted.cfg",
            custom_hostname=hostname,
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either a file upload or text configuration must be provided",
        )


@router.get("/configs", response_model=list[dict[str, Any]])
def list_configurations(db: Session = Depends(get_db)) -> list[dict[str, Any]]:
    """List all ingested configuration artifacts with sanitized metadata."""
    configs = (
        db.query(ConfigurationModel)
        .order_by(ConfigurationModel.created_at.desc())
        .all()
    )

    return [
        {
            "id": c.id,
            "device_id": c.device_id,
            "hostname": c.device.hostname if c.device else "unknown",
            "platform": c.device.device_type if c.device else "unknown",
            "version": c.device.version if c.device else "Not detected",
            "model": c.device.model if c.device else "Not detected",
            "filename": c.filename,
            "sha256": c.sha256,
            "size_bytes": c.size_bytes,
            "vendor": c.vendor,
            "status": c.status,
            "redaction_count": c.redaction_count,
            "created_at": c.created_at,
        }
        for c in configs
    ]


@router.get("/configs/{configuration_id}", response_model=ConfigDetailResponse)
def get_configuration(configuration_id: str, db: Session = Depends(get_db)) -> ConfigDetailResponse:
    """Retrieve an ingested configuration artifact.

    Note: The original unredacted text is never returned.
    Only the sanitized, redacted configuration is provided.
    """
    config = (
        db.query(ConfigurationModel)
        .filter(ConfigurationModel.id == configuration_id)
        .first()
    )
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Configuration with ID '{configuration_id}' not found",
        )

    audit_runs = (
        db.query(AuditRunModel)
        .filter(AuditRunModel.configuration_id == configuration_id)
        .order_by(AuditRunModel.created_at.desc())
        .all()
    )

    return ConfigDetailResponse(
        id=config.id,
        device_id=config.device_id,
        hostname=config.device.hostname if config.device else "unknown",
        filename=config.filename,
        sha256=config.sha256,
        size_bytes=config.size_bytes,
        vendor=config.vendor,
        status=config.status,
        redaction_count=config.redaction_count,
        redacted_content=config.redacted_content,
        created_at=config.created_at,
        audit_runs=[
            AuditRunSummary(
                id=ar.id,
                configuration_id=ar.configuration_id,
                status=ar.status,
                pipeline_stage=ar.pipeline_stage,
                created_at=ar.created_at,
                completed_at=ar.completed_at,
            )
            for ar in audit_runs
        ],
    )


@router.get("/configs/{configuration_id}/statements", response_model=ConfigStatementsResponse)
def get_configuration_statements(
    configuration_id: str,
    db: Session = Depends(get_db),
) -> ConfigStatementsResponse:
    """Retrieve parsed statements for an ingested configuration artifact.

    Invokes the appropriate vendor parser via ParserRegistry over the redacted
    configuration text. Updates linked audit run pipeline stage to 'PARSED'.
    """
    config = (
        db.query(ConfigurationModel)
        .filter(ConfigurationModel.id == configuration_id)
        .first()
    )
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Configuration with ID '{configuration_id}' not found",
        )

    parser = get_parser(config.vendor)
    if not parser:
        return ConfigStatementsResponse(
            configuration_id=config.id,
            vendor=config.vendor,
            parser_type=None,
            statement_count=0,
            statements=[],
        )

    statements = parser.parse(config.redacted_content, configuration_id=config.id)

    # Transition pipeline stage on any linked audit runs from INGESTED to PARSED
    audit_runs = (
        db.query(AuditRunModel)
        .filter(AuditRunModel.configuration_id == configuration_id)
        .all()
    )
    for ar in audit_runs:
        if ar.pipeline_stage == "INGESTED":
            ar.pipeline_stage = "PARSED"
    db.commit()

    return ConfigStatementsResponse(
        configuration_id=config.id,
        vendor=config.vendor,
        parser_type=parser.parser_type,
        statement_count=len(statements),
        statements=statements,
    )


@router.get("/configs/{configuration_id}/facts", response_model=ConfigFactsResponse)
def get_configuration_facts(
    configuration_id: str,
    db: Session = Depends(get_db),
) -> ConfigFactsResponse:
    """Retrieve canonical security facts and transparent coverage breakdown.

    Parses the configuration and executes declarative YAML vendor mapping packs.
    Transitions linked audit run pipeline stage to 'READY_FOR_AUDIT'.
    """
    config = (
        db.query(ConfigurationModel)
        .filter(ConfigurationModel.id == configuration_id)
        .first()
    )
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Configuration with ID '{configuration_id}' not found",
        )

    parser = get_parser(config.vendor)
    statements = (
        parser.parse(config.redacted_content, configuration_id=config.id)
        if parser
        else []
    )

    facts, unrecognised, coverage = default_mapping_engine.map_statements(
        statements,
        vendor=config.vendor,
        configuration_id=config.id,
    )

    # Automatically index security-relevant unrecognised statements into learning queue
    if coverage.unrecognised_security_candidates > 0:
        from app.learning.service import LearningService
        learning_service = LearningService(db)
        learning_service.populate_candidates_for_config(config)

    coverage_pct = (
        round((coverage.mapped / coverage.total_statements) * 100.0, 2)
        if coverage.total_statements > 0
        else 0.0
    )

    # Transition pipeline stage to READY_FOR_AUDIT
    audit_runs = (
        db.query(AuditRunModel)
        .filter(AuditRunModel.configuration_id == configuration_id)
        .all()
    )
    for ar in audit_runs:
        if ar.pipeline_stage in ("INGESTED", "PARSED"):
            ar.pipeline_stage = "READY_FOR_AUDIT"
    db.commit()

    hostname = config.device.hostname if config.device else "unknown"


    return ConfigFactsResponse(
        configuration_id=config.id,
        device_id=config.device_id,
        hostname=hostname,
        vendor=config.vendor,
        total_statements=coverage.total_statements,
        mapped_statements=coverage.mapped,
        unrecognised_security_candidates=coverage.unrecognised_security_candidates,
        unparsed_other=coverage.unparsed_other,
        coverage_percentage=coverage_pct,
        coverage=coverage,
        facts=facts,
        unrecognised=unrecognised,
    )


