"""Unit and golden tests for declarative YAML mapping packs and the MappingEngine."""

from pathlib import Path
import pytest

from app.mapping.engine import MappingEngine, default_mapping_engine
from app.mapping.loader import (
    PackRegistry,
    default_pack_registry,
    load_pack_from_file,
    load_pack_from_yaml,
)
from app.models.fact import FactCategory, FactState
from app.parsers.registry import get_parser

PACKS_DIR = Path(__file__).resolve().parent.parent / "app" / "packs"
SAMPLES_DIR = Path(__file__).resolve().parent.parent.parent / "sample_configs"


def test_yaml_packs_load_and_validate():
    """Verify all declarative YAML vendor packs load and pass schema validation."""
    cisco_pack = load_pack_from_file(PACKS_DIR / "cisco_iosxe.yaml")
    assert cisco_pack.vendor == "cisco_iosxe"
    assert len(cisco_pack.rules) > 5
    assert len(cisco_pack.covers) > 5

    forti_pack = load_pack_from_file(PACKS_DIR / "fortinet_fortios.yaml")
    assert forti_pack.vendor == "fortinet"
    assert len(forti_pack.rules) > 3

    juniper_pack = load_pack_from_file(PACKS_DIR / "juniper_junos.yaml")
    assert juniper_pack.vendor == "juniper"
    assert len(juniper_pack.rules) > 3


def test_malicious_yaml_rejection():
    """Verify safe YAML parsing strictly rejects arbitrary code execution tags."""
    malicious_yaml = """
    vendor: evil_vendor
    pack_name: exploit
    version: "1.0"
    rules:
      - id: exploit_rule
        match:
          exact_tokens: ["exploit"]
        emits:
          field: management.http.enabled
    payload: !!python/object/apply:os.system ["echo hacked"]
    """
    with pytest.raises(ValueError) as exc:
        load_pack_from_yaml(malicious_yaml)
    assert "YAML" in str(exc.value) or "validation" in str(exc.value).lower()


def test_cisco_mapping_canonical_facts():
    """Verify Cisco configuration statements map deterministically to canonical facts."""
    config_text = (
        "no ip http server\n"
        "ip http secure-server\n"
        "ip ssh version 2\n"
        "service password-encryption\n"
        "no ip domain lookup\n"
        "line vty 0 4\n"
        " transport input ssh\n"
        "logging host 10.0.20.14\n"
        "logging buffered 64000\n"
        "snmp-server community [REDACTED] RO\n"
        "ntp server 10.0.10.5\n"
    )
    cisco_parser = get_parser("cisco")
    assert cisco_parser is not None
    stmts = cisco_parser.parse(config_text)

    facts, unrecognised, coverage = default_mapping_engine.map_statements(stmts, vendor="cisco")

    # 1. HTTP server disabled
    assert "management.http.enabled" in facts
    assert facts["management.http.enabled"].value is False
    assert facts["management.http.enabled"].state == FactState.ABSENT
    assert facts["management.http.enabled"].evidence[0].line_no == 1

    # 2. HTTPS server enabled
    assert "management.https.enabled" in facts
    assert facts["management.https.enabled"].value is True
    assert facts["management.https.enabled"].state == FactState.PRESENT

    # 3. SSH version 2
    assert "management.ssh.version" in facts
    assert facts["management.ssh.version"].value == 2
    assert facts["management.ssh.version"].state == FactState.PRESENT

    # 4. Password encryption enabled
    assert "authentication.password_encryption.enabled" in facts
    assert facts["authentication.password_encryption.enabled"].value is True

    # 5. DNS domain lookup disabled
    assert "services.dns.domain_lookup" in facts
    assert facts["services.dns.domain_lookup"].value is False

    # 6. Transport input ssh under VTY
    assert "management.ssh.enabled" in facts
    assert facts["management.ssh.enabled"].value is True
    assert facts["management.ssh.enabled"].evidence[0].line_no == 7

    # 7. Logging & SNMP & NTP
    assert "logging.remote.enabled" in facts
    assert "logging.buffered.enabled" in facts
    assert "snmp.community.configured" in facts
    assert "time.ntp.enabled" in facts

    # Coverage metrics
    assert coverage.total_statements == 11
    assert coverage.mapped >= 10


def test_fortinet_mapping_canonical_facts():
    """Verify Fortinet FortiOS statements map deterministically to canonical facts."""
    config_text = (
        'config system global\n'
        '    set hostname "EDGE-FW-01"\n'
        '    set admin-ssh-port 22\n'
        'end\n'
        'config system interface\n'
        '    edit "wan1"\n'
        '        set allowaccess ping https ssh\n'
        '    next\n'
        'end\n'
        'config firewall policy\n'
        '    edit 1\n'
        '        set name "allow-all"\n'
        '    next\n'
        'end\n'
        'config system ntp\n'
        'end\n'
    )
    forti_parser = get_parser("fortinet")
    assert forti_parser is not None
    stmts = forti_parser.parse(config_text)

    facts, unrecognised, coverage = default_mapping_engine.map_statements(stmts, vendor="fortinet")

    # Hostname
    assert "device.hostname" in facts
    assert facts["device.hostname"].value == "EDGE-FW-01"

    # SSH port
    assert "management.ssh.port" in facts
    assert facts["management.ssh.port"].value == 22

    # Interface management access
    assert "management.ssh.enabled" in facts
    assert facts["management.ssh.enabled"].value is True

    assert "management.https.enabled" in facts
    assert facts["management.https.enabled"].value is True

    # Firewall policy configured
    assert "network_policy.firewall.configured" in facts
    assert facts["network_policy.firewall.configured"].value is True

    # NTP configured
    assert "time.ntp.enabled" in facts
    assert facts["time.ntp.enabled"].value is True


def test_juniper_mapping_canonical_facts():
    """Verify Juniper Junos statements map deterministically to canonical facts."""
    config_text = (
        "set system host-name EDGE-RTR-01\n"
        "set system services ssh\n"
        "set system services ssh root-login deny\n"
        "set system services ssh protocol-version v2\n"
        "set system services telnet\n"
        "set snmp community [REDACTED] authorization read-only\n"
        "set system ntp server 10.0.10.5 prefer\n"
        "set system syslog host 10.0.20.14 any notice\n"
    )
    junos_parser = get_parser("juniper")
    assert junos_parser is not None
    stmts = junos_parser.parse(config_text)

    facts, unrecognised, coverage = default_mapping_engine.map_statements(stmts, vendor="juniper")

    assert "device.hostname" in facts
    assert facts["device.hostname"].value == "EDGE-RTR-01"

    assert "management.ssh.enabled" in facts
    assert facts["management.ssh.enabled"].value is True

    assert "authentication.ssh.root_login" in facts
    assert facts["authentication.ssh.root_login"].value == "deny"

    assert "management.ssh.version" in facts
    assert facts["management.ssh.version"].value == 2

    assert "management.telnet.enabled" in facts
    assert facts["management.telnet.enabled"].value is True

    assert "snmp.community.configured" in facts
    assert facts["snmp.community.configured"].value is True

    assert "time.ntp.enabled" in facts
    assert facts["time.ntp.enabled"].value is True

    assert "logging.remote.enabled" in facts
    assert facts["logging.remote.enabled"].value is True


def test_conflict_handling_preserves_both_evidence():
    """Verify conflicting statements on the same field trigger CONFLICT state without data loss."""
    conflicting_cisco = (
        "no ip http server\n"  # management.http.enabled = false
        "ip http server\n"     # management.http.enabled = true
    )
    cisco_parser = get_parser("cisco")
    stmts = cisco_parser.parse(conflicting_cisco)

    facts, unrecognised, coverage = default_mapping_engine.map_statements(stmts, vendor="cisco")

    assert "management.http.enabled" in facts
    http_fact = facts["management.http.enabled"]
    assert http_fact.state == FactState.CONFLICT
    # Both lines 1 and 2 must be preserved in evidence
    evidence_lines = [ev.line_no for ev in http_fact.evidence]
    assert 1 in evidence_lines
    assert 2 in evidence_lines


def test_unrecognised_security_triage():
    """Verify unmapped statements are categorized into security candidates vs other."""
    config_text = (
        "hostname MyRouter\n"              # Unmapped other
        "description Core Trunk Link\n"     # Unmapped other
        "tacacs-server host 10.0.0.1\n"    # Unmapped security candidate
        "crypto isakmp policy 10\n"         # Unmapped security candidate
        "no ip http server\n"               # Mapped
    )
    cisco_parser = get_parser("cisco")
    stmts = cisco_parser.parse(config_text)

    facts, unrecognised, coverage = default_mapping_engine.map_statements(stmts, vendor="cisco")

    assert coverage.total_statements == 5
    assert coverage.mapped == 1
    assert coverage.unrecognised_security_candidates == 2
    assert coverage.unparsed_other == 2

    sec_candidates = [u for u in unrecognised if u.security_relevant]
    assert len(sec_candidates) == 2
    assert any("tacacs-server" in u.raw for u in sec_candidates)
    assert any("crypto isakmp" in u.raw for u in sec_candidates)


def test_golden_sample_files_coverage_accounting():
    """Verify repository sample fixtures map cleanly with honest coverage accounting."""
    # 1. Cisco golden file
    cisco_text = (SAMPLES_DIR / "cisco" / "cisco_ios_xe_partial.cfg").read_text(encoding="utf-8")
    cisco_stmts = get_parser("cisco").parse(cisco_text)
    facts_c, unrec_c, cov_c = default_mapping_engine.map_statements(cisco_stmts, vendor="cisco")

    assert cov_c.total_statements > 20
    assert cov_c.mapped > 5
    assert len(facts_c) >= 5
    assert cov_c.total_statements == cov_c.mapped + cov_c.unrecognised_security_candidates + cov_c.unparsed_other

    # 2. Fortinet golden file
    forti_text = (SAMPLES_DIR / "fortinet" / "fortios_sample.cfg").read_text(encoding="utf-8")
    forti_stmts = get_parser("fortinet").parse(forti_text)
    facts_f, unrec_f, cov_f = default_mapping_engine.map_statements(forti_stmts, vendor="fortinet")

    assert cov_f.total_statements > 15
    assert cov_f.mapped > 3
    assert len(facts_f) >= 4

    # 3. Juniper golden file
    junos_text = (SAMPLES_DIR / "juniper" / "junos_sample.set").read_text(encoding="utf-8")
    junos_stmts = get_parser("juniper").parse(junos_text)
    facts_j, unrec_j, cov_j = default_mapping_engine.map_statements(junos_stmts, vendor="juniper")

    assert cov_j.total_statements > 10
    assert cov_j.mapped > 4
    assert len(facts_j) >= 5
