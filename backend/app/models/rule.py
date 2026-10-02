"""Compliance rule and evaluation condition models."""

from enum import Enum
from typing import Any, Literal
from pydantic import BaseModel, Field


class RuleSeverity(str, Enum):
    """Rule severity classifications."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class RuleOperator(str, Enum):
    """Supported deterministic condition operators."""

    # Standard uppercase names specified in Phase 5
    EQUALS = "EQUALS"
    NOT_EQUALS = "NOT_EQUALS"
    GREATER_THAN = "GREATER_THAN"
    GREATER_THAN_OR_EQUAL = "GREATER_THAN_OR_EQUAL"
    LESS_THAN = "LESS_THAN"
    LESS_THAN_OR_EQUAL = "LESS_THAN_OR_EQUAL"
    CONTAINS = "CONTAINS"
    NOT_CONTAINS = "NOT_CONTAINS"
    IS_TRUE = "IS_TRUE"
    IS_FALSE = "IS_FALSE"
    EXISTS = "EXISTS"
    NOT_EXISTS = "NOT_EXISTS"

    # Blueprint lowercase aliases
    EQ = "eq"
    NE = "ne"
    GT = "gt"
    GTE = "gte"
    LT = "lt"
    LTE = "lte"
    IN = "in"
    NOT_IN = "not_in"
    REGEX = "regex"


class FrameworkReference(BaseModel):
    """Reference to an external security compliance framework control."""

    framework: str = Field(..., description="Framework name (e.g. 'NIST_SP_800_53', 'CIS', 'DISA_STIG')")
    control_id: str = Field(..., description="Verified control or benchmark ID (e.g. 'AC-17(2)', '2.2.1')")
    title: str | None = Field(default=None, description="Official title of the control")
    rationale: str | None = Field(default=None, description="Rationale for mapping to this rule")


class Condition(BaseModel):
    """Deterministic condition specification. Supports leaf and recursive boolean logic."""

    field: str | None = Field(default=None, description="Target dotted fact field")
    op: RuleOperator | str | None = Field(default=None, description="Comparison operator")
    value: Any = Field(default=None, description="Expected value for comparison")

    # Compound operators (Kleene tri-state short-circuit evaluation)
    all: list["Condition"] | None = Field(default=None, description="Logical AND of sub-conditions")
    any: list["Condition"] | None = Field(default=None, description="Logical OR of sub-conditions")
    not_: "Condition | None" = Field(default=None, alias="not", description="Logical NOT of sub-condition")

    model_config = {
        "populate_by_name": True,
    }


class Rule(BaseModel):
    """Declarative security compliance rule."""

    id: str = Field(..., description="Unique rule ID (e.g. NET-MGMT-001)")
    title: str = Field(..., description="Human-readable rule title")
    description: str | None = Field(default=None, description="Detailed explanation of the rule")
    intent: str | None = Field(default=None, description="Security rationale for the check")
    category: str = Field(default="management", description="Security category")
    severity: RuleSeverity = Field(default=RuleSeverity.MEDIUM, description="Rule severity")
    applies_to: dict[str, Any] | None = Field(
        default=None,
        description="Device type/vendor scope constraints",
    )
    applies_if: Condition | None = Field(
        default=None,
        description="Precondition for rule applicability",
    )
    condition: Condition = Field(..., description="Condition expression")
    on_absent: Literal["FAIL", "UNKNOWN", "NOT_APPLICABLE", "PASS_DEFAULT"] = Field(
        default="UNKNOWN",
        description="Outcome if target fact is ABSENT",
    )
    on_unknown: Literal["FAIL", "UNKNOWN", "NOT_APPLICABLE", "PASS_DEFAULT"] = Field(
        default="UNKNOWN",
        description="Outcome if target fact is UNKNOWN",
    )
    weight_override: int | None = Field(default=None, description="Optional weight override")
    framework_refs: list[str] = Field(
        default_factory=list,
        description="References to control standards string identifiers",
    )
    framework_references: list[FrameworkReference] = Field(
        default_factory=list,
        description="Structured verified framework control references",
    )
    remediation: str | dict[str, Any] | None = Field(
        default=None,
        description="Non-executable remediation guidance",
    )
