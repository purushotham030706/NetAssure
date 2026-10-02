"""Pydantic schemas for declarative YAML vendor mapping packs."""

from typing import Any
from pydantic import BaseModel, Field

from app.models.fact import FactCategory, FactState


class MatchCriteria(BaseModel):
    """Declarative criteria for matching a configuration Statement."""

    exact_tokens: list[str] | None = Field(
        default=None,
        description="Exact case-insensitive sequence of tokens",
    )
    prefix_tokens: list[str] | None = Field(
        default=None,
        description="Initial case-insensitive sequence of tokens",
    )
    context_contains: str | None = Field(
        default=None,
        description="Sub-string required anywhere in parent context hierarchy",
    )
    context_equals: str | None = Field(
        default=None,
        description="Exact string required in parent context hierarchy",
    )
    path_contains: str | None = Field(
        default=None,
        description="Sub-string required in normalized_path",
    )
    path_equals: str | None = Field(
        default=None,
        description="Exact normalized_path string required",
    )
    pattern: str | None = Field(
        default=None,
        description="Regular expression to evaluate against raw statement text",
    )

    model_config = {
        "extra": "forbid",
    }


class EmittedFactSpec(BaseModel):
    """Specification of the canonical Fact emitted when a rule matches."""

    field: str = Field(
        ...,
        pattern=r"^[a-z0-9_]+(\.[a-z0-9_]+)*$",
        description="Canonical dotted field name (e.g. 'management.http.enabled')",
    )
    state: FactState = Field(
        default=FactState.PRESENT,
        description="Fact state: PRESENT, ABSENT, UNKNOWN, CONFLICT",
    )
    value: Any = Field(
        default=None,
        description="Literal typed value emitted",
    )
    value_from_group: str | None = Field(
        default=None,
        description="Name of regex group in match.pattern to extract value from",
    )
    value_type: str = Field(
        default="bool",
        description="Value type indicator ('bool', 'int', 'string', 'enum', 'list')",
    )
    category: FactCategory = Field(
        default=FactCategory.MANAGEMENT,
        description="Security category for the fact",
    )
    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Extraction confidence score between 0.0 and 1.0",
    )

    model_config = {
        "extra": "forbid",
    }


class MappingRule(BaseModel):
    """Single declarative mapping rule within a vendor pack."""

    id: str = Field(..., description="Unique identifier for the mapping rule")
    description: str = Field(default="", description="Human-readable description of rule intent")
    match: MatchCriteria = Field(..., description="Statement matching criteria")
    emits: EmittedFactSpec = Field(..., description="Canonical fact emission specification")

    model_config = {
        "extra": "forbid",
    }


class PackDefinition(BaseModel):
    """Declarative YAML vendor mapping pack definition."""

    vendor: str = Field(..., description="Target vendor identifier (e.g. 'cisco_iosxe')")
    pack_name: str = Field(..., description="Unique pack name")
    version: str = Field(default="1.0", description="Pack version")
    description: str = Field(default="", description="Pack documentation")
    covers: list[str] = Field(
        default_factory=list,
        description="List of canonical fact fields covered by this pack",
    )
    rules: list[MappingRule] = Field(
        default_factory=list,
        description="Ordered list of declarative mapping rules",
    )

    model_config = {
        "extra": "forbid",
    }
