"""Pipeline integration, registry, determinism, provenance, and security tests."""

import pytest
from app.normalization.normalizer import default_normalizer
from app.parsers.fortios_block import FortiosBlockParser
from app.parsers.indent_cli import IndentCliParser
from app.parsers.junos_set import JunosSetParser
from app.parsers.registry import (
    ParserRegistry,
    UnsupportedVendorError,
    default_registry,
    get_parser,
)


def test_parser_registry_mapping():
    """Verify registry resolves vendors to their canonical parser instances."""
    assert isinstance(get_parser("cisco"), IndentCliParser)
    assert isinstance(get_parser("cisco_iosxe"), IndentCliParser)
    assert isinstance(get_parser("fortinet"), FortiosBlockParser)
    assert isinstance(get_parser("fortios"), FortiosBlockParser)
    assert isinstance(get_parser("juniper"), JunosSetParser)
    assert isinstance(get_parser("junos"), JunosSetParser)
    assert get_parser("UNKNOWN").parser_type == "GENERIC_TEXT"
    assert get_parser("huawei").parser_type == "GENERIC_TEXT"


def test_parser_registry_fallback_behavior():
    """Verify registry gracefully falls back to GenericTextParser for unregistered vendors."""
    parser = default_registry.get_or_raise("unsupported_vendor_xyz")
    assert parser.parser_type == "GENERIC_TEXT"
    assert parser.vendor == "UNKNOWN"
    
    # GenericTextParser flattens statements safely
    text = "random\nconfig\nlines"
    stmts = parser.parse(text)
    assert len(stmts) == 3
    assert stmts[0].raw == "random"
    assert stmts[1].raw == "config"
    assert stmts[2].raw == "lines"

def test_statement_provenance_retention():
    """Verify Statement objects preserve configuration ID, vendor, parser type, and context path."""
    text = "line vty 0 4\n transport input ssh\n"
    parser = get_parser("cisco")
    assert parser is not None

    stmts = parser.parse(text, configuration_id="cfg_provenance_123")
    assert len(stmts) == 2

    child_stmt = stmts[1]
    assert child_stmt.configuration_id == "cfg_provenance_123"
    assert child_stmt.vendor == "cisco"
    assert child_stmt.parser_type == "indent_cli"
    assert child_stmt.line_no == 2
    assert child_stmt.raw == " transport input ssh"
    assert child_stmt.context_path == "line vty 0 4"
    assert "transport input ssh" in child_stmt.normalized_path


def test_cross_parser_determinism():
    """Verify that every parser produces identical output across repeated invocations."""
    cisco_text = "interface GigabitEthernet0/1\n ip address 10.0.0.1 255.255.255.0\n"
    forti_text = "config system global\n set hostname \"CORE-FW\"\nend\n"
    junos_text = "set system host-name CORE-RTR\nset system services ssh\n"

    for vendor, text in [("cisco", cisco_text), ("fortinet", forti_text), ("juniper", junos_text)]:
        parser = default_registry.get_or_raise(vendor)
        first_pass = parser.parse(text)
        second_pass = parser.parse(text)

        assert len(first_pass) == len(second_pass)
        for s1, s2 in zip(first_pass, second_pass):
            assert s1.line_no == s2.line_no
            assert s1.raw == s2.raw
            assert s1.context == s2.context
            assert s1.tokens == s2.tokens
            assert s1.normalized_path == s2.normalized_path


def test_normalization_cisco_facts():
    """Verify normalization extracts vendor-neutral facts with line evidence from Cisco statements."""
    text = (
        "no ip http server\n"
        "ip http secure-server\n"
        "ip ssh version 2\n"
        "no ip domain lookup\n"
        "service password-encryption\n"
    )
    cisco_parser = default_registry.get_or_raise("cisco")
    stmts = cisco_parser.parse(text)

    facts, unrecognised = default_normalizer.normalize(stmts, vendor="cisco")

    assert "mgmt.http.server_enabled" in facts
    assert facts["mgmt.http.server_enabled"].value is False
    assert facts["mgmt.http.server_enabled"].evidence[0].line_no == 1

    assert "mgmt.https.server_enabled" in facts
    assert facts["mgmt.https.server_enabled"].value is True

    assert "mgmt.ssh.version" in facts
    assert facts["mgmt.ssh.version"].value == 2

    assert "services.dns.domain_lookup" in facts
    assert facts["services.dns.domain_lookup"].value is False

    assert "auth.password_encryption_enabled" in facts
    assert facts["auth.password_encryption_enabled"].value is True


def test_normalization_juniper_facts():
    """Verify normalization extracts vendor-neutral facts from Juniper statements."""
    text = (
        "set system host-name EDGE-RTR-01\n"
        "set system services ssh\n"
        "set system services ssh root-login deny\n"
    )
    junos_parser = default_registry.get_or_raise("juniper")
    stmts = junos_parser.parse(text)

    facts, unrecognised = default_normalizer.normalize(stmts, vendor="juniper")

    assert "device.hostname" in facts
    assert facts["device.hostname"].value == "EDGE-RTR-01"

    assert "mgmt.ssh.enabled" in facts
    assert facts["mgmt.ssh.enabled"].value is True

    assert "mgmt.ssh.root_login" in facts
    assert facts["mgmt.ssh.root_login"].value == "deny"


def test_parser_security_no_execution():
    """Verify malicious payloads and command injections are parsed as inert strings without evaluation."""
    malicious_text = (
        'set system host-name "; rm -rf / ;"\n'
        'set system services $(cat /etc/passwd)\n'
        'set system description `reboot`\n'
        'set system script __import__("os").system("echo hacked")\n'
    )
    junos_parser = default_registry.get_or_raise("juniper")
    statements = junos_parser.parse(malicious_text)

    # 4 literal statements generated
    assert len(statements) == 4
    assert "; rm -rf / ;" in statements[0].raw
    assert "$(cat /etc/passwd)" in statements[1].raw
    assert "`reboot`" in statements[2].raw
    assert "__import__" in statements[3].raw
