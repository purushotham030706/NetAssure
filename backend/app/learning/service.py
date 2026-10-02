"""Human-in-the-Loop approval gate service for NetAssure.

Orchestrates:
1. Harvesting unrecognised security-relevant statements from parsed configurations
2. Generating proposals via SuggestionManager (Heuristic + optional Ollama)
3. Persisting candidate statements and proposals in SQLite
4. Review, edit, approval, and rejection of proposals
5. Compiling approved proposals into versioned YAML packs via PackPersistenceService
6. Synchronizing the runtime MappingEngine registry
"""

from datetime import datetime, timezone
import json
import logging
from typing import Any
import uuid
from sqlalchemy.orm import Session

from app.ai.manager import default_suggestion_manager
from app.learning.pack_service import default_pack_persistence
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
from app.learning.vocabulary import (
    get_category_for_field,
    is_valid_canonical_field,
    normalize_canonical_field,
)
from app.mapping.engine import default_mapping_engine
from app.mapping.schema import EmittedFactSpec, MappingRule, MatchCriteria, PackDefinition
from app.models.fact import FactCategory, FactState
from app.models.orm import (
    ConfigurationModel,
    MappingProposalModel,
    ProposalStatus,
    UnknownStatus,
    UnrecognisedStatementModel,
)
from app.parsers.registry import get_parser

logger = logging.getLogger(__name__)


class LearningService:
    """Service handling the lifecycle of unknown candidates and human approval."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.suggestion_manager = default_suggestion_manager
        self.pack_persistence = default_pack_persistence

    def populate_candidates_for_config(
        self,
        config: ConfigurationModel,
    ) -> list[UnrecognisedStatementModel]:
        """Parse configuration and extract unrecognised statements into candidate database."""
        parser = get_parser(config.vendor)
        if not parser:
            return []

        statements = parser.parse(config.redacted_content, configuration_id=config.id)
        facts, unrecognised, coverage = default_mapping_engine.map_statements(
            statements,
            vendor=config.vendor,
            configuration_id=config.id,
        )

        candidates: list[UnrecognisedStatementModel] = []
        for unrec in unrecognised:
            # Check if this statement already exists for this configuration
            existing = (
                self.db.query(UnrecognisedStatementModel)
                .filter(
                    UnrecognisedStatementModel.configuration_id == config.id,
                    UnrecognisedStatementModel.line_number == unrec.line_no,
                    UnrecognisedStatementModel.raw_line == unrec.raw,
                )
                .first()
            )
            if existing:
                candidates.append(existing)
                continue

            # Find parsed statement tokens
            matching_stmt = next((s for s in statements if s.line_no == unrec.line_no), None)
            tokens = matching_stmt.tokens if matching_stmt else unrec.raw.strip().split()
            norm_path = matching_stmt.normalized_path if matching_stmt else ""
            parser_type = matching_stmt.parser_type if matching_stmt else parser.parser_type

            cand = UnrecognisedStatementModel(
                id=str(uuid.uuid4()),
                configuration_id=config.id,
                vendor=config.vendor,
                parser_type=parser_type,
                raw_line=unrec.raw,
                line_number=unrec.line_no,
                normalized_path=norm_path,
                tokens_json=json.dumps(tokens),
                context_json=json.dumps(unrec.context),
                security_relevant=1 if unrec.security_relevant else 0,
                status=UnknownStatus.PENDING.value,
            )
            self.db.add(cand)
            candidates.append(cand)

        self.db.commit()
        return candidates

    def list_candidates(
        self,
        vendor: str | None = None,
        security_only: bool = True,
        status: str | None = None,
    ) -> list[UnrecognisedCandidate]:
        """List unrecognised candidates matching filter criteria."""
        query = self.db.query(UnrecognisedStatementModel)

        if vendor:
            query = query.filter(UnrecognisedStatementModel.vendor == vendor.strip().lower())
        if security_only:
            query = query.filter(UnrecognisedStatementModel.security_relevant == 1)
        if status:
            query = query.filter(UnrecognisedStatementModel.status == status.upper())

        models = query.order_by(UnrecognisedStatementModel.created_at.desc()).all()

        results: list[UnrecognisedCandidate] = []
        for m in models:
            results.append(
                UnrecognisedCandidate(
                    id=m.id,
                    configuration_id=m.configuration_id,
                    vendor=m.vendor,
                    parser_type=m.parser_type,
                    raw_line=m.raw_line,
                    line_number=m.line_number,
                    normalized_path=m.normalized_path,
                    tokens=json.loads(m.tokens_json),
                    context=json.loads(m.context_json),
                    security_relevant=bool(m.security_relevant),
                    status=UnknownStatus(m.status),
                    created_at=m.created_at,
                    updated_at=m.updated_at,
                    proposal_count=len(m.proposals),
                )
            )
        return results

    def get_candidate_detail(self, candidate_id: str) -> CandidateDetailResponse | None:
        """Retrieve candidate details and associated mapping proposals."""
        cand = (
            self.db.query(UnrecognisedStatementModel)
            .filter(UnrecognisedStatementModel.id == candidate_id)
            .first()
        )
        if not cand:
            return None

        candidate_obj = UnrecognisedCandidate(
            id=cand.id,
            configuration_id=cand.configuration_id,
            vendor=cand.vendor,
            parser_type=cand.parser_type,
            raw_line=cand.raw_line,
            line_number=cand.line_number,
            normalized_path=cand.normalized_path,
            tokens=json.loads(cand.tokens_json),
            context=json.loads(cand.context_json),
            security_relevant=bool(cand.security_relevant),
            status=UnknownStatus(cand.status),
            created_at=cand.created_at,
            updated_at=cand.updated_at,
            proposal_count=len(cand.proposals),
        )

        proposals_list: list[MappingProposal] = []
        for p in cand.proposals:
            proposals_list.append(self._to_pydantic_proposal(p))

        return CandidateDetailResponse(
            candidate=candidate_obj,
            proposals=proposals_list,
        )

    def generate_proposal(
        self,
        candidate_id: str,
        preferred_provider: str | None = None,
    ) -> MappingProposal:
        """Invoke suggestion provider to generate candidate mapping proposal for an unrecognised statement."""
        cand = (
            self.db.query(UnrecognisedStatementModel)
            .filter(UnrecognisedStatementModel.id == candidate_id)
            .first()
        )
        if not cand:
            raise ValueError(f"Candidate with ID '{candidate_id}' not found")

        tokens = json.loads(cand.tokens_json)
        context = json.loads(cand.context_json)

        suggestion = self.suggestion_manager.suggest(
            raw_line=cand.raw_line,
            tokens=tokens,
            context=context,
            vendor=cand.vendor,
            preferred_provider=preferred_provider,
        )

        if not suggestion:
            raise ValueError(
                f"No mapping proposal could be generated for statement '{cand.raw_line.strip()}' by provider"
            )

        if not is_valid_canonical_field(suggestion.proposed_fact_field):
            raise ValueError(
                f"Generated proposal violates canonical constraints: unapproved field '{suggestion.proposed_fact_field}'"
            )

        # Build DB model
        prop_id = str(uuid.uuid4())
        proposal_model = MappingProposalModel(
            id=prop_id,
            unrecognised_statement_id=cand.id,
            proposed_fact_field=suggestion.proposed_fact_field,
            proposed_value_extraction=json.dumps(suggestion.proposed_value_extraction),
            proposed_value_type=suggestion.proposed_value_type,
            proposed_state=suggestion.proposed_state.value,
            proposed_category=suggestion.proposed_category.value,
            confidence=f"{suggestion.confidence:.2f}",
            explanation=suggestion.explanation,
            provider=suggestion.provider,
            status=ProposalStatus.PENDING.value,
            match_criteria_json=json.dumps(suggestion.match_criteria.model_dump(exclude_none=True)),
        )

        self.db.add(proposal_model)
        # Update candidate status
        if cand.status == UnknownStatus.PENDING.value:
            cand.status = UnknownStatus.REVIEWED.value
        self.db.commit()

        return self._to_pydantic_proposal(proposal_model)

    def edit_proposal(
        self,
        proposal_id: str,
        edit_req: ProposalEditRequest,
    ) -> MappingProposal:
        """Edit a proposal's proposed fact, value, or match criteria."""
        prop = (
            self.db.query(MappingProposalModel)
            .filter(MappingProposalModel.id == proposal_id)
            .first()
        )
        if not prop:
            raise ValueError(f"Proposal with ID '{proposal_id}' not found")

        if edit_req.proposed_fact_field:
            canonical_field = normalize_canonical_field(edit_req.proposed_fact_field)
            if not is_valid_canonical_field(canonical_field):
                raise ValueError(
                    f"Invalid canonical field '{edit_req.proposed_fact_field}'. Must match NetAssure vocabulary."
                )
            prop.proposed_fact_field = canonical_field
            prop.proposed_category = get_category_for_field(canonical_field).value

        if edit_req.proposed_value_extraction is not None:
            prop.proposed_value_extraction = json.dumps(edit_req.proposed_value_extraction)

        if edit_req.proposed_value_type:
            prop.proposed_value_type = edit_req.proposed_value_type

        if edit_req.proposed_state:
            prop.proposed_state = edit_req.proposed_state.value

        if edit_req.proposed_category:
            prop.proposed_category = edit_req.proposed_category.value

        if edit_req.match_criteria:
            prop.match_criteria_json = json.dumps(
                edit_req.match_criteria.model_dump(exclude_none=True)
            )

        if edit_req.reviewer_notes:
            prop.reviewer_notes = edit_req.reviewer_notes

        prop.status = ProposalStatus.EDITED.value
        self.db.commit()

        return self._to_pydantic_proposal(prop)

    def approve_proposal(
        self,
        proposal_id: str,
        approve_req: ProposalApproveRequest,
    ) -> tuple[MappingProposal, PackDefinition, int]:
        """Approve candidate proposal, converting it into a persistent versioned YAML mapping pack."""
        prop = (
            self.db.query(MappingProposalModel)
            .filter(MappingProposalModel.id == proposal_id)
            .first()
        )
        if not prop:
            raise ValueError(f"Proposal with ID '{proposal_id}' not found")

        cand = prop.unrecognised_statement
        if not cand:
            raise ValueError(f"Orphaned proposal '{proposal_id}' without associated candidate")

        # 1. Validate canonical fact
        canonical_field = normalize_canonical_field(prop.proposed_fact_field)
        if not is_valid_canonical_field(canonical_field):
            raise ValueError(
                f"Cannot approve proposal: unapproved canonical field '{canonical_field}'"
            )

        # 2. Reconstruct MatchCriteria
        match_crit_dict = json.loads(prop.match_criteria_json)
        match_crit = MatchCriteria.model_validate(match_crit_dict)

        # 3. Reconstruct value extraction
        raw_val = (
            json.loads(prop.proposed_value_extraction)
            if prop.proposed_value_extraction is not None
            else None
        )

        rule_id = (
            approve_req.target_rule_id
            or f"learned_{cand.vendor}_{canonical_field.replace('.', '_')}_{uuid.uuid4().hex[:6]}"
        )

        emitted = EmittedFactSpec(
            field=canonical_field,
            state=FactState(prop.proposed_state),
            value=raw_val,
            value_type=prop.proposed_value_type,
            category=FactCategory(prop.proposed_category),
            confidence=1.0,  # Human approved implies 1.0 confidence
        )

        mapping_rule = MappingRule(
            id=rule_id,
            description=f"Human-approved learned rule from line: {cand.raw_line.strip()} ({approve_req.reviewer_notes or ''})",
            match=match_crit,
            emits=emitted,
        )

        # 4. Save to versioned YAML pack and reload registry
        updated_pack, version_num = self.pack_persistence.append_rule_and_save(
            vendor=cand.vendor,
            rule=mapping_rule,
            notes=approve_req.reviewer_notes,
        )

        # 5. Transition proposal and candidate statuses
        prop.status = ProposalStatus.APPROVED.value
        prop.reviewed_at = datetime.now(timezone.utc)
        prop.reviewer_notes = approve_req.reviewer_notes

        cand.status = UnknownStatus.APPROVED.value
        self.db.commit()

        return self._to_pydantic_proposal(prop), updated_pack, version_num

    def reject_proposal(
        self,
        proposal_id: str,
        reject_req: ProposalRejectRequest,
    ) -> MappingProposal:
        """Reject a candidate mapping proposal."""
        prop = (
            self.db.query(MappingProposalModel)
            .filter(MappingProposalModel.id == proposal_id)
            .first()
        )
        if not prop:
            raise ValueError(f"Proposal with ID '{proposal_id}' not found")

        prop.status = ProposalStatus.REJECTED.value
        prop.reviewed_at = datetime.now(timezone.utc)
        prop.reviewer_notes = reject_req.reviewer_notes

        cand = prop.unrecognised_statement
        if cand:
            cand.status = UnknownStatus.REJECTED.value

        self.db.commit()
        return self._to_pydantic_proposal(prop)

    def rollback_pack(
        self,
        vendor: str,
        rollback_req: RollbackRequest,
    ) -> LearnedPackDetailResponse:
        """Roll back vendor's learned pack to a designated previous version."""
        self.pack_persistence.rollback(vendor, rollback_req.target_version)
        return self.pack_persistence.get_pack_details(vendor)

    def _to_pydantic_proposal(self, model: MappingProposalModel) -> MappingProposal:
        """Convert ORM model to Pydantic MappingProposal."""
        val = (
            json.loads(model.proposed_value_extraction)
            if model.proposed_value_extraction is not None
            else None
        )
        match_dict = json.loads(model.match_criteria_json)
        match_crit = MatchCriteria.model_validate(match_dict)

        return MappingProposal(
            id=model.id,
            unrecognised_statement_id=model.unrecognised_statement_id,
            proposed_fact_field=model.proposed_fact_field,
            proposed_value_extraction=val,
            proposed_value_type=model.proposed_value_type,
            proposed_state=FactState(model.proposed_state),
            proposed_category=FactCategory(model.proposed_category),
            confidence=float(model.confidence),
            explanation=model.explanation,
            provider=model.provider,
            status=ProposalStatus(model.status),
            match_criteria=match_crit,
            created_at=model.created_at,
            reviewed_at=model.reviewed_at,
            reviewer_notes=model.reviewer_notes,
        )
