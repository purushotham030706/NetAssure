"""Compliance audit execution service."""

from datetime import datetime
from sqlalchemy.orm import Session

from app.compliance.engine import ComplianceEngine, ComplianceReport
from app.mapping.engine import default_mapping_engine
from app.models.device import Device
from app.models.orm import AuditRunModel, AuditStatus
from app.models.schemas import AuditResultsResponse
from app.models.state import SecurityState
from app.parsers import get_parser


def run_compliance_audit(
    audit_run: AuditRunModel,
    db: Session,
) -> AuditResultsResponse:
    """Execute end-to-end compliance evaluation for an audit run."""
    config = audit_run.configuration
    if not config:
        raise ValueError(f"Audit run '{audit_run.id}' has no associated configuration")

    device = config.device

    # Transition to EVALUATING
    audit_run.status = AuditStatus.IN_PROGRESS.value
    audit_run.pipeline_stage = "EVALUATING"
    db.commit()

    # 1. Parse configuration statements
    parser = get_parser(config.vendor)
    statements = (
        parser.parse(config.redacted_content, configuration_id=config.id)
        if parser
        else []
    )

    # 2. Map statements to canonical facts
    facts, unrecognised, coverage = default_mapping_engine.map_statements(
        statements,
        vendor=config.vendor,
        configuration_id=config.id,
    )

    # 3. Assemble SecurityState
    device_obj = Device(
        device_id=config.device_id,
        hostname=device.hostname if device else "unknown",
        vendor=config.vendor,
        model=device.model if device else None,
        os=device.os if device else None,
        version=device.version if device else None,
        device_type=device.device_type if device else "other",
        environment=device.environment if device else "unknown",
    )

    security_state = SecurityState(
        schema_version="1.0",
        device=device_obj,
        facts=facts,
        unrecognised=unrecognised,
        coverage=coverage,
    )

    # 4. Evaluate compliance rules
    engine = ComplianceEngine()
    report: ComplianceReport = engine.evaluate(
        security_state=security_state,
        configuration_id=config.id,
        audit_run_id=audit_run.id,
    )

    # 5. Mark as COMPLETED
    audit_run.status = AuditStatus.COMPLETED.value
    audit_run.pipeline_stage = "COMPLETED"
    audit_run.completed_at = datetime.utcnow()
    db.commit()

    return AuditResultsResponse(
        audit_run_id=audit_run.id,
        configuration_id=config.id,
        device_id=config.device_id,
        hostname=device.hostname if device else "unknown",
        vendor=config.vendor,
        status=audit_run.status,
        pipeline_stage=audit_run.pipeline_stage,
        total_rules=report.total_rules,
        pass_count=report.pass_count,
        fail_count=report.fail_count,
        unknown_count=report.unknown_count,
        not_applicable_count=report.not_applicable_count,
        compliance_score=report.compliance_score,
        semantic_coverage=report.semantic_coverage,
        findings=report.findings,
        created_at=audit_run.created_at,
        completed_at=audit_run.completed_at,
    )
