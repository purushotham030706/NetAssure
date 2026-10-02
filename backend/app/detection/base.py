"""Vendor detection interface and result models."""

from abc import ABC, abstractmethod
from pydantic import BaseModel, Field


class DetectionResult(BaseModel):
    """Result of deterministic fingerprinting vendor detection."""

    vendor: str = Field(..., description="Detected vendor name (e.g. 'cisco' or 'UNKNOWN')")
    device_type: str = Field(default="other", description="Identified device type ('router', 'switch', 'firewall', 'other')")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence 0.0 to 1.0")
    evidence: list[str] = Field(default_factory=list, description="Fingerprint lines supporting the detection")
    method: str = Field(default="fingerprint", description="Detection technique used")


class BaseDetector(ABC):
    """Abstract interface for vendor detectors."""

    @abstractmethod
    def detect(self, text: str) -> DetectionResult:
        """Inspect configuration text and return detection result."""
        pass
