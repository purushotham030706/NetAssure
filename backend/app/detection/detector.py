"""Deterministic fingerprint-based vendor detector.

Extracts syntactic signatures to identify vendor syntax without AI or guessing.
Supports Cisco IOS/IOS-XE, Fortinet FortiOS, and Juniper Junos.
Returns UNKNOWN if fingerprints fall below confidence threshold.
"""

import re
from app.detection.base import BaseDetector, DetectionResult


class VendorDetector(BaseDetector):
    """Deterministic vendor detector for multi-vendor network device configurations."""

    # Cisco IOS / IOS-XE signature fingerprints with weights
    CISCO_SIGNATURES: list[tuple[re.Pattern[str], float, str]] = [
        (re.compile(r"^version\s+\d+\.\d+", re.MULTILINE | re.IGNORECASE), 0.35, "Cisco IOS/IOS-XE version header"),
        (re.compile(r"^boot-start-marker", re.MULTILINE | re.IGNORECASE), 0.20, "Cisco boot-start-marker"),
        (re.compile(r"^service\s+timestamps\s+(?:debug|log)", re.MULTILINE | re.IGNORECASE), 0.20, "Cisco service timestamps directive"),
        (re.compile(r"^service\s+password-encryption", re.MULTILINE | re.IGNORECASE), 0.15, "Cisco password-encryption service"),
        (re.compile(r"^line\s+(?:vty|con|aux)\s+\d+", re.MULTILINE | re.IGNORECASE), 0.25, "Cisco line vty/con block"),
        (re.compile(r"^interface\s+(?:GigabitEthernet|FastEthernet|TenGigabitEthernet|Loopback)\d+", re.MULTILINE | re.IGNORECASE), 0.25, "Cisco interface naming convention"),
        (re.compile(r"^ip\s+ssh\s+version\s+\d+", re.MULTILINE | re.IGNORECASE), 0.20, "Cisco ip ssh version syntax"),
        (re.compile(r"^snmp-server\s+community\s+", re.MULTILINE | re.IGNORECASE), 0.15, "Cisco snmp-server syntax"),
        (re.compile(r"^no\s+ip\s+domain\s+lookup", re.MULTILINE | re.IGNORECASE), 0.10, "Cisco domain-lookup command"),
        (re.compile(r"^enable\s+(?:secret|password)\s+", re.MULTILINE | re.IGNORECASE), 0.20, "Cisco enable secret/password statement"),
        (re.compile(r"^username\s+\S+\s+(?:secret|password|privilege)\s+", re.MULTILINE | re.IGNORECASE), 0.20, "Cisco username user-spec"),
    ]

    # Fortinet FortiOS signature fingerprints with weights
    FORTINET_SIGNATURES: list[tuple[re.Pattern[str], float, str]] = [
        (re.compile(r"^#config-version=", re.MULTILINE | re.IGNORECASE), 0.40, "FortiOS configuration version header"),
        (re.compile(r"^\s*config\s+system\s+(?:global|interface|admin|dns|ntp|settings|snmp)", re.MULTILINE | re.IGNORECASE), 0.35, "FortiOS config system stanza"),
        (re.compile(r"^\s*config\s+firewall\s+(?:policy|address|service|vip|schedule|profile-group)", re.MULTILINE | re.IGNORECASE), 0.35, "FortiOS config firewall stanza"),
        (re.compile(r"^\s*config\s+router\s+(?:bgp|ospf|static|rip)", re.MULTILINE | re.IGNORECASE), 0.30, "FortiOS config router stanza"),
        (re.compile(r"^\s*config\s+vpn\s+(?:ipsec|ssl)", re.MULTILINE | re.IGNORECASE), 0.30, "FortiOS config vpn stanza"),
        (re.compile(r"^\s*edit\s+(?:\d+|\"[^\"]+\"|[\w.-]+)", re.MULTILINE | re.IGNORECASE), 0.20, "FortiOS edit table scope"),
        (re.compile(r"^\s*set\s+(?:hostname|admin-ssh-port|password-policy|ssl-min-proto-version|action|srcintf|dstintf|srcaddr|dstaddr)", re.MULTILINE | re.IGNORECASE), 0.25, "FortiOS set property directive"),
        (re.compile(r"^\s*(?:next|end)\s*$", re.MULTILINE | re.IGNORECASE), 0.15, "FortiOS block delimiter (next/end)"),
    ]

    # Juniper Junos signature fingerprints with weights
    JUNIPER_SIGNATURES: list[tuple[re.Pattern[str], float, str]] = [
        (re.compile(r"^##\s+Last\s+commit:", re.MULTILINE | re.IGNORECASE), 0.40, "Junos configuration commit header"),
        (re.compile(r"^set\s+version\s+\d+\.\d+", re.MULTILINE | re.IGNORECASE), 0.35, "Junos set version statement"),
        (re.compile(r"^set\s+system\s+(?:host-name|services|login|ntp|syslog|root-authentication)", re.MULTILINE | re.IGNORECASE), 0.35, "Junos set system directive"),
        (re.compile(r"^set\s+interfaces\s+(?:ge-|xe-|et-|ae-|lo0|fxp0)", re.MULTILINE | re.IGNORECASE), 0.30, "Junos set interfaces directive"),
        (re.compile(r"^set\s+protocols\s+(?:bgp|ospf|lldp|rstp|mpls)", re.MULTILINE | re.IGNORECASE), 0.30, "Junos set protocols directive"),
        (re.compile(r"^set\s+security\s+(?:policies|zones|nat|ike|ipsec|screen)", re.MULTILINE | re.IGNORECASE), 0.35, "Junos set security policy/zone directive"),
        (re.compile(r"^set\s+snmp\s+(?:community|location|contact)", re.MULTILINE | re.IGNORECASE), 0.20, "Junos set snmp directive"),
        (re.compile(r"^set\s+chassis\s+", re.MULTILINE | re.IGNORECASE), 0.20, "Junos set chassis directive"),
    ]

    CONFIDENCE_THRESHOLD = 0.40

    def detect(self, text: str) -> DetectionResult:
        """Inspect configuration text and return vendor detection result.

        Evaluates Cisco, Fortinet, and Juniper fingerprints independently.
        Returns the highest-confidence matching vendor if >= 0.40 threshold.
        Returns 'UNKNOWN' if confidence is insufficient. Never guesses or fabricates scores.
        """
        # Score each vendor family
        cisco_score, cisco_evidence = self._evaluate_signatures(text, self.CISCO_SIGNATURES)
        fortinet_score, fortinet_evidence = self._evaluate_signatures(text, self.FORTINET_SIGNATURES)
        juniper_score, juniper_evidence = self._evaluate_signatures(text, self.JUNIPER_SIGNATURES)

        results = [
            ("cisco", cisco_score, cisco_evidence),
            ("fortinet", fortinet_score, fortinet_evidence),
            ("juniper", juniper_score, juniper_evidence),
        ]

        # Sort descending by score
        results.sort(key=lambda x: x[1], reverse=True)
        top_vendor, top_score, top_evidence = results[0]

        if top_score >= self.CONFIDENCE_THRESHOLD:
            device_type = self._determine_device_type(top_vendor, text)
            return DetectionResult(
                vendor=top_vendor,
                device_type=device_type,
                confidence=round(min(top_score, 1.0), 2),
                evidence=top_evidence,
                method="fingerprint",
            )

        # Unknown vendor fallback: honest uncertainty
        return DetectionResult(
            vendor="UNKNOWN",
            device_type="other",
            confidence=0.0,
            evidence=[],
            method="fingerprint_unmatched",
        )

    def _evaluate_signatures(
        self, text: str, signatures: list[tuple[re.Pattern[str], float, str]]
    ) -> tuple[float, list[str]]:
        score = 0.0
        evidence: list[str] = []

        for pattern, weight, description in signatures:
            match = pattern.search(text)
            if match:
                score += weight
                evidence.append(f"{description}: '{match.group(0).strip()}'")

        return score, evidence

    def _determine_device_type(self, vendor: str, text: str) -> str:
        """Derive device type heuristic based on vendor signatures."""
        if vendor == "fortinet":
            return "firewall"
        elif vendor == "juniper":
            if re.search(r"set\s+security\s+(?:policies|zones)", text, re.IGNORECASE):
                return "firewall"
            return "router"
        elif vendor == "cisco":
            if re.search(r"^vlan\s+\d+", text, re.MULTILINE | re.IGNORECASE) or re.search(r"switchport", text, re.IGNORECASE):
                return "switch"
            return "router"
        return "other"


# Global instance & helper
default_detector = VendorDetector()


def detect_vendor(text: str) -> DetectionResult:
    """Convenience function to detect vendor from configuration text."""
    return default_detector.detect(text)
