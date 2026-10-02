"""Unit tests for the secret redaction engine (app.core.redaction)."""

from app.core.redaction import redact_config


def test_redact_snmp_community_preserves_structure():
    """Verify SNMP community string is replaced while preserving line structure and permissions."""
    raw = "snmp-server community SuperSecretKey123 RO\n"
    res = redact_config(raw)
    assert res.redaction_count == 1
    assert "SuperSecretKey123" not in res.redacted_text
    assert res.redacted_text == "snmp-server community [REDACTED] RO\n"
    assert "snmp_community" in res.redaction_types


def test_redact_snmp_community_rw_and_views():
    """Verify SNMP community string with complex permissions is properly redacted."""
    raw = "snmp-server community private RW 10\n"
    res = redact_config(raw)
    assert "private" not in res.redacted_text
    assert res.redacted_text == "snmp-server community [REDACTED] RW 10\n"


def test_redact_cisco_type5_secret():
    """Verify Cisco Type-5 MD5 secret hash is redacted."""
    raw = "enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0\n"
    res = redact_config(raw)
    assert res.redaction_count == 1
    assert "$1$mERr$hx5rVt7rPNoS4wqbXKX7m0" not in res.redacted_text
    assert res.redacted_text == "enable secret 5 [REDACTED]\n"
    assert "cisco_type5_secret" in res.redaction_types


def test_redact_cisco_type7_password():
    """Verify Cisco Type-7 password is redacted."""
    raw = (
        "enable password 7 0822455B0A\n"
        "line vty 0 4\n"
        " password 7 0822455B0A\n"
    )
    res = redact_config(raw)
    assert res.redaction_count == 2
    assert "0822455B0A" not in res.redacted_text
    assert "enable password 7 [REDACTED]\n" in res.redacted_text
    assert " password 7 [REDACTED]\n" in res.redacted_text


def test_redact_cisco_type8_9_secret():
    """Verify Cisco Type-8 and Type-9 PBKDF2/Scrypt hashes are redacted."""
    raw = (
        "enable secret 8 $8$abc$xyz123\n"
        "username admin secret 9 $9$def$uvw456\n"
    )
    res = redact_config(raw)
    assert res.redaction_count == 2
    assert "$8$abc$xyz123" not in res.redacted_text
    assert "$9$def$uvw456" not in res.redacted_text
    assert "enable secret 8 [REDACTED]\n" in res.redacted_text
    assert "username admin secret 9 [REDACTED]\n" in res.redacted_text


def test_redact_plain_enable_and_line_passwords():
    """Verify plain passwords are redacted."""
    raw = (
        "enable secret myClearSecret\n"
        "username operator password cisco123\n"
        "line vty 0 15\n"
        " password vtySecret\n"
    )
    res = redact_config(raw)
    assert "myClearSecret" not in res.redacted_text
    assert "cisco123" not in res.redacted_text
    assert "vtySecret" not in res.redacted_text
    assert "enable secret [REDACTED]\n" in res.redacted_text
    assert "username operator password [REDACTED]\n" in res.redacted_text
    assert " password [REDACTED]\n" in res.redacted_text


def test_redact_preshared_keys_and_isakmp():
    """Verify IPsec and IKE pre-shared keys are redacted."""
    raw = (
        "crypto isakmp key VpnSecretKey address 192.168.1.1\n"
        "pre-shared-key local 0 RemoteSecretKey\n"
        "key-string MyCryptoKeyString\n"
    )
    res = redact_config(raw)
    assert "VpnSecretKey" not in res.redacted_text
    assert "RemoteSecretKey" not in res.redacted_text
    assert "MyCryptoKeyString" not in res.redacted_text
    assert "crypto isakmp key [REDACTED] address 192.168.1.1\n" in res.redacted_text
    assert "pre-shared-key local 0 [REDACTED]\n" in res.redacted_text
    assert "key-string [REDACTED]\n" in res.redacted_text


def test_redact_aaa_server_keys():
    """Verify RADIUS and TACACS server keys are redacted."""
    raw = (
        "tacacs-server key 7 0822455B0A\n"
        "radius-server key RadiusSecret99\n"
    )
    res = redact_config(raw)
    assert "0822455B0A" not in res.redacted_text
    assert "RadiusSecret99" not in res.redacted_text
    assert "tacacs-server key 7 [REDACTED]\n" in res.redacted_text
    assert "radius-server key [REDACTED]\n" in res.redacted_text
