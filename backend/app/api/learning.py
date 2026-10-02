"""REST API endpoints for the Unknown-Syntax Learning Loop and Human-in-the-Loop approval gate."""

from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.learning.schemas import (
    CandidateDetailResponse,
    LearnedPackDetailResponse,
    MappingProposal,
    ProposalApproveRequest,
    ProposalEditRequest,
    ProposalGenerateRequest,
    ProposalRejectRequest,
    RollbackRequest,
    UnrecognisedCandidate,
)
from app.learning.service import LearningService
from app.models.orm import ConfigurationModel

router = APIRouter(prefix="/learning", tags=["Learning Loop"])


@router.get("/unknown", response_model=list[UnrecognisedCandidate])
def list_unknown_candidates(
    vendor: str | None = Query(None, description="Filter by vendor name"),
    security_only: bool = Query(True, description="Filter for security-relevant statements only"),
    status: str | None = Query(None, description="Filter by candidate status (PENDING, REVIEWED, APPROVED, REJECTED)"),
    db: Session = Depends(get_db),
) -> list[UnrecognisedCandidate]:
    """Retrieve queue of unrecognised configuration statements awaiting review or mapping."""
    service = LearningService(db)
    return service.list_candidates(vendor=vendor, security_only=security_only, status=status)


@router.post("/harvest/{configuration_id}", response_model=list[UnrecognisedCandidate])
def harvest_candidates_from_config(
    configuration_id: str,
    db: Session = Depends(get_db),
) -> list[UnrecognisedCandidate]:
    """Harvest unrecognised statements from an ingested configuration into the review queue."""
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

    service = LearningService(db)
    service.populate_candidates_for_config(config)
    return service.list_candidates(vendor=config.vendor, security_only=True)


@router.get("/unknown/{candidate_id}", response_model=CandidateDetailResponse)
def get_unknown_candidate(
    candidate_id: str,
    db: Session = Depends(get_db),
) -> CandidateDetailResponse:
    """Retrieve detailed candidate information including existing mapping proposals."""
    service = LearningService(db)
    detail = service.get_candidate_detail(candidate_id)
    if not detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Candidate statement with ID '{candidate_id}' not found",
        )
    return detail


@router.post("/unknown/{candidate_id}/propose", response_model=MappingProposal, status_code=status.HTTP_201_CREATED)
def generate_candidate_proposal(
    candidate_id: str,
    body: ProposalGenerateRequest | None = None,
    db: Session = Depends(get_db),
) -> MappingProposal:
    """Invoke local suggestion provider (heuristic or Ollama) to generate a candidate mapping proposal."""
    service = LearningService(db)
    provider_name = body.provider if body else None
    try:
        return service.generate_proposal(candidate_id, preferred_provider=provider_name)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        )


@router.post("/proposals/{proposal_id}/edit", response_model=MappingProposal)
def edit_proposal(
    proposal_id: str,
    body: ProposalEditRequest,
    db: Session = Depends(get_db),
) -> MappingProposal:
    """Edit candidate mapping proposal before or during human review."""
    service = LearningService(db)
    try:
        return service.edit_proposal(proposal_id, body)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        )


@router.post("/proposals/{proposal_id}/approve", response_model=dict[str, Any])
def approve_proposal(
    proposal_id: str,
    body: ProposalApproveRequest | None = None,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Human Administrator Approval Gate.

    Converts an approved proposal into an immutable, versioned YAML mapping pack,
    updates runtime mapping engines, and transitions candidate status.
    """
    service = LearningService(db)
    req = body or ProposalApproveRequest()
    try:
        proposal, pack, version_num = service.approve_proposal(proposal_id, req)
        return {
            "message": f"Proposal successfully approved and persisted as version v{version_num}.0",
            "proposal": proposal.model_dump(),
            "pack_vendor": pack.vendor,
            "active_version": version_num,
            "rules_count": len(pack.rules),
        }
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        )


@router.post("/proposals/{proposal_id}/reject", response_model=MappingProposal)
def reject_proposal(
    proposal_id: str,
    body: ProposalRejectRequest | None = None,
    db: Session = Depends(get_db),
) -> MappingProposal:
    """Reject a candidate mapping proposal."""
    service = LearningService(db)
    req = body or ProposalRejectRequest()
    try:
        return service.reject_proposal(proposal_id, req)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        )


@router.get("/packs/{vendor}", response_model=LearnedPackDetailResponse)
def get_vendor_learned_pack(
    vendor: str,
    db: Session = Depends(get_db),
) -> LearnedPackDetailResponse:
    """Retrieve version history, active rules, and active YAML for a vendor's learned pack."""
    service = LearningService(db)
    try:
        return service.pack_persistence.get_pack_details(vendor)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        )


@router.post("/packs/{vendor}/rollback", response_model=LearnedPackDetailResponse)
def rollback_vendor_learned_pack(
    vendor: str,
    body: RollbackRequest,
    db: Session = Depends(get_db),
) -> LearnedPackDetailResponse:
    """Roll back a vendor's learned mapping pack to a previous version."""
    service = LearningService(db)
    try:
        return service.rollback_pack(vendor, body)
    except FileNotFoundError as err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(err),
        )
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        )
