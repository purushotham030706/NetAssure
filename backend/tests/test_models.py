"""Unit tests for foundational Pydantic models."""

import pytest
from pydantic import ValidationError

from app.models import (
    Condition,
    Coverage,
    Detection,
    Device,
    Evidence,
    Fact,
    FactCategory,
    FactSource,
    FactState,
    Finding,
    FindingStatus,
    Rule,
    RuleOperator,
    RuleSeverity,
    SecurityState,
    Statement,
    Unrecognised,
)


def test_statement_model_instantiation():
    """Verify Statement preserves line_no, raw, context, and tokens."""
    stmt = Statement(
        line_no=42,
        raw=" transport input telnet ssh",
        context=["line vty 0 4"],
        tokens=["transport", "input", "telnet", "ssh"],
    )
    assert stmt.line_no == 42
    assert stmt.raw == " transport input telnet ssh"
    assert stmt.context == ["line vty 0 4"]
    assert stmt.tokens == ["transport", "input", "telnet", "ssh"]


def test_statement_invalid_line_no():
    """Verify Statement requires line_no >= 1."""
    with pytest.raises(ValidationError):
        Statement(line_no=0, raw="version 16.12")


def test_evidence_model():
    """Verify Evidence preserves line_no, raw, context, and context_path helper."""
    ev = Evidence(
        line_no=15,
        raw="ip ssh version 2",
        context=["global"],
    )
    assert ev.line_no == 15
    assert ev.raw == "ip ssh version 2"
    assert ev.context == ["global"]
    assert ev.context_path == "global"


def test_fact_states():
    """Verify all 4 required fact states: PRESENT, ABSENT, UNKNOWN, CONFLICT."""
    assert FactState.PRESENT == "PRESENT"
    assert FactState.ABSENT == "ABSENT"
    assert FactState.UNKNOWN == "UNKNOWN"
    assert FactState.CONFLICT == "CONFLICT"

    for state in [FactState.PRESENT, FactState.ABSENT, FactState.UNKNOWN, FactState.CONFLICT]:
        fact = Fact(
            field="mgmt.ssh.version",
            value=2,
            value_type="int",
            state=state,
            category=FactCategory.MANAGEMENT,
            confidence=1.0,
        )
        assert fact.state == state


def test_fact_confidence_bounds():
    """Verify fact confidence must be bounded between 0.0 and 1.0."""
    # Valid bounds
    Fact(field="mgmt.ssh.version", value=2, state=FactState.PRESENT, confidence=0.0)
    Fact(field="mgmt.ssh.version", value=2, state=FactState.PRESENT, confidence=0.5)
    Fact(field="mgmt.ssh.version", value=2, state=FactState.PRESENT, confidence=1.0)

    # Invalid: < 0.0
    with pytest.raises(ValidationError):
        Fact(field="mgmt.ssh.version", value=2, state=FactState.PRESENT, confidence=-0.1)

    # Invalid: > 1.0
    with pytest.raises(ValidationError):
        Fact(field="mgmt.ssh.version", value=2, state=FactState.PRESENT, confidence=1.01)


def test_fact_field_name_pattern():
    """Verify fact field requires dotted lowercase alphanumeric identifier."""
    # Valid
    f = Fact(field="mgmt.ssh.version", state=FactState.PRESENT, confidence=0.9)
    assert f.field == "mgmt.ssh.version"

    # Invalid: uppercase or spaces or special chars
    with pytest.raises(ValidationError):
        Fact(field="Mgmt.SSH.Version", state=FactState.PRESENT, confidence=0.9)


def test_security_state_model():
    """Verify SecurityState contains schema_version, device, facts, unrecognised, coverage."""
    device = Device(
        device_id="dev-001",
        hostname="Core-Router-01",
        vendor="cisco",
        os="ios_xe",
        device_type="router",
        environment="prod",
        detection=Detection(method="fingerprint", confidence=0.95),
    )

    fact = Fact(
        field="mgmt.ssh.version",
        value=2,
        value_type="int",
        state=FactState.PRESENT,
        category=FactCategory.MANAGEMENT,
        confidence=1.0,
        evidence=[Evidence(line_no=20, raw="ip ssh version 2", context=[])],
        source=FactSource(parser="indent_cli", pack="cisco_ios", origin="builtin"),
    )

    unrec = Unrecognised(
        line_no=55,
        raw="custom-cmd enabled",
        context=[],
        security_relevant=True,
    )

    coverage = Coverage(
        total_statements=100,
        mapped=85,
        unrecognised_security_candidates=1,
        unparsed_other=14,
    )

    state = SecurityState(
        schema_version="1.0",
        device=device,
        facts={"mgmt.ssh.version": fact},
        unrecognised=[unrec],
        coverage=coverage,
    )

    assert state.schema_version == "1.0"
    assert state.device.hostname == "Core-Router-01"
    assert "mgmt.ssh.version" in state.facts
    assert len(state.unrecognised) == 1
    assert state.coverage.total_statements == 100


def test_rule_and_recursive_condition():
    """Verify Rule and recursive Condition models."""
    cond = Condition(
        all=[
            Condition(field="mgmt.telnet.enabled", op=RuleOperator.EQ, value=False),
            Condition(field="mgmt.ssh.version", op=RuleOperator.EQ, value=2),
        ]
    )

    rule = Rule(
        id="MGMT-001",
        title="Telnet management must be disabled",
        intent="Cleartext remote administration must not be available",
        condition=cond,
        on_absent="FAIL",
        on_unknown="UNKNOWN",
        severity=RuleSeverity.CRITICAL,
        framework_refs=["NIST-AC17", "STIG-TBV-001"],
    )

    assert rule.id == "MGMT-001"
    assert rule.severity == RuleSeverity.CRITICAL
    assert rule.condition.all is not None
    assert len(rule.condition.all) == 2


def test_finding_model():
    """Verify Finding records status, severity, actual/expected, and evidence chain."""
    finding = Finding(
        rule_id="MGMT-001",
        status=FindingStatus.FAIL,
        severity=RuleSeverity.CRITICAL,
        field="mgmt.telnet.enabled",
        actual=True,
        expected=False,
        evidence=[
            Evidence(
                line_no=60,
                raw=" transport input telnet ssh",
                context=["line vty 0 4"],
            )
        ],
        framework_refs=["NIST-AC17"],
        message="Telnet was found enabled in VTY line configuration",
    )

    assert finding.status == FindingStatus.FAIL
    assert finding.severity == RuleSeverity.CRITICAL
    assert len(finding.evidence) == 1
    assert finding.evidence[0].context == ["line vty 0 4"]
