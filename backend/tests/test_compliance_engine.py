"""Comprehensive test suite for Phase 5 Deterministic Compliance Rule Engine."""

import pytest
from app.compliance.engine import ComplianceEngine, RuleRegistry
from app.compliance.evaluator import (
    evaluate_condition,
    evaluate_leaf_condition,
    evaluate_operator,
    normalize_op,
)
from app.models.device import Coverage, Device
from app.models.fact import Evidence, Fact, FactCategory, FactState
from app.models.finding import FindingStatus
from app.models.rule import Condition, Rule, RuleOperator, RuleSeverity
from app.models.state import SecurityState


def test_rule_registry_loads_all_rules():
    """Verify RuleRegistry parses and validates rules.yaml correctly."""
    RuleRegistry.reset()
    rules = RuleRegistry.get_rules()

    assert len(rules) == 19
    for r in rules:
        assert r.id.startswith("NET-")
        assert len(r.title) > 0
        assert r.condition is not None
        assert r.severity in (RuleSeverity.CRITICAL, RuleSeverity.HIGH, RuleSeverity.MEDIUM, RuleSeverity.LOW, RuleSeverity.INFO)
        assert len(r.framework_references) >= 1
        for fr in r.framework_references:
            assert fr.framework in ("NIST_SP_800_53", "CIS", "DISA_STIG", "ISO_27001")
            assert len(fr.control_id) > 0


def test_operators_equality_strict_types():
    """Verify EQUALS and NOT_EQUALS enforce strict types without silent coercion."""
    # Integer comparison
    passed, err = evaluate_operator("EQUALS", 2, 2)
    assert passed is True
    assert err is None

    passed, err = evaluate_operator("EQUALS", 2, 3)
    assert passed is False
    assert err is None

    # Strict type: cannot compare string "2" with int 2
    passed, err = evaluate_operator("EQUALS", 2, "2")
    assert passed is False
    assert err is not None
    assert "Type mismatch" in err

    # Strict type: cannot compare bool True with int 1
    passed, err = evaluate_operator("EQUALS", True, 1)
    assert passed is False
    assert err is not None
    assert "Type mismatch" in err

    # NOT_EQUALS
    passed, err = evaluate_operator("NOT_EQUALS", "active", "standby")
    assert passed is True
    assert err is None


def test_operators_numeric_comparisons():
    """Verify numeric comparisons with type checking."""
    # Valid numeric
    passed, _ = evaluate_operator("LESS_THAN_OR_EQUAL", 300, 600)
    assert passed is True

    passed, _ = evaluate_operator("GREATER_THAN", 10, 5)
    assert passed is True

    passed, _ = evaluate_operator("LESS_THAN", 10, 5)
    assert passed is False

    # Type error on strings
    passed, err = evaluate_operator("GREATER_THAN", "10", 5)
    assert passed is False
    assert "requires numbers" in err

    # Type error on bools
    passed, err = evaluate_operator("GREATER_THAN", True, 0)
    assert passed is False
    assert "requires numbers" in err


def test_operators_boolean_strict():
    """Verify IS_TRUE and IS_FALSE reject non-booleans."""
    passed, _ = evaluate_operator("IS_TRUE", True, None)
    assert passed is True

    passed, _ = evaluate_operator("IS_TRUE", False, None)
    assert passed is False

    passed, err = evaluate_operator("IS_TRUE", 1, None)
    assert passed is False
    assert "expected boolean" in err

    passed, _ = evaluate_operator("IS_FALSE", False, None)
    assert passed is True

    passed, err = evaluate_operator("IS_FALSE", "false", None)
    assert passed is False
    assert "expected boolean" in err


def test_operators_containment():
    """Verify CONTAINS and NOT_CONTAINS for list and string."""
    passed, _ = evaluate_operator("CONTAINS", ["ssh", "https"], "ssh")
    assert passed is True

    passed, _ = evaluate_operator("CONTAINS", ["ssh", "https"], "telnet")
    assert passed is False

    passed, _ = evaluate_operator("NOT_CONTAINS", ["ssh"], "telnet")
    assert passed is True

    # Substring in string
    passed, _ = evaluate_operator("CONTAINS", "cisco-iosxe-17.3", "iosxe")
    assert passed is True


def test_operators_existence():
    """Verify EXISTS and NOT_EXISTS."""
    passed, _ = evaluate_operator("EXISTS", "any_value", None)
    assert passed is True

    passed, _ = evaluate_operator("EXISTS", None, None)
    assert passed is False

    passed, _ = evaluate_operator("NOT_EXISTS", None, None)
    assert passed is True


def test_verdict_pass_fail_unknown_na():
    """Verify leaf condition evaluations yield PASS, FAIL, UNKNOWN, NOT_APPLICABLE."""
    rule = Rule(
        id="NET-TEST-001",
        title="Test SSH",
        condition=Condition(field="mgmt.ssh.version", op="EQUALS", value=2),
        on_absent="FAIL",
        on_unknown="UNKNOWN",
        severity=RuleSeverity.HIGH,
    )

    # 1. PASS
    facts_pass = {
        "mgmt.ssh.version": Fact(
            field="mgmt.ssh.version",
            value=2,
            confidence=1.0,
            evidence=[Evidence(line_no=10, raw="ip ssh version 2", context=[])],
        )
    }
    res_pass = evaluate_leaf_condition(rule.condition, rule, facts_pass)
    assert res_pass.verdict == FindingStatus.PASS

    # 2. FAIL
    facts_fail = {
        "mgmt.ssh.version": Fact(
            field="mgmt.ssh.version",
            value=1,
            confidence=1.0,
            evidence=[Evidence(line_no=10, raw="ip ssh version 1", context=[])],
        )
    }
    res_fail = evaluate_leaf_condition(rule.condition, rule, facts_fail)
    assert res_fail.verdict == FindingStatus.FAIL

    # 3. UNKNOWN (missing fact with on_unknown UNKNOWN)
    res_unknown = evaluate_leaf_condition(rule.condition, rule, {})
    assert res_unknown.verdict == FindingStatus.FAIL  # because on_absent is FAIL

    rule_unrec = Rule(
        id="NET-TEST-002",
        title="Test UNKNOWN",
        condition=Condition(field="crypto.custom", op="EQUALS", value=True),
        on_absent="UNKNOWN",
        on_unknown="UNKNOWN",
    )
    res_unrec = evaluate_leaf_condition(rule_unrec.condition, rule_unrec, {})
    assert res_unrec.verdict == FindingStatus.UNKNOWN


def test_fact_conflict_yields_unknown_with_evidence():
    """Verify conflicting statements across lines yield UNKNOWN with both evidence lines."""
    rule = Rule(
        id="NET-MGMT-001",
        title="Telnet Disabled",
        condition=Condition(field="mgmt.telnet.enabled", op="IS_FALSE"),
        severity=RuleSeverity.CRITICAL,
    )

    conflict_fact = Fact(
        field="mgmt.telnet.enabled",
        value=True,
        state=FactState.CONFLICT,
        confidence=0.5,
        evidence=[
            Evidence(line_no=40, raw="transport input none", context=["line vty 0 4"]),
            Evidence(line_no=50, raw="transport input telnet", context=["line vty 5 15"]),
        ],
    )

    res = evaluate_leaf_condition(rule.condition, rule, {"mgmt.telnet.enabled": conflict_fact})
    assert res.verdict == FindingStatus.UNKNOWN
    assert "conflicting statements" in res.reason
    assert len(res.fact.evidence) == 2


def test_compound_conditions_kleene_logic():
    """Verify compound ALL, ANY, and NOT conditions evaluate deterministically."""
    rule = Rule(id="NET-COMP-001", title="Compound Test", condition=Condition(field="dummy", op="EXISTS"))

    facts = {
        "mgmt.ssh.enabled": Fact(field="mgmt.ssh.enabled", value=True, confidence=1.0),
        "mgmt.ssh.version": Fact(field="mgmt.ssh.version", value=2, confidence=1.0),
        "mgmt.telnet.enabled": Fact(field="mgmt.telnet.enabled", value=False, confidence=1.0),
    }

    # Compound ALL (AND): All pass -> PASS
    cond_all_pass = Condition(
        all=[
            Condition(field="mgmt.ssh.enabled", op="IS_TRUE"),
            Condition(field="mgmt.ssh.version", op="EQUALS", value=2),
            Condition(field="mgmt.telnet.enabled", op="IS_FALSE"),
        ]
    )
    res = evaluate_condition(cond_all_pass, rule, facts)
    assert res.verdict == FindingStatus.PASS

    # Compound ALL: One fails -> FAIL
    cond_all_fail = Condition(
        all=[
            Condition(field="mgmt.ssh.enabled", op="IS_TRUE"),
            Condition(field="mgmt.ssh.version", op="EQUALS", value=1),
        ]
    )
    res = evaluate_condition(cond_all_fail, rule, facts)
    assert res.verdict == FindingStatus.FAIL

    # Compound ANY: One passes -> PASS
    cond_any_pass = Condition(
        any=[
            Condition(field="mgmt.ssh.version", op="EQUALS", value=1),
            Condition(field="mgmt.ssh.version", op="EQUALS", value=2),
        ]
    )
    res = evaluate_condition(cond_any_pass, rule, facts)
    assert res.verdict == FindingStatus.PASS

    # Compound NOT: Inverts PASS to FAIL
    cond_not = Condition(not_=Condition(field="mgmt.ssh.enabled", op="IS_TRUE"))
    res = evaluate_condition(cond_not, rule, facts)
    assert res.verdict == FindingStatus.FAIL


def test_compliance_engine_golden_cisco():
    """Verify ComplianceEngine end-to-end evaluation against parsed Cisco golden sample."""
    from app.mapping.engine import default_mapping_engine
    from app.parsers.indent_cli import IndentCliParser

    with open("sample_configs/cisco/cisco_ios_xe_partial.cfg", "r", encoding="utf-8") as f:
        content = f.read()

    parser = IndentCliParser()
    stmts = parser.parse(content, configuration_id="cfg-cisco-01")
    facts, unrec, coverage = default_mapping_engine.map_statements(stmts, vendor="cisco")

    device = Device(device_id="dev-cisco-01", hostname="Edge-Router-01", vendor="cisco")
    state = SecurityState(device=device, facts=facts, unrecognised=unrec, coverage=coverage)

    engine = ComplianceEngine()
    report = engine.evaluate(state, configuration_id="cfg-cisco-01", audit_run_id="aud-cisco-01")

    assert report.total_rules == 19
    assert report.total_rules == (
        report.pass_count + report.fail_count + report.unknown_count + report.not_applicable_count
    )

    # Key security baseline checks on golden config:
    # 1. Telnet disabled (NET-MGMT-001) -> FAIL (insecure Telnet found on line 66)
    telnet_finding = next(f for f in report.findings if f.rule_id == "NET-MGMT-001")
    assert telnet_finding.verdict == FindingStatus.FAIL
    assert len(telnet_finding.evidence) >= 1
    assert any("transport input telnet" in ev.raw for ev in telnet_finding.evidence)
    assert telnet_finding.evidence[0].line_no == 66

    # 2. SSH version 2 (NET-MGMT-002) -> PASS
    ssh_v2_finding = next(f for f in report.findings if f.rule_id == "NET-MGMT-002")
    assert ssh_v2_finding.verdict == FindingStatus.PASS
    assert ssh_v2_finding.actual == 2
    assert any("ip ssh version 2" in ev.raw for ev in ssh_v2_finding.evidence)

    # 3. HTTP disabled (NET-MGMT-003) -> PASS
    http_finding = next(f for f in report.findings if f.rule_id == "NET-MGMT-003")
    assert http_finding.verdict == FindingStatus.PASS
    assert any("no ip http server" in ev.raw for ev in http_finding.evidence)

    # 4. Password encryption (NET-AUTH-002) -> PASS
    pwd_finding = next(f for f in report.findings if f.rule_id == "NET-AUTH-002")
    assert pwd_finding.verdict == FindingStatus.PASS
    assert any("service password-encryption" in ev.raw for ev in pwd_finding.evidence)
    assert pwd_finding.evidence[0].line_no == 8

    # 5. Remote syslog (NET-LOG-002) -> PASS
    syslog_finding = next(f for f in report.findings if f.rule_id == "NET-LOG-002")
    assert syslog_finding.verdict == FindingStatus.PASS
    assert any("logging host 10.0.20.14" in ev.raw for ev in syslog_finding.evidence)
    assert syslog_finding.evidence[0].line_no == 27

    # Evidence chain integrity: every PASS/FAIL finding with a fact has line numbers
    for f in report.findings:
        if f.verdict in (FindingStatus.PASS, FindingStatus.FAIL) and f.actual is not None:
            assert len(f.evidence) >= 1
            assert f.evidence[0].line_no >= 1
            assert len(f.evidence[0].raw) > 0


def test_remediation_guidance_present_for_fail_only():
    """Verify non-executable remediation guidance is attached to FAIL findings and absent for PASS."""
    from app.mapping.engine import default_mapping_engine
    from app.parsers.indent_cli import IndentCliParser

    with open("sample_configs/cisco/cisco_ios_xe_partial.cfg", "r", encoding="utf-8") as f:
        content = f.read()

    parser = IndentCliParser()
    stmts = parser.parse(content)
    facts, unrec, coverage = default_mapping_engine.map_statements(stmts, vendor="cisco")
    device = Device(device_id="dev-cisco-01", hostname="Edge-Router-01", vendor="cisco")
    state = SecurityState(device=device, facts=facts, unrecognised=unrec, coverage=coverage)

    engine = ComplianceEngine()
    report = engine.evaluate(state)

    for f in report.findings:
        if f.verdict == FindingStatus.FAIL:
            assert f.remediation is not None
            assert len(f.remediation) > 0
        elif f.verdict == FindingStatus.PASS:
            assert f.remediation is None
