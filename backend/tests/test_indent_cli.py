"""Golden and unit tests for the IndentCliParser (Cisco IOS-XE style configs)."""

from pathlib import Path

from app.parsers.indent_cli import IndentCliParser

SAMPLE_CONFIG_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "sample_configs"
    / "cisco"
    / "cisco_ios_xe_partial.cfg"
)


def test_parser_basic_indentation_and_context():
    """Verify indentation pushes and pops context hierarchy correctly."""
    text = (
        "line vty 0 15\n"
        " transport input telnet ssh\n"
        " exec-timeout 10 0\n"
        "!\n"
        "snmp-server community public RO\n"
    )
    parser = IndentCliParser()
    statements = parser.parse(text)

    # 4 active statements (comment line '!' is ignored)
    assert len(statements) == 4

    # 1. line vty 0 15 (line 1, root context)
    s1 = statements[0]
    assert s1.line_no == 1
    assert s1.raw == "line vty 0 15"
    assert s1.context == []
    assert s1.tokens == ["line", "vty", "0", "15"]

    # 2. transport input telnet ssh (line 2, child of line vty 0 15)
    s2 = statements[1]
    assert s2.line_no == 2
    assert s2.raw == " transport input telnet ssh"
    assert s2.context == ["line vty 0 15"]
    assert s2.tokens == ["transport", "input", "telnet", "ssh"]

    # 3. exec-timeout 10 0 (line 3, sibling child under line vty 0 15)
    s3 = statements[2]
    assert s3.line_no == 3
    assert s3.raw == " exec-timeout 10 0"
    assert s3.context == ["line vty 0 15"]
    assert s3.tokens == ["exec-timeout", "10", "0"]

    # 4. snmp-server community public RO (line 5, after '!' reset)
    s4 = statements[3]
    assert s4.line_no == 5
    assert s4.raw == "snmp-server community public RO"
    assert s4.context == []
    assert s4.tokens == ["snmp-server", "community", "public", "RO"]


def test_parser_ignores_blank_lines_and_comments():
    """Verify blank lines and comments starting with ! or # are ignored while preserving line numbers."""
    text = (
        "! Cisco System Header\n"
        "# Alternate comment\n"
        "\n"
        "hostname TestRouter\n"
        "!\n"
        "   \n"
        "ip ssh version 2\n"
    )
    parser = IndentCliParser()
    statements = parser.parse(text)

    assert len(statements) == 2
    assert statements[0].line_no == 4
    assert statements[0].raw == "hostname TestRouter"
    assert statements[0].tokens == ["hostname", "TestRouter"]

    assert statements[1].line_no == 7
    assert statements[1].raw == "ip ssh version 2"
    assert statements[1].tokens == ["ip", "ssh", "version", "2"]


def test_parser_multi_level_nesting():
    """Verify multi-level indentation is accurately tracked in context path."""
    text = (
        "router bgp 65000\n"
        " address-family ipv4\n"
        "  network 10.0.0.0 mask 255.0.0.0\n"
        "  neighbor 10.1.1.1 activate\n"
        " exit-address-family\n"
        "interface GigabitEthernet0/0\n"
        " ip address 10.1.1.2 255.255.255.0\n"
    )
    parser = IndentCliParser()
    statements = parser.parse(text)

    # Statements:
    # 0: router bgp 65000 (ctx [])
    # 1: address-family ipv4 (ctx ['router bgp 65000'])
    # 2: network 10.0.0.0 mask 255.0.0.0 (ctx ['router bgp 65000', 'address-family ipv4'])
    # 3: neighbor 10.1.1.1 activate (ctx ['router bgp 65000', 'address-family ipv4'])
    # 4: exit-address-family (ctx ['router bgp 65000'])
    # 5: interface GigabitEthernet0/0 (ctx [])
    # 6: ip address ... (ctx ['interface GigabitEthernet0/0'])
    assert statements[0].context == []
    assert statements[1].context == ["router bgp 65000"]
    assert statements[2].context == ["router bgp 65000", "address-family ipv4"]
    assert statements[3].context == ["router bgp 65000", "address-family ipv4"]
    assert statements[4].context == ["router bgp 65000"]
    assert statements[5].context == []
    assert statements[6].context == ["interface GigabitEthernet0/0"]


def test_parser_determinism():
    """Verify parser is purely deterministic across consecutive invocations."""
    with open(SAMPLE_CONFIG_PATH, "r", encoding="utf-8") as f:
        config_text = f.read()

    parser = IndentCliParser()
    run1 = parser.parse(config_text)
    run2 = parser.parse(config_text)

    assert len(run1) == len(run2)
    for s1, s2 in zip(run1, run2):
        assert s1 == s2


def test_golden_cisco_ios_xe_partial_parsing():
    """Golden test verifying parsed statements from sample_configs/cisco/cisco_ios_xe_partial.cfg."""
    assert SAMPLE_CONFIG_PATH.exists(), f"Sample config not found at {SAMPLE_CONFIG_PATH}"

    with open(SAMPLE_CONFIG_PATH, "r", encoding="utf-8") as f:
        config_text = f.read()

    parser = IndentCliParser()
    statements = parser.parse(config_text)

    # Check key expected statements are present with exact line numbers and contexts
    stmts_by_line = {s.line_no: s for s in statements}

    # Line 18: ip ssh version 2
    assert 18 in stmts_by_line
    s_ssh = stmts_by_line[18]
    assert s_ssh.raw == "ip ssh version 2"
    assert s_ssh.context == []
    assert s_ssh.tokens == ["ip", "ssh", "version", "2"]

    # Line 22: no ip http server
    assert 22 in stmts_by_line
    s_http = stmts_by_line[22]
    assert s_http.raw == "no ip http server"
    assert s_http.context == []

    # Line 27: logging host 10.0.20.14
    assert 27 in stmts_by_line
    s_log = stmts_by_line[27]
    assert s_log.raw == "logging host 10.0.20.14"
    assert s_log.tokens == ["logging", "host", "10.0.20.14"]

    # Line 29: ntp server 10.0.10.5 prefer
    assert 29 in stmts_by_line
    s_ntp = stmts_by_line[29]
    assert s_ntp.raw == "ntp server 10.0.10.5 prefer"
    assert "ntp" in s_ntp.tokens

    # Line 32: snmp-server community public RO
    assert 32 in stmts_by_line
    s_snmp = stmts_by_line[32]
    assert s_snmp.raw == "snmp-server community public RO"
    assert s_snmp.tokens == ["snmp-server", "community", "public", "RO"]

    # Line 64: line vty 0 4 (context root)
    assert 64 in stmts_by_line
    s_vty0 = stmts_by_line[64]
    assert s_vty0.raw == "line vty 0 4"
    assert s_vty0.context == []

    # Line 66: transport input telnet ssh (child of line vty 0 4)
    assert 66 in stmts_by_line
    s_vty0_transport = stmts_by_line[66]
    assert s_vty0_transport.raw == " transport input telnet ssh"
    assert s_vty0_transport.context == ["line vty 0 4"]
    assert s_vty0_transport.tokens == ["transport", "input", "telnet", "ssh"]

    # Line 68: line vty 5 15 (context root)
    assert 68 in stmts_by_line
    s_vty5 = stmts_by_line[68]
    assert s_vty5.raw == "line vty 5 15"
    assert s_vty5.context == []

    # Line 70: transport input ssh (child of line vty 5 15)
    assert 70 in stmts_by_line
    s_vty5_transport = stmts_by_line[70]
    assert s_vty5_transport.raw == " transport input ssh"
    assert s_vty5_transport.context == ["line vty 5 15"]
    assert s_vty5_transport.tokens == ["transport", "input", "ssh"]
