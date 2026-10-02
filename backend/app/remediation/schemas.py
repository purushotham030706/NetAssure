from pydantic import BaseModel, Field
from typing import Any, Literal
from app.models.fact import Fact, Evidence as RawEvidence
from app.models.statement import Statement as ParsedStatement

class Remediation(BaseModel):
    """Deterministic remediation guidance."""
    vendor: str
    action_type: Literal["add", "remove", "modify", "manual", "unknown"]
    commands: list[str] = Field(default_factory=list)
    prerequisites: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    description: str

class ConditionEvaluation(BaseModel):
    """Represents a rule condition evaluation step."""
    condition: str
    expected: Any
    actual: Any
    result: bool
    message: str | None = None

class EvidenceChain(BaseModel):
    """Full end-to-end evidence chain for a finding."""
    finding_id: str
    rule_id: str
    verdict: str
    canonical_facts: list[Fact]
    parsed_statements: list[ParsedStatement]
    raw_evidence: list[RawEvidence]
    condition_evaluations: list[ConditionEvaluation]
    remediations: list[Remediation]
