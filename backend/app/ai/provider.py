"""Suggestion provider base abstraction."""

from abc import ABC, abstractmethod
from typing import Any
from pydantic import BaseModel, Field

from app.mapping.schema import MatchCriteria
from app.models.fact import FactCategory, FactState


class ProposedMapping(BaseModel):
    """Raw suggestion produced by a SuggestionProvider before persistence."""

    proposed_fact_field: str
    proposed_value_extraction: Any = None
    proposed_value_type: str = "bool"
    proposed_state: FactState = FactState.PRESENT
    proposed_category: FactCategory = FactCategory.MANAGEMENT
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)
    explanation: str = ""
    provider: str
    match_criteria: MatchCriteria = Field(default_factory=MatchCriteria)
    is_supported: bool = True
    rejection_reason: str | None = None


class SuggestionProvider(ABC):
    """Abstract interface for generating candidate mapping proposals for unknown configuration syntax."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Name/identifier of the provider (e.g. 'heuristic', 'ollama')."""
        pass

    @abstractmethod
    def generate_suggestion(
        self,
        raw_line: str,
        tokens: list[str],
        context: list[str],
        vendor: str,
    ) -> ProposedMapping | None:
        """Generate a structured candidate mapping proposal for an unrecognised statement.

        Must NOT execute shell commands or make external network calls.
        Must strictly validate proposed facts against the established canonical vocabulary.
        """
        pass
