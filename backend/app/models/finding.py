"""Compliance audit finding model."""

from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field

from app.models.fact import Evidence
from app.models.rule import FrameworkReference, RuleSeverity


class FindingStatus(str, Enum):
    """Tri-state + N/A finding evaluation status."""

    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class Finding(BaseModel):
    """Result of evaluating a compliance rule against normalized device facts."""

    id: str | None = None
    finding_id: str | None = None
    audit_run_id: str | None = None
    rule_id: str = Field(..., description="Referenced Rule ID")
    title: str = Field(default="", description="Rule title")
    severity: RuleSeverity = Field(..., description="Severity level")
    verdict: FindingStatus = Field(default=FindingStatus.UNKNOWN, description="Finding outcome")
    status: FindingStatus | None = None
    category: str = Field(default="management", description="Security category")
    description: str | None = Field(default=None, description="Rule description")
    field: str | None = Field(default=None, description="Primary fact field evaluated")
    actual: Any = Field(default=None, description="Actual extracted value")
    expected: Any = Field(default=None, description="Expected value or condition")
    actual_state: str | None = Field(default=None, description="Fact state (PRESENT, ABSENT, UNKNOWN, CONFLICT)")
    evidence: list[Evidence] = Field(
        default_factory=list,
        description="Preserved raw config line evidence",
    )
    framework_refs: list[str] = Field(
        default_factory=list,
        description="Referenced framework control IDs",
    )
    framework_references: list[FrameworkReference] = Field(
        default_factory=list,
        description="Structured verified framework control references",
    )
    message: str | None = Field(
        default=None,
        description="Explanatory message for the finding",
    )
    remediation: str | dict[str, Any] | None = Field(
        default=None,
        description="Suggested non-executable remediation guidance",
    )
    configuration_id: str | None = None
    vendor: str | None = None
    created_at: datetime | None = None

    def model_post_init(self, __context: Any) -> None:
        """Synchronize alias fields."""
        if not self.finding_id and self.id:
            self.finding_id = self.id
        elif not self.id and self.finding_id:
            self.id = self.finding_id

        if not self.status and self.verdict:
            self.status = self.verdict
        elif not self.verdict and self.status:
            self.verdict = self.status
