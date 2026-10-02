"""Device metadata and audit coverage models."""

from typing import Literal
from pydantic import BaseModel, Field


class Detection(BaseModel):
    """Detection method and confidence."""

    method: str = Field(..., description="Detection method (e.g. fingerprint, metadata, header)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence 0.0-1.0")


class Device(BaseModel):
    """Metadata describing a target network device."""

    device_id: str = Field(..., description="Unique device identifier")
    hostname: str = Field(..., description="Configured hostname or filename fallback")
    vendor: str = Field(..., description="Identified device vendor (e.g. cisco, fortinet, juniper)")
    model: str | None = None
    os: str | None = None
    version: str | None = None
    device_type: Literal["firewall", "router", "switch", "other"] = "other"
    environment: Literal["prod", "staging", "lab", "unknown"] = "unknown"
    detection: Detection | None = None


class Coverage(BaseModel):
    """Configuration statement parsing and normalization coverage metrics."""

    total_statements: int = Field(default=0, ge=0)
    mapped: int = Field(default=0, ge=0)
    unrecognised_security_candidates: int = Field(default=0, ge=0)
    unparsed_other: int = Field(default=0, ge=0)
