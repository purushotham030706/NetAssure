"""Normalized security fact and evidence models."""

from datetime import datetime
from enum import Enum
from typing import Any, Literal
from pydantic import BaseModel, Field


class FactState(str, Enum):
    """Normalized state of a security attribute."""

    PRESENT = "PRESENT"
    ABSENT = "ABSENT"
    UNKNOWN = "UNKNOWN"
    CONFLICT = "CONFLICT"


class FactCategory(str, Enum):
    """Categorization of security baseline facts."""

    MANAGEMENT = "management"
    AUTHENTICATION = "authentication"
    SESSION = "session"
    SNMP = "snmp"
    LOGGING = "logging"
    TIME = "time"
    SERVICES = "services"
    CRYPTO = "crypto"
    NETWORK_POLICY = "network_policy"


class Evidence(BaseModel):
    """Preserves line-level provenance for security facts."""

    line_no: int = Field(..., ge=1, description="1-indexed line number in source configuration")
    raw: str = Field(..., description="Raw text of configuration line")
    context: list[str] = Field(
        default_factory=list,
        description="Hierarchy context path (e.g. ['line vty 0 15'])",
    )

    @property
    def context_path(self) -> str:
        """String representation of context hierarchy."""
        return " > ".join(self.context) if self.context else ""


class FactSource(BaseModel):
    """Origin tracking for normalized facts."""

    parser: str | None = None
    pack: str | None = None
    origin: Literal["builtin", "learned"] = "builtin"
    mapping_id: str | None = None
    mapping_version: int | None = None


class Fact(BaseModel):
    """Normalized vendor-neutral security fact.

    Keyed by dotted field ID (e.g. 'mgmt.ssh.version').
    """

    field: str = Field(
        ...,
        pattern=r"^[a-z0-9_]+(\.[a-z0-9_]+)*$",
        description="Dotted field identifier",
    )
    value: Any = Field(default=None, description="Extracted typed value")
    value_type: Literal["bool", "int", "string", "enum", "list"] | None = None
    state: FactState = Field(
        default=FactState.PRESENT,
        description="State: PRESENT, ABSENT, UNKNOWN, CONFLICT",
    )
    category: FactCategory = Field(
        default=FactCategory.MANAGEMENT,
        description="Security category",
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence score between 0.0 and 1.0",
    )
    evidence: list[Evidence] = Field(
        default_factory=list,
        description="Raw evidence lines supporting this fact",
    )
    source: FactSource | None = None
    vendor: str | None = None
    extracted_at: datetime | None = None
