"""Canonical SecurityState and Unrecognised statements models."""

from typing import Literal
from pydantic import BaseModel, Field

from app.models.device import Coverage, Device
from app.models.fact import Fact


class Unrecognised(BaseModel):
    """Statement that was not mapped by vendor packs."""

    line_no: int = Field(..., ge=1, description="1-indexed line number in source configuration")
    raw: str = Field(..., description="Raw text of the statement")
    context: list[str] = Field(default_factory=list, description="Hierarchy context path")
    security_relevant: bool = Field(
        default=False,
        description="Whether heuristic triage flagged this statement as security-relevant",
    )
    suggestion_id: str | None = Field(
        default=None,
        description="Linked AI/catalogue suggestion ID if proposed",
    )


class SecurityState(BaseModel):
    """Canonical, vendor-neutral security posture representation for a device.

    Implements schema: netassure/security-state.schema.json
    """

    schema_version: Literal["1.0"] = "1.0"
    device: Device
    facts: dict[str, Fact] = Field(
        default_factory=dict,
        description="Flat map of Fact objects keyed by dotted field ID",
    )
    unrecognised: list[Unrecognised] = Field(
        default_factory=list,
        description="List of unrecognised statements",
    )
    coverage: Coverage = Field(
        default_factory=Coverage,
        description="Statement coverage breakdown",
    )
