"""Unit tests for multi-vendor detection (app.detection)."""

from pathlib import Path
from app.detection import detect_vendor

SAMPLES_DIR = Path(__file__).resolve().parent.parent.parent / "sample_configs"


def test_detect_cisco_ios_xe_partial():
    """Verify Cisco configuration signatures result in 'cisco' detection."""
    cisco_sample = (
        "version 16.12\n"
        "service timestamps debug datetime msec\n"
        "service timestamps log datetime msec\n"
        "service password-encryption\n"
        "hostname Core-Router-01\n"
        "boot-start-marker\n"
        "boot-end-marker\n"
        "no ip domain lookup\n"
        "ip ssh version 2\n"
        "interface GigabitEthernet0/0/0\n"
        "line vty 0 4\n"
    )
    result = detect_vendor(cisco_sample)
    assert result.vendor == "cisco"
    assert result.confidence >= 0.80
    assert result.device_type == "router"
    assert len(result.evidence) > 0


def test_detect_fortinet_fortios_fingerprint():
    """Verify Fortinet FortiOS configuration signatures result in 'fortinet' detection."""
    forti_sample = (
        "#config-version=FG60E-6.4.4-FW-build1803-201209:opmode=0\n"
        "config system global\n"
        '    set hostname "EDGE-FW-01"\n'
        "    set admin-ssh-port 22\n"
        "end\n"
        "config firewall policy\n"
        "    edit 1\n"
        '        set name "allow-lan"\n'
        "        set action accept\n"
        "    next\n"
        "end\n"
    )
    result = detect_vendor(forti_sample)
    assert result.vendor == "fortinet"
    assert result.device_type == "firewall"
    assert result.confidence >= 0.80
    assert len(result.evidence) > 0
    assert any("FortiOS" in ev for ev in result.evidence)


def test_detect_juniper_junos_fingerprint():
    """Verify Juniper Junos configuration signatures result in 'juniper' detection."""
    junos_sample = (
        "## Last commit: 2026-03-15 08:30:00 UTC\n"
        "set version 21.4R1.12\n"
        "set system host-name EDGE-RTR-01\n"
        "set system services ssh\n"
        "set system services ssh root-login deny\n"
        "set interfaces ge-0/0/0 unit 0 family inet address 10.0.0.1/24\n"
    )
    result = detect_vendor(junos_sample)
    assert result.vendor == "juniper"
    assert result.device_type == "router"
    assert result.confidence >= 0.80
    assert len(result.evidence) > 0
    assert any("Junos" in ev for ev in result.evidence)


def test_detect_golden_sample_files():
    """Verify all repository fixture files detect their intended vendors deterministically."""
    cisco_cfg = (SAMPLES_DIR / "cisco" / "cisco_ios_xe_partial.cfg").read_text(encoding="utf-8")
    forti_cfg = (SAMPLES_DIR / "fortinet" / "fortios_sample.cfg").read_text(encoding="utf-8")
    junos_cfg = (SAMPLES_DIR / "juniper" / "junos_sample.set").read_text(encoding="utf-8")
    unknown_cfg = (SAMPLES_DIR / "unknown" / "unknown_sample.txt").read_text(encoding="utf-8")

    assert detect_vendor(cisco_cfg).vendor == "cisco"
    assert detect_vendor(forti_cfg).vendor == "fortinet"
    assert detect_vendor(junos_cfg).vendor == "juniper"
    assert detect_vendor(unknown_cfg).vendor == "UNKNOWN"


def test_detect_unknown_vendor_safely():
    """Verify unfamiliar text is safely classified as 'UNKNOWN' without guessing."""
    unknown_sample = (
        "system general {\n"
        "  name test-box;\n"
        "  domain local;\n"
        "}\n"
        "interfaces eth0 {\n"
        "  address 10.0.0.1/24;\n"
        "}\n"
    )
    result = detect_vendor(unknown_sample)
    assert result.vendor == "UNKNOWN"
    assert result.confidence == 0.0
    assert result.device_type == "other"
    assert len(result.evidence) == 0


def test_detect_empty_or_generic_text():
    """Verify arbitrary non-network text results in UNKNOWN."""
    text = "Hello world! This is a plain text file without network configuration commands."
    result = detect_vendor(text)
    assert result.vendor == "UNKNOWN"
    assert result.confidence == 0.0
