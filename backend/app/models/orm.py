"""SQLAlchemy ORM models for the ingestion and storage foundation.

Implements tables: devices, configurations, audit_runs per architecture spec §17.
Original unredacted configuration text is NEVER persisted.
"""

from datetime import datetime
from enum import Enum
import uuid

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.db import Base


class ConfigStatus(str, Enum):
    """Configuration lifecycle status state machine."""

    RECEIVED = "RECEIVED"
    VALIDATED = "VALIDATED"
    REDACTED = "REDACTED"
    STORED = "STORED"
    READY_FOR_AUDIT = "READY_FOR_AUDIT"
    FAILED = "FAILED"


class AuditStatus(str, Enum):
    """Audit run execution status."""

    PENDING = "PENDING"
    QUEUED = "QUEUED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class DeviceModel(Base):
    """Network device entity."""

    __tablename__ = "devices"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    hostname = Column(String(255), nullable=False, index=True)
    vendor = Column(String(64), nullable=False, default="UNKNOWN", index=True)
    model = Column(String(128), nullable=True)
    os = Column(String(64), nullable=True)
    version = Column(String(64), nullable=True)
    device_type = Column(String(64), nullable=False, default="other")
    environment = Column(String(64), nullable=False, default="unknown")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship to uploaded configurations
    configurations = relationship(
        "ConfigurationModel",
        back_populates="device",
        cascade="all, delete-orphan",
    )


class ConfigurationModel(Base):
    """Stored network configuration artifact (redacted only)."""

    __tablename__ = "configurations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    device_id = Column(String(36), ForeignKey("devices.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    sha256 = Column(String(64), nullable=False, index=True)
    size_bytes = Column(Integer, nullable=False)
    vendor = Column(String(64), nullable=False, default="UNKNOWN")
    storage_path = Column(String(512), nullable=False)
    redacted_content = Column(Text, nullable=False)
    status = Column(String(32), nullable=False, default=ConfigStatus.READY_FOR_AUDIT.value)
    redaction_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    device = relationship("DeviceModel", back_populates="configurations")
    audit_runs = relationship(
        "AuditRunModel",
        back_populates="configuration",
        cascade="all, delete-orphan",
    )
    unrecognised_statements = relationship(
        "UnrecognisedStatementModel",
        back_populates="configuration",
        cascade="all, delete-orphan",
    )


class AuditRunModel(Base):
    """Audit evaluation run tied to a configuration."""

    __tablename__ = "audit_runs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    configuration_id = Column(
        String(36), ForeignKey("configurations.id"), nullable=False, index=True
    )
    status = Column(String(32), nullable=False, default=AuditStatus.PENDING.value, index=True)
    pipeline_stage = Column(String(32), nullable=False, default="INGESTED")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    configuration = relationship("ConfigurationModel", back_populates="audit_runs")


class UnknownStatus(str, Enum):
    """Lifecycle status of an unrecognised statement candidate."""

    PENDING = "PENDING"
    REVIEWED = "REVIEWED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ProposalStatus(str, Enum):
    """Lifecycle status of a mapping proposal."""

    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    EDITED = "EDITED"


class UnrecognisedStatementModel(Base):
    """Persistent storage for unrecognised security-relevant configuration statements."""

    __tablename__ = "unrecognised_statements"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    configuration_id = Column(
        String(36), ForeignKey("configurations.id"), nullable=False, index=True
    )
    vendor = Column(String(64), nullable=False, index=True)
    parser_type = Column(String(64), nullable=True)
    raw_line = Column(Text, nullable=False)
    line_number = Column(Integer, nullable=False)
    normalized_path = Column(String(512), nullable=False, default="")
    tokens_json = Column(Text, nullable=False, default="[]")
    context_json = Column(Text, nullable=False, default="[]")
    security_relevant = Column(Integer, nullable=False, default=1)  # 1=True, 0=False
    status = Column(String(32), nullable=False, default=UnknownStatus.PENDING.value, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    configuration = relationship("ConfigurationModel", back_populates="unrecognised_statements")
    proposals = relationship(
        "MappingProposalModel",
        back_populates="unrecognised_statement",
        cascade="all, delete-orphan",
    )


class MappingProposalModel(Base):
    """Candidate mapping proposal generated for an unrecognised statement."""

    __tablename__ = "mapping_proposals"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    unrecognised_statement_id = Column(
        String(36), ForeignKey("unrecognised_statements.id"), nullable=False, index=True
    )
    proposed_fact_field = Column(String(128), nullable=False)
    proposed_value_extraction = Column(Text, nullable=True)  # JSON or string representation
    proposed_value_type = Column(String(32), nullable=False, default="bool")
    proposed_state = Column(String(32), nullable=False, default="PRESENT")
    proposed_category = Column(String(64), nullable=False, default="management")
    confidence = Column(String(16), nullable=False, default="0.8")
    explanation = Column(Text, nullable=False, default="")
    provider = Column(String(64), nullable=False, default="heuristic")
    status = Column(String(32), nullable=False, default=ProposalStatus.PENDING.value, index=True)
    match_criteria_json = Column(Text, nullable=False, default="{}")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    reviewed_at = Column(DateTime, nullable=True)
    reviewer_notes = Column(Text, nullable=True)

    unrecognised_statement = relationship(
        "UnrecognisedStatementModel", back_populates="proposals"
    )

