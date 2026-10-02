"""Unit and golden tests for the JunosSetParser."""

from pathlib import Path

from app.parsers.junos_set import JunosSetParser

SAMPLE_JUNOS_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "sample_configs"
    / "juniper"
    / "junos_sample.set"
)


def test_junos_parser_basic_set_directives():
    """Verify set directives, hierarchical context, and line numbering."""
    text = (
        "set system host-name EDGE-RTR-01\n"
        "set system services ssh\n"
        "set system services ssh root-login deny\n"
        "set interfaces ge-0/0/0 unit 0 family inet address 10.0.0.1/24\n"
    )
    parser = JunosSetParser()
    statements = parser.parse(text)

    assert len(statements) == 4

    # 1. set system host-name EDGE-RTR-01 (line 1)
    s1 = statements[0]
    assert s1.line_no == 1
    assert s1.raw == "set system host-name EDGE-RTR-01"
    assert s1.tokens == ["set", "system", "host-name", "EDGE-RTR-01"]
    assert s1.context == ["system"]
    assert s1.normalized_path == "system > host-name > EDGE-RTR-01"
    assert s1.vendor == "juniper"
    assert s1.parser_type == "junos_set"

    # 2. set system services ssh (line 2)
    s2 = statements[1]
    assert s2.line_no == 2
    assert s2.tokens == ["set", "system", "services", "ssh"]
    assert s2.context == ["system", "services", "ssh"]
    assert s2.normalized_path == "system > services > ssh"

    # 3. set system services ssh root-login deny (line 3)
    s3 = statements[2]
    assert s3.line_no == 3
    assert s3.tokens == ["set", "system", "services", "ssh", "root-login", "deny"]
    assert s3.context == ["system", "services", "ssh"]
    assert s3.normalized_path == "system > services > ssh > root-login > deny"

    # 4. set interfaces ge-0/0/0 unit 0 family inet address 10.0.0.1/24 (line 4)
    s4 = statements[3]
    assert s4.line_no == 4
    assert s4.tokens[0] == "set"
    assert "ge-0/0/0" in s4.tokens
    assert s4.context == ["interfaces", "ge-0/0/0", "unit"]


def test_junos_parser_comments_and_blank_lines():
    """Verify single-line (#, //, /* */) and multi-line (/* ... */) comments are safely skipped."""
    text = (
        "## Last commit: 2026-03-01\n"
        "# System Banner Directive\n"
        "\n"
        "/* Single line block comment */\n"
        "set system host-name ROUTER-1\n"
        "/*\n"
        "   Multi-line block comment line 1\n"
        "   Multi-line block comment line 2\n"
        "*/\n"
        "set system services ssh\n"
    )
    parser = JunosSetParser()
    statements = parser.parse(text)

    assert len(statements) == 2
    assert statements[0].line_no == 5
    assert statements[0].tokens == ["set", "system", "host-name", "ROUTER-1"]

    assert statements[1].line_no == 10
    assert statements[1].tokens == ["set", "system", "services", "ssh"]


def test_junos_parser_golden_file():
    """Verify full parsing of representative synthetic Junos fixture."""
    assert SAMPLE_JUNOS_PATH.exists(), f"Sample fixture missing at {SAMPLE_JUNOS_PATH}"
    content = SAMPLE_JUNOS_PATH.read_text(encoding="utf-8")

    parser = JunosSetParser()
    statements = parser.parse(content, configuration_id="cfg_junos_test_01")

    assert len(statements) > 10
    assert all(s.vendor == "juniper" for s in statements)
    assert all(s.parser_type == "junos_set" for s in statements)
    assert all(s.configuration_id == "cfg_junos_test_01" for s in statements)
    assert all(s.line_no >= 1 for s in statements)

    # Verify ssh root-login statement
    root_login_stmt = next(
        s for s in statements if len(s.tokens) >= 5 and s.tokens[3:5] == ["ssh", "root-login"]
    )
    assert root_login_stmt.tokens[5] == "deny"


def test_junos_parser_determinism():
    """Verify that parsing identical input repeatedly produces strictly identical output."""
    content = SAMPLE_JUNOS_PATH.read_text(encoding="utf-8")
    parser = JunosSetParser()

    run1 = parser.parse(content)
    run2 = parser.parse(content)

    assert len(run1) == len(run2)
    for s1, s2 in zip(run1, run2):
        assert s1.line_no == s2.line_no
        assert s1.raw == s2.raw
        assert s1.context == s2.context
        assert s1.tokens == s2.tokens
        assert s1.normalized_path == s2.normalized_path
