"""Modular sensitive secret and credential redaction pipeline.

Ensures sensitive values (Cisco type-5/7/8/9 hashes, passwords, SNMP community strings,
pre-shared keys, TACACS/RADIUS keys) are redacted BEFORE persistent storage and
BEFORE any analysis, while strictly preserving configuration syntax and context hierarchy.
"""

import re
from dataclasses import dataclass, field
from typing import Callable, Pattern


@dataclass
class RedactionResult:
    """Outcome of configuration secret redaction."""

    redacted_text: str
    redaction_count: int
    redaction_types: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class RedactionRule:
    """Individual declarative redaction pattern."""

    name: str
    pattern: Pattern[str]
    replacement: str | Callable[[re.Match[str]], str]
    description: str


class Redactor:
    """Redaction engine executing an ordered sequence of structural regex transforms."""

    def __init__(self) -> None:
        self.rules: list[RedactionRule] = [
            # 1. SNMP community strings (preserve permissions/view clauses)
            # Example: snmp-server community public RO -> snmp-server community [REDACTED] RO
            RedactionRule(
                name="snmp_community",
                pattern=re.compile(
                    r"(?i)(^\s*snmp-server\s+community\s+)(\S+)(.*$)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]\g<3>",
                description="SNMP v1/v2c community string",
            ),
            # 2. Cisco enable / username secret type 5 (MD5 hash)
            # Example: enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0
            RedactionRule(
                name="cisco_type5_secret",
                pattern=re.compile(
                    r"(?i)(^\s*(?:enable\s+secret|username\s+\S+\s+secret)\s+5\s+)(\S+)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]",
                description="Cisco Type-5 MD5 secret hash",
            ),
            # 3. Cisco password type 7 (Vigenère cipher)
            # Example: password 7 0822455B0A, enable password 7 0822455B0A
            RedactionRule(
                name="cisco_type7_password",
                pattern=re.compile(
                    r"(?i)(^\s*(?:enable\s+password|username\s+\S+\s+password|password)\s+7\s+)(\S+)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]",
                description="Cisco Type-7 reversible password",
            ),
            # 4. Cisco secret type 8/9 (PBKDF2 / Scrypt)
            # Example: enable secret 8 ..., username admin secret 9 ...
            RedactionRule(
                name="cisco_type8_9_secret",
                pattern=re.compile(
                    r"(?i)(^\s*(?:enable\s+secret|username\s+\S+\s+secret)\s+[89]\s+)(\S+)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]",
                description="Cisco Type-8 / Type-9 secret hash",
            ),
            # 5. Generic plain enable secret / password (plain or type 0 only, excluding type 5, 7, 8, 9)
            # Example: enable secret mypassword, enable password cisco123
            RedactionRule(
                name="cisco_plain_secret",
                pattern=re.compile(
                    r"(?i)(^\s*(?:enable\s+secret|enable\s+password)(?:\s+0)?\s+)(?![5789]\s+)(\S+)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]",
                description="Cisco plaintext enable secret/password",
            ),
            # 6. Username secret / password (plain or type 0 only, excluding type 5, 7, 8, 9)
            # Example: username admin password 0 cisco, username test password secretpass
            RedactionRule(
                name="cisco_username_password",
                pattern=re.compile(
                    r"(?i)(^\s*username\s+\S+\s+(?:password|secret)(?:\s+0)?\s+)(?![5789]\s+)(\S+)(.*$)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]\g<3>",
                description="Username authentication credentials",
            ),
            # 7. Line vty / con password (excluding type 7)
            # Example: password mylinepass, password 0 mylinepass
            RedactionRule(
                name="cisco_line_password",
                pattern=re.compile(
                    r"(?i)(^\s*password(?:\s+0)?\s+)(?!7\s+)(\S+)(.*$)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]\g<3>",
                description="Console or VTY line authentication password",
            ),
            # 8. IPsec / IKE Pre-Shared Keys (PSK)
            # Example: crypto isakmp key mykey123 address 10.0.0.1
            RedactionRule(
                name="cisco_isakmp_key",
                pattern=re.compile(
                    r"(?i)(^\s*crypto\s+isakmp\s+key(?:\s+[06])?\s+)(\S+)(\s+address\s+.*$)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]\g<3>",
                description="IKE Phase 1 ISAKMP pre-shared key",
            ),
            # 9. Generic pre-shared-key statement
            # Example: pre-shared-key local 0 SecretKey123
            RedactionRule(
                name="pre_shared_key",
                pattern=re.compile(
                    r"(?i)(^\s*pre-shared-key(?:\s+(?:local|remote|hex))?(?:\s+[06])?\s+)(\S+)(.*$)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]\g<3>",
                description="Generic pre-shared key",
            ),
            # 10. RADIUS / TACACS+ server shared keys
            # Example: tacacs-server key 7 0822455B0A, radius-server key SharedSecret1
            RedactionRule(
                name="aaa_server_key",
                pattern=re.compile(
                    r"(?i)(^\s*(?:tacacs-server|radius-server)\s+key(?:\s+[07])?\s+)(\S+)(.*$)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]\g<3>",
                description="RADIUS / TACACS+ server shared key",
            ),
            # 11. BGP neighbor and OSPF routing authentication keys
            # Example: neighbor 10.1.1.1 password CiscoBgpPass
            RedactionRule(
                name="routing_auth_key",
                pattern=re.compile(
                    r"(?i)(^\s*(?:neighbor\s+\S+\s+password|ip\s+ospf\s+message-digest-key\s+\d+\s+md5)\s+)(\S+)(.*$)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]\g<3>",
                description="Routing protocol neighbor authentication key",
            ),
            # 12. Generic key-string in key-chains
            # Example: key-string SecretString123
            RedactionRule(
                name="key_string",
                pattern=re.compile(
                    r"(?i)(^\s*key-string(?:\s+[07])?\s+)(\S+)(.*$)",
                    re.MULTILINE,
                ),
                replacement=r"\g<1>[REDACTED]\g<3>",
                description="Key chain cryptographic key string",
            ),
        ]

    def redact(self, text: str) -> RedactionResult:
        """Execute redaction pipeline over raw configuration text.

        Args:
            text: Raw configuration text.

        Returns:
            RedactionResult containing the redacted text, counts, and matched types.
        """
        current_text = text
        total_redactions = 0
        matched_types: list[str] = []
        warnings: list[str] = []

        for rule in self.rules:
            # Count matches that do not already contain [REDACTED]
            matches = list(rule.pattern.finditer(current_text))
            if matches:
                fresh_matches = [m for m in matches if "[REDACTED]" not in m.group(0)]
                count = len(fresh_matches)
                if count > 0:
                    current_text = rule.pattern.sub(rule.replacement, current_text)
                    total_redactions += count
                    if rule.name not in matched_types:
                        matched_types.append(rule.name)

        # Detect potential high-entropy or unredacted password candidates
        candidate_leak_check = re.findall(
            r"(?i)\b(?:password|secret|preshared-key)\s+([A-Za-z0-9!@#$%^&*()_+]{8,})\b",
            current_text,
        )
        for cand in candidate_leak_check:
            if cand != "[REDACTED]":
                warnings.append("Possible unclassified credential candidate detected")
                break

        return RedactionResult(
            redacted_text=current_text,
            redaction_count=total_redactions,
            redaction_types=matched_types,
            warnings=warnings,
        )


# Global default instance
default_redactor = Redactor()


def redact_config(text: str) -> RedactionResult:
    """Convenience helper to redact configuration text using the default pipeline."""
    return default_redactor.redact(text)
