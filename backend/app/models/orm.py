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
