"""Unit and golden tests for the FortiosBlockParser."""

from pathlib import Path

from app.parsers.fortios_block import FortiosBlockParser

SAMPLE_FORTIOS_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "sample_configs"
    / "fortinet"
    / "fortios_sample.cfg"
)


def test_fortios_parser_basic_structure():
    """Verify config/edit/set/next/end block hierarchy and line numbering."""
    text = (
        "config system global\n"
        '    set hostname "EDGE-FW-01"\n'
        "    set admin-ssh-port 22\n"
        "end\n"
        "config firewall policy\n"
        "    edit 1\n"
        '        set name "allow-web"\n'
        '        set srcintf "lan"\n'
        '        set dstintf "wan"\n'
        "        set action accept\n"
        "    next\n"
        "end\n"
    )
    parser = FortiosBlockParser()
    statements = parser.parse(text)

    # 12 non-empty lines
    assert len(statements) == 12

    # Statement 1: config system global (line 1, root)
    s1 = statements[0]
    assert s1.line_no == 1
    assert s1.raw == "config system global"
    assert s1.context == []
    assert s1.tokens == ["config", "system", "global"]
    assert s1.vendor == "fortinet"
    assert s1.parser_type == "fortios_block"

    # Statement 2: set hostname "EDGE-FW-01" (line 2, child of config system global)
    s2 = statements[1]
    assert s2.line_no == 2
    assert s2.context == ["config system global"]
    assert s2.tokens == ["set", "hostname", "EDGE-FW-01"]
    assert s2.normalized_path == 'config system global > set hostname "EDGE-FW-01"'

    # Statement 5: config firewall policy (line 5, root)
    s5 = statements[4]
    assert s5.line_no == 5
    assert s5.context == []
    assert s5.tokens == ["config", "firewall", "policy"]

    # Statement 6: edit 1 (line 6, child of config firewall policy)
    s6 = statements[5]
    assert s6.line_no == 6
    assert s6.context == ["config firewall policy"]
    assert s6.tokens == ["edit", "1"]

    # Statement 7: set name "allow-web" (line 7, child of config firewall policy > edit 1)
    s7 = statements[6]
    assert s7.line_no == 7
    assert s7.context == ["config firewall policy", "edit 1"]
    assert s7.tokens == ["set", "name", "allow-web"]
    assert s7.normalized_path == 'config firewall policy > edit 1 > set name "allow-web"'


def test_fortios_parser_comments_and_blank_lines():
    """Verify comments (#) and blank lines are ignored while exact line numbers are preserved."""
    text = (
        "# Top comment\n"
        "# Another comment\n"
        "\n"
        "config system global\n"
        "# Embedded comment\n"
        '    set hostname "FW-CORE"\n'
        "\n"
        "end\n"
    )
    parser = FortiosBlockParser()
    statements = parser.parse(text)

    assert len(statements) == 3
    assert statements[0].line_no == 4
    assert statements[0].tokens == ["config", "system", "global"]

    assert statements[1].line_no == 6
    assert statements[1].tokens == ["set", "hostname", "FW-CORE"]

    assert statements[2].line_no == 8
    assert statements[2].tokens == ["end"]


def test_fortios_parser_nested_contexts():
    """Verify nested config scopes pop cleanly upon 'end'."""
    text = (
        "config router bgp\n"
        "    config neighbor\n"
        '        edit "10.0.0.1"\n'
        "            set remote-as 65000\n"
        "        next\n"
        "    end\n"
        "end\n"
        "config system dns\n"
        "    set primary 1.1.1.1\n"
        "end\n"
    )
    parser = FortiosBlockParser()
    statements = parser.parse(text)

    # Find the set remote-as statement
    remote_as_stmt = next(s for s in statements if "remote-as" in s.tokens)
    assert remote_as_stmt.context == ["config router bgp", "config neighbor", 'edit "10.0.0.1"']

    # After both 'end's, the next config statement should be at root
    dns_stmt = next(s for s in statements if s.tokens == ["config", "system", "dns"])
    assert dns_stmt.context == []


def test_fortios_parser_golden_file():
    """Verify full parsing of representative synthetic FortiOS fixture."""
    assert SAMPLE_FORTIOS_PATH.exists(), f"Sample fixture missing at {SAMPLE_FORTIOS_PATH}"
    content = SAMPLE_FORTIOS_PATH.read_text(encoding="utf-8")

    parser = FortiosBlockParser()
    statements = parser.parse(content, configuration_id="cfg_forti_test_01")

    assert len(statements) > 15
    assert all(s.vendor == "fortinet" for s in statements)
    assert all(s.parser_type == "fortios_block" for s in statements)
    assert all(s.configuration_id == "cfg_forti_test_01" for s in statements)
    assert all(s.line_no >= 1 for s in statements)

    # Check that hostname statement was parsed
    hostname_stmt = next(s for s in statements if s.tokens[:2] == ["set", "hostname"])
    assert hostname_stmt.tokens[2] == "EDGE-FW-01"
    assert hostname_stmt.context == ["config system global"]


def test_fortios_parser_determinism():
    """Verify that parsing identical input repeatedly produces strictly identical output."""
    content = SAMPLE_FORTIOS_PATH.read_text(encoding="utf-8")
    parser = FortiosBlockParser()

    run1 = parser.parse(content)
    run2 = parser.parse(content)

    assert len(run1) == len(run2)
    for s1, s2 in zip(run1, run2):
        assert s1.line_no == s2.line_no
        assert s1.raw == s2.raw
        assert s1.context == s2.context
        assert s1.tokens == s2.tokens
        assert s1.normalized_path == s2.normalized_path
