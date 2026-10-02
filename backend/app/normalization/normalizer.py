"""Normalization engine and fact extraction foundation.

Converts vendor-specific Statements into normalized, vendor-neutral Fact objects.
Preserves explicit line-level evidence and provenance.
Does NOT execute compliance rules or generate compliance verdicts.
"""

from datetime import datetime, timezone
import re
from typing import Any

from app.models.fact import Evidence, Fact, FactCategory, FactSource, FactState
from app.models.state import Unrecognised
from app.models.statement import Statement


class Normalizer:
    """Normalizes vendor Statement objects into vendor-neutral Fact objects."""

    SECURITY_KEYWORDS = {
        "ssh",
        "telnet",
        "http",
        "https",
        "snmp",
        "password",
        "secret",
        "login",
        "authentication",
        "aaa",
        "tacacs",
        "radius",
        "certificate",
        "ssl",
        "tls",
        "crypto",
        "ipsec",
        "firewall",
        "acl",
        "access-list",
        "ntp",
        "syslog",
        "logging",
        "banner",
        "timeout",
        "exec-timeout",
        "root-login",
        "admin",
    }

    def normalize(
        self,
        statements: list[Statement],
        vendor: str,
        configuration_id: str | None = None,
    ) -> tuple[dict[str, Fact], list[Unrecognised]]:
        """Extract vendor-neutral Fact objects and unrecognised statements.

        Returns:
            tuple[dict[str, Fact], list[Unrecognised]]:
            - Dictionary of canonical facts keyed by dotted field ID
            - List of unrecognised statements categorized by security relevance
        """
        facts: dict[str, Fact] = {}
        unrecognised: list[Unrecognised] = []

        now = datetime.now(timezone.utc)
        vendor_clean = vendor.strip().lower()

        for stmt in statements:
            raw = stmt.raw
            stripped = raw.strip()
            tokens_lower = [t.lower() for t in stmt.tokens]

            ev = Evidence(
                line_no=stmt.line_no,
                raw=raw,
                context=stmt.context,
            )

            matched = False

            # ==========================================
            # 1. CISCO NORMALIZATION RULES
            # ==========================================
            if vendor_clean in ("cisco", "cisco_iosxe", "cisco_ios"):
                if stripped.lower() == "no ip http server":
                    facts["mgmt.http.server_enabled"] = Fact(
                        field="mgmt.http.server_enabled",
                        value=False,
                        value_type="bool",
                        state=FactState.PRESENT,
                        category=FactCategory.SERVICES,
                        confidence=1.0,
                        evidence=[ev],
                        source=FactSource(parser="indent_cli", pack="cisco_iosxe", origin="builtin"),
                        vendor="cisco",
                        extracted_at=now,
                    )
                    matched = True

                elif stripped.lower() == "ip http secure-server":
                    facts["mgmt.https.server_enabled"] = Fact(
                        field="mgmt.https.server_enabled",
                        value=True,
                        value_type="bool",
                        state=FactState.PRESENT,
                        category=FactCategory.SERVICES,
                        confidence=1.0,
                        evidence=[ev],
                        source=FactSource(parser="indent_cli", pack="cisco_iosxe", origin="builtin"),
                        vendor="cisco",
                        extracted_at=now,
                    )
                    matched = True

                elif len(tokens_lower) >= 4 and tokens_lower[:3] == ["ip", "ssh", "version"]:
                    try:
                        ssh_ver = int(tokens_lower[3])
                        facts["mgmt.ssh.version"] = Fact(
                            field="mgmt.ssh.version",
                            value=ssh_ver,
                            value_type="int",
                            state=FactState.PRESENT,
                            category=FactCategory.MANAGEMENT,
                            confidence=1.0,
                            evidence=[ev],
                            source=FactSource(parser="indent_cli", pack="cisco_iosxe", origin="builtin"),
                            vendor="cisco",
                            extracted_at=now,
                        )
                        matched = True
                    except ValueError:
                        pass

                elif stripped.lower() == "no ip domain lookup":
                    facts["services.dns.domain_lookup"] = Fact(
                        field="services.dns.domain_lookup",
                        value=False,
                        value_type="bool",
                        state=FactState.PRESENT,
                        category=FactCategory.SERVICES,
                        confidence=1.0,
                        evidence=[ev],
                        source=FactSource(parser="indent_cli", pack="cisco_iosxe", origin="builtin"),
                        vendor="cisco",
                        extracted_at=now,
                    )
                    matched = True

                elif stripped.lower() == "service password-encryption":
                    facts["auth.password_encryption_enabled"] = Fact(
                        field="auth.password_encryption_enabled",
                        value=True,
                        value_type="bool",
                        state=FactState.PRESENT,
                        category=FactCategory.AUTHENTICATION,
                        confidence=1.0,
                        evidence=[ev],
                        source=FactSource(parser="indent_cli", pack="cisco_iosxe", origin="builtin"),
                        vendor="cisco",
                        extracted_at=now,
                    )
                    matched = True

            # ==========================================
            # 2. FORTINET NORMALIZATION RULES
            # ==========================================
            elif vendor_clean in ("fortinet", "fortios"):
                if len(tokens_lower) >= 3 and tokens_lower[0] == "set" and tokens_lower[1] == "hostname":
                    facts["device.hostname"] = Fact(
                        field="device.hostname",
                        value=stmt.tokens[2],
                        value_type="string",
                        state=FactState.PRESENT,
                        category=FactCategory.MANAGEMENT,
                        confidence=1.0,
                        evidence=[ev],
                        source=FactSource(parser="fortios_block", pack="fortios", origin="builtin"),
                        vendor="fortinet",
                        extracted_at=now,
                    )
                    matched = True

                elif len(tokens_lower) >= 3 and tokens_lower[0] == "set" and tokens_lower[1] == "admin-ssh-port":
                    try:
                        port_val = int(tokens_lower[2])
                        facts["mgmt.ssh.port"] = Fact(
                            field="mgmt.ssh.port",
                            value=port_val,
                            value_type="int",
                            state=FactState.PRESENT,
                            category=FactCategory.MANAGEMENT,
                            confidence=1.0,
                            evidence=[ev],
                            source=FactSource(parser="fortios_block", pack="fortios", origin="builtin"),
                            vendor="fortinet",
                            extracted_at=now,
                        )
                        matched = True
                    except ValueError:
                        pass

            # ==========================================
            # 3. JUNIPER NORMALIZATION RULES
            # ==========================================
            elif vendor_clean in ("juniper", "junos"):
                if tokens_lower == ["set", "system", "services", "ssh"]:
                    facts["mgmt.ssh.enabled"] = Fact(
                        field="mgmt.ssh.enabled",
                        value=True,
                        value_type="bool",
                        state=FactState.PRESENT,
                        category=FactCategory.MANAGEMENT,
                        confidence=1.0,
                        evidence=[ev],
                        source=FactSource(parser="junos_set", pack="junos", origin="builtin"),
                        vendor="juniper",
                        extracted_at=now,
                    )
                    matched = True

                elif len(tokens_lower) >= 6 and tokens_lower[:5] == ["set", "system", "services", "ssh", "root-login"]:
                    facts["mgmt.ssh.root_login"] = Fact(
                        field="mgmt.ssh.root_login",
                        value=tokens_lower[5],
                        value_type="enum",
                        state=FactState.PRESENT,
                        category=FactCategory.AUTHENTICATION,
                        confidence=1.0,
                        evidence=[ev],
                        source=FactSource(parser="junos_set", pack="junos", origin="builtin"),
                        vendor="juniper",
                        extracted_at=now,
                    )
                    matched = True

                elif len(tokens_lower) >= 4 and tokens_lower[:3] == ["set", "system", "host-name"]:
                    facts["device.hostname"] = Fact(
                        field="device.hostname",
                        value=stmt.tokens[3],
                        value_type="string",
                        state=FactState.PRESENT,
                        category=FactCategory.MANAGEMENT,
                        confidence=1.0,
                        evidence=[ev],
                        source=FactSource(parser="junos_set", pack="junos", origin="builtin"),
                        vendor="juniper",
                        extracted_at=now,
                    )
                    matched = True

            # If not matched to a core fact, check if security relevant
            if not matched:
                is_security = any(kw in tokens_lower for kw in self.SECURITY_KEYWORDS)
                unrecognised.append(
                    Unrecognised(
                        line_no=stmt.line_no,
                        raw=stmt.raw,
                        context=stmt.context,
                        security_relevant=is_security,
                    )
                )

        return facts, unrecognised


# Global instance
default_normalizer = Normalizer()
