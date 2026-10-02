"""API request and response schemas for configuration ingestion, parsing, facts, and audit status."""

from datetime import datetime
from pydantic import BaseModel, Field

from app.models.device import Coverage
from app.models.fact import Fact
from app.models.finding import Finding
from app.models.state import Unrecognised
from app.models.statement import Statement


class ConfigUploadResponse(BaseModel):
    """Structured response from POST /configs ingestion endpoint."""

    configuration_id: str = Field(..., description="Unique configuration artifact ID")
    device_id: str = Field(..., description="Unique device ID")
    audit_run_id: str = Field(..., description="Initialized audit run ID")
    detected_vendor: str = Field(..., description="Detected vendor name (e.g. 'cisco' or 'UNKNOWN')")
    filename: str = Field(..., description="Sanitized original filename or label")
    sha256: str = Field(..., description="SHA-256 fingerprint of original unredacted content")
    size_bytes: int = Field(..., description="Byte length of original uploaded file")
    status: str = Field(..., description="Configuration lifecycle status")
    duplicate: bool = Field(default=False, description="Whether identical SHA-256 configuration was previously ingested")
    redaction_count: int = Field(default=0, description="Total number of secret redactions applied")
    message: str = Field(default="Configuration successfully ingested and redacted")


class BulkUploadResult(BaseModel):
    """Result of a single file in a bulk upload."""
    filename: str
    success: bool
    error: str | None = None
    configuration: ConfigUploadResponse | None = None


class AuditRunSummary(BaseModel):
    """Summary of an audit run."""

    id: str
    configuration_id: str
    status: str
    pipeline_stage: str
    created_at: datetime
    completed_at: datetime | None = None


class ConfigDetailResponse(BaseModel):
    """Detailed view of an ingested configuration artifact."""

    id: str
    device_id: str
    hostname: str
    filename: str
    sha256: str
    size_bytes: int
    vendor: str
    status: str
    redaction_count: int
    redacted_content: str
    created_at: datetime
    audit_runs: list[AuditRunSummary] = Field(default_factory=list)


class ConfigStatementsResponse(BaseModel):
    """Structured response for parsed statements of an ingested configuration."""

    configuration_id: str
    vendor: str
    parser_type: str | None = None
    statement_count: int
    statements: list[Statement] = Field(default_factory=list)


class ConfigFactsResponse(BaseModel):
    """Structured response for canonical facts and coverage metrics of a configuration."""

    configuration_id: str
    device_id: str
    hostname: str
    vendor: str
    total_statements: int
    mapped_statements: int
    unrecognised_security_candidates: int
    unparsed_other: int
    coverage_percentage: float
    coverage: Coverage
    facts: dict[str, Fact] = Field(default_factory=dict)
    unrecognised: list[Unrecognised] = Field(default_factory=list)


class AuditRunDetailResponse(BaseModel):
    """Detailed view of an initialized audit run."""

    id: str
    configuration_id: str
    device_id: str
    hostname: str
    vendor: str
    status: str
    pipeline_stage: str
    created_at: datetime
    completed_at: datetime | None = None


class AuditResultsResponse(BaseModel):
    """Detailed compliance audit results with findings, metrics, and semantic coverage."""

    audit_run_id: str
    configuration_id: str
    device_id: str
    hostname: str
    vendor: str
    status: str
    pipeline_stage: str
    total_rules: int
    pass_count: int
    fail_count: int
    unknown_count: int
    not_applicable_count: int
    compliance_score: float
    semantic_coverage: Coverage
    findings: list[Finding] = Field(default_factory=list)
    created_at: datetime
    completed_at: datetime | None = None

