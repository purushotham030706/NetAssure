"""Audit run inspection and compliance evaluation endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.compliance.service import run_compliance_audit
from app.core.db import get_db
from app.models.orm import AuditRunModel
from app.models.schemas import AuditResultsResponse, AuditRunDetailResponse

router = APIRouter(prefix="", tags=["Audits"])


@router.get("/audits", response_model=list[AuditRunDetailResponse])
def list_audit_runs(db: Session = Depends(get_db)) -> list[AuditRunDetailResponse]:
    """List all audit runs ordered by creation timestamp descending."""
    audit_runs = (
        db.query(AuditRunModel)
        .order_by(AuditRunModel.created_at.desc())
        .all()
    )

    results = []
    for ar in audit_runs:
        config = ar.configuration
        device = config.device if config else None
        results.append(
            AuditRunDetailResponse(
                id=ar.id,
                configuration_id=ar.configuration_id,
                device_id=config.device_id if config else "unknown",
                hostname=device.hostname if device else "unknown",
                vendor=config.vendor if config else "UNKNOWN",
                status=ar.status,
                pipeline_stage=ar.pipeline_stage,
                created_at=ar.created_at,
                completed_at=ar.completed_at,
            )
        )
    return results


@router.get("/audits/{audit_run_id}", response_model=AuditRunDetailResponse)
def get_audit_run(audit_run_id: str, db: Session = Depends(get_db)) -> AuditRunDetailResponse:
    """Retrieve the status and metadata of an audit run."""
    audit_run = (
        db.query(AuditRunModel)
        .filter(AuditRunModel.id == audit_run_id)
        .first()
    )
    if not audit_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audit run with ID '{audit_run_id}' not found",
        )

    config = audit_run.configuration
    device = config.device if config else None

    return AuditRunDetailResponse(
        id=audit_run.id,
        configuration_id=audit_run.configuration_id,
        device_id=config.device_id if config else "unknown",
        hostname=device.hostname if device else "unknown",
        vendor=config.vendor if config else "UNKNOWN",
        status=audit_run.status,
        pipeline_stage=audit_run.pipeline_stage,
        created_at=audit_run.created_at,
        completed_at=audit_run.completed_at,
    )


@router.post("/audits/{audit_run_id}/evaluate", response_model=AuditResultsResponse)
def evaluate_audit_run(
    audit_run_id: str,
    db: Session = Depends(get_db),
) -> AuditResultsResponse:
    """Trigger deterministic compliance rule evaluation on the audit run."""
    audit_run = (
        db.query(AuditRunModel)
        .filter(AuditRunModel.id == audit_run_id)
        .first()
    )
    if not audit_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audit run with ID '{audit_run_id}' not found",
        )

    if not audit_run.configuration:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Audit run has no associated configuration artifact",
        )

    return run_compliance_audit(audit_run, db)


@router.get("/audits/{audit_run_id}/results", response_model=AuditResultsResponse)
def get_audit_results(
    audit_run_id: str,
    db: Session = Depends(get_db),
) -> AuditResultsResponse:
    """Retrieve deterministic compliance results and findings for an audit run.

    Automatically evaluates compliance if audit run has not yet been evaluated.
    """
    audit_run = (
        db.query(AuditRunModel)
        .filter(AuditRunModel.id == audit_run_id)
        .first()
    )
    if not audit_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audit run with ID '{audit_run_id}' not found",
        )

    if not audit_run.configuration:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Audit run has no associated configuration artifact",
        )

    return run_compliance_audit(audit_run, db)
