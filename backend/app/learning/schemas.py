"""Pydantic schemas for the Unknown-Syntax Learning Loop and Human-in-the-Loop approval gate."""

from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field

from app.mapping.schema import MatchCriteria
from app.models.fact import FactCategory, FactState
from app.models.orm import ProposalStatus, UnknownStatus


class UnrecognisedCandidate(BaseModel):
    """Pydantic representation of an unrecognised configuration statement candidate."""

    id: str
    configuration_id: str
    vendor: str
    parser_type: str | None = None
    raw_line: str
    line_number: int
    normalized_path: str = ""
    tokens: list[str] = Field(default_factory=list)
    context: list[str] = Field(default_factory=list)
    security_relevant: bool = True
    status: UnknownStatus = UnknownStatus.PENDING
    created_at: datetime
    updated_at: datetime
    proposal_count: int = 0


class MappingProposal(BaseModel):
    """Pydantic representation of a candidate mapping proposal."""

    id: str
    unrecognised_statement_id: str
    proposed_fact_field: str
    proposed_value_extraction: Any = None
    proposed_value_type: str = "bool"
    proposed_state: FactState = FactState.PRESENT
    proposed_category: FactCategory = FactCategory.MANAGEMENT
    confidence: float = 0.8
    explanation: str = ""
    provider: str = "heuristic"
    status: ProposalStatus = ProposalStatus.PENDING
    match_criteria: MatchCriteria = Field(default_factory=MatchCriteria)
    created_at: datetime
    reviewed_at: datetime | None = None
    reviewer_notes: str | None = None


class CandidateDetailResponse(BaseModel):
    """Candidate details with associated proposals."""

    candidate: UnrecognisedCandidate
    proposals: list[MappingProposal] = Field(default_factory=list)


class ProposalGenerateRequest(BaseModel):
    """Request payload to generate a mapping proposal."""

    provider: str | None = Field(default=None, description="'heuristic' or 'ollama'")


class ProposalEditRequest(BaseModel):
    """Request payload to edit a candidate proposal before or during approval."""

    proposed_fact_field: str | None = None
    proposed_value_extraction: Any = None
    proposed_value_type: str | None = None
    proposed_state: FactState | None = None
    proposed_category: FactCategory | None = None
    match_criteria: MatchCriteria | None = None
    reviewer_notes: str | None = None


class ProposalApproveRequest(BaseModel):
    """Request payload to approve a mapping proposal."""

    reviewer_notes: str | None = Field(default="Approved by security administrator")
    target_rule_id: str | None = Field(default=None, description="Optional custom rule ID")


class ProposalRejectRequest(BaseModel):
    """Request payload to reject a mapping proposal."""

    reviewer_notes: str | None = Field(default="Rejected by security administrator")


class LearnedPackVersionInfo(BaseModel):
    """Information regarding a version of a learned vendor pack."""

    version: int
    filename: str
    created_at: datetime
    rules_count: int
    is_active: bool = False


class LearnedPackDetailResponse(BaseModel):
    """Summary of a vendor's learned YAML mapping pack and version history."""

    vendor: str
    pack_name: str
    active_version: int
    rules_count: int
    versions: list[LearnedPackVersionInfo] = Field(default_factory=list)
    active_pack_yaml: str = ""


class RollbackRequest(BaseModel):
    """Request to roll back a vendor's learned pack to a previous version."""

    target_version: int = Field(..., ge=0, description="Target version number to activate (0 for clean base)")
