import pytest
from app.models.finding import Finding, FindingStatus
from app.remediation.engine import RemediationEngine

def test_remediation_engine_generates_cisco_add():
    """Test standard remediations are generated properly."""
    f = Finding(
        rule_id="NET-MGMT-002",
        title="SSH v2",
        severity="HIGH",
        verdict=FindingStatus.FAIL,
        vendor="cisco_iosxe"
    )
    
    rems = RemediationEngine.generate_remediation(f)
    assert len(rems) == 1
    rem = rems[0]
    assert rem.vendor == "cisco_iosxe"
    assert rem.action_type == "add"
    assert "ip ssh version 2" in rem.commands

def test_remediation_engine_generates_manual_fallback():
    """Test unmapped rule/vendor combinations fallback to manual."""
    f = Finding(
        rule_id="UNKNOWN-RULE-999",
        title="Unknown Rule",
        severity="LOW",
        verdict=FindingStatus.FAIL,
        vendor="juniper_junos"
    )
    
    rems = RemediationEngine.generate_remediation(f)
    assert len(rems) == 1
    rem = rems[0]
    assert rem.action_type == "manual"
    assert len(rem.commands) == 0
    assert any("MANUAL REVIEW REQUIRED" in w for w in rem.warnings)

def test_remediation_engine_ignores_passes():
    """Test no remediation generated for passing findings."""
    f = Finding(
        rule_id="NET-MGMT-001",
        title="Telnet",
        severity="CRITICAL",
        verdict=FindingStatus.PASS,
        vendor="cisco_iosxe"
    )
    
    rems = RemediationEngine.generate_remediation(f)
    assert len(rems) == 0
