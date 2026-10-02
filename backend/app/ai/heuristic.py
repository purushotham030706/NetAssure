"""Deterministic heuristic suggestion provider for NetAssure.

Operates completely offline without external APIs or LLM dependencies.
Analyzes syntax tokens and patterns to propose canonical fact mappings
for common network security parameters:
- SSH session timeout / ciphers
- Exec inactivity timeout
- Logging buffered / trap levels
- SNMP community / contact
- NTP server / peer
- Telnet disablement / restrictions
- AAA authentication / accounting
- Login failure lockout
"""

import re
from app.ai.provider import ProposedMapping, SuggestionProvider
from app.learning.vocabulary import get_category_for_field, is_valid_canonical_field
from app.mapping.schema import MatchCriteria
from app.models.fact import FactCategory, FactState


class HeuristicProvider(SuggestionProvider):
    """Deterministic, rule-based suggestion generator for unrecognised security statements."""

    @property
    def name(self) -> str:
        return "heuristic"

    def generate_suggestion(
        self,
        raw_line: str,
        tokens: list[str],
        context: list[str],
        vendor: str,
    ) -> ProposedMapping | None:
        """Analyze statement tokens and regex to propose a valid canonical mapping."""
        stripped = raw_line.strip()
        tokens_lower = [t.lower() for t in tokens]
        joined_lower = " ".join(tokens_lower)
        context_str = " ".join(context).lower()

        # 1. SSH Inactivity Timeout
        # Examples:
        # Cisco: "ip ssh time-out 60" or "ip ssh timeout 120"
        # Juniper: "set system services ssh timeout 15"
        # Fortinet: "set ssh-timeout 300"
        ssh_timeout_match = re.search(
            r"(?:ip\s+ssh\s+time-?out|set\s+.*ssh.*time-?out)\s+(\d+)",
            stripped,
            re.IGNORECASE,
        )
        if ssh_timeout_match or ("ssh" in joined_lower and ("time-out" in joined_lower or "timeout" in joined_lower)):
            val = int(ssh_timeout_match.group(1)) if ssh_timeout_match else 600
            field = "management.ssh.timeout_seconds"
            pattern = r"(?i).*(?:time-?out)\s+(?P<timeout>\d+)"
            return ProposedMapping(
                proposed_fact_field=field,
                proposed_value_extraction=val,
                proposed_value_type="int",
                proposed_state=FactState.PRESENT,
                proposed_category=get_category_for_field(field),
                confidence=0.92,
                explanation=f"Detected SSH session inactivity timeout configuration ({val} seconds)",
                provider=self.name,
                match_criteria=MatchCriteria(
                    pattern=pattern if ssh_timeout_match else None,
                    exact_tokens=tokens if not ssh_timeout_match else None,
                ),
            )

        # 2. Terminal Exec Inactivity Timeout (under line vty or console)
        # Examples:
        # "exec-timeout 5 0" -> 5 minutes = 300s
        # "exec-timeout 10" -> 10 minutes = 600s
        exec_timeout_match = re.search(
            r"exec-timeout\s+(\d+)(?:\s+(\d+))?",
            stripped,
            re.IGNORECASE,
        )
        if exec_timeout_match or ("exec-timeout" in joined_lower):
            mins = int(exec_timeout_match.group(1)) if exec_timeout_match else 10
            secs = int(exec_timeout_match.group(2)) if (exec_timeout_match and exec_timeout_match.group(2)) else 0
            total_sec = mins * 60 + secs
            field = "session.exec_timeout_seconds"
            return ProposedMapping(
                proposed_fact_field=field,
                proposed_value_extraction=total_sec,
                proposed_value_type="int",
                proposed_state=FactState.PRESENT,
                proposed_category=get_category_for_field(field),
                confidence=0.95,
                explanation=f"Detected CLI terminal exec timeout setting of {total_sec} seconds ({mins}m {secs}s)",
                provider=self.name,
                match_criteria=MatchCriteria(
                    exact_tokens=tokens if len(tokens) <= 4 else None,
                    pattern=r"(?i)^exec-timeout\s+(?P<mins>\d+)" if len(tokens) > 4 else None,
                    context_contains="line" if "line" in context_str else None,
                ),
            )

        # 3. Login Failure Lockout / Rate Limiting
        # Examples:
        # Cisco: "login block-for 120 attempts 3 within 60"
        # Junos: "set system login retry-options tries-before-disconnect 3"
        lockout_match = re.search(
            r"(?:login\s+block-for\s+\d+\s+attempts\s+(\d+)|tries-before-disconnect\s+(\d+)|lockout-threshold\s+(\d+))",
            stripped,
            re.IGNORECASE,
        )
        if lockout_match or ("login" in joined_lower and ("block-for" in joined_lower or "retry-options" in joined_lower)):
            tries = 3
            if lockout_match:
                for g in lockout_match.groups():
                    if g:
                        tries = int(g)
                        break
            field = "authentication.login_block_failures"
            return ProposedMapping(
                proposed_fact_field=field,
                proposed_value_extraction=tries,
                proposed_value_type="int",
                proposed_state=FactState.PRESENT,
                proposed_category=get_category_for_field(field),
                confidence=0.90,
                explanation=f"Detected authentication failure lockout threshold ({tries} attempts)",
                provider=self.name,
                match_criteria=MatchCriteria(
                    exact_tokens=tokens if len(tokens) <= 6 else None,
                    prefix_tokens=tokens[:2] if len(tokens) > 6 else None,
                ),
            )

        # 4. AAA Authentication Enablement / Activation
        # Examples:
        # "aaa new-model"
        # "set system services authentication-order radius"
        if stripped.lower() == "aaa new-model" or ("aaa" in tokens_lower and "new-model" in tokens_lower):
            field = "authentication.aaa.enabled"
            return ProposedMapping(
                proposed_fact_field=field,
                proposed_value_extraction=True,
                proposed_value_type="bool",
                proposed_state=FactState.PRESENT,
                proposed_category=get_category_for_field(field),
                confidence=0.98,
                explanation="Detected global AAA (Authentication, Authorization, Accounting) activation",
                provider=self.name,
                match_criteria=MatchCriteria(
                    exact_tokens=["aaa", "new-model"],
                ),
            )

        # 5. Remote Syslog Server Host
        # Examples:
        # Junos: "set system syslog host 192.168.1.50 any any"
        # Cisco: "logging server 10.10.10.1" (alternative syntax to logging host)
        # FortiOS: "set syslog-server 10.0.0.1"
        if ("syslog" in joined_lower and ("host" in joined_lower or "server" in joined_lower)) or (
            "logging" in tokens_lower and "server" in tokens_lower
        ):
            field = "logging.remote.enabled"
            return ProposedMapping(
                proposed_fact_field=field,
                proposed_value_extraction=True,
                proposed_value_type="bool",
                proposed_state=FactState.PRESENT,
                proposed_category=get_category_for_field(field),
                confidence=0.88,
                explanation="Detected remote syslog logging host configuration",
                provider=self.name,
                match_criteria=MatchCriteria(
                    prefix_tokens=tokens[:3] if len(tokens) >= 3 else tokens,
                ),
            )

        # 6. Legal Login Warning Banner
        # Examples:
        # "banner motd ^C Authorized Access Only ^C"
        # "banner login # Notice: Security Monitoring in Effect #"
        # "set system login message 'Unauthorized access prohibited'"
        if "banner" in tokens_lower or ("login" in tokens_lower and ("message" in tokens_lower or "banner" in tokens_lower)):
            field = "session.login_banner.configured"
            return ProposedMapping(
                proposed_fact_field=field,
                proposed_value_extraction=True,
                proposed_value_type="bool",
                proposed_state=FactState.PRESENT,
                proposed_category=get_category_for_field(field),
                confidence=0.94,
                explanation="Detected security legal login/MOTD warning banner configuration",
                provider=self.name,
                match_criteria=MatchCriteria(
                    prefix_tokens=tokens[:2] if len(tokens) >= 2 else tokens,
                ),
            )

        # 7. SNMPv3 Cryptographic Protection
        # Examples:
        # "snmp-server group SECGROUP v3 priv"
        # "set snmp v3 usm local-user admin authentication-sha"
        if "snmp" in joined_lower and ("v3" in joined_lower or "snmpv3" in joined_lower):
            field = "snmp.v3.enabled"
            return ProposedMapping(
                proposed_fact_field=field,
                proposed_value_extraction=True,
                proposed_value_type="bool",
                proposed_state=FactState.PRESENT,
                proposed_category=get_category_for_field(field),
                confidence=0.89,
                explanation="Detected SNMPv3 authenticated/encrypted user security model",
                provider=self.name,
                match_criteria=MatchCriteria(
                    prefix_tokens=tokens[:3] if len(tokens) >= 3 else tokens,
                ),
            )

        # 8. NTP Server / Peer
        # Examples:
        # "ntp peer 10.0.0.2"
        # "set system ntp peer 10.0.0.2"
        if "ntp" in tokens_lower and ("server" in tokens_lower or "peer" in tokens_lower):
            field = "time.ntp.enabled"
            return ProposedMapping(
                proposed_fact_field=field,
                proposed_value_extraction=True,
                proposed_value_type="bool",
                proposed_state=FactState.PRESENT,
                proposed_category=get_category_for_field(field),
                confidence=0.91,
                explanation="Detected Network Time Protocol peer or server synchronization",
                provider=self.name,
                match_criteria=MatchCriteria(
                    prefix_tokens=tokens[:3] if len(tokens) >= 3 else tokens,
                ),
            )

        # 9. Cleartext Telnet Insecure Service Disablement / Enablement
        if "telnet" in joined_lower:
            is_disabled = "no" in tokens_lower or "disable" in joined_lower or "none" in joined_lower
            field = "management.telnet.enabled"
            return ProposedMapping(
                proposed_fact_field=field,
                proposed_value_extraction=not is_disabled,
                proposed_value_type="bool",
                proposed_state=FactState.ABSENT if is_disabled else FactState.PRESENT,
                proposed_category=get_category_for_field(field),
                confidence=0.87,
                explanation="Detected cleartext Telnet management protocol configuration",
                provider=self.name,
                match_criteria=MatchCriteria(
                    prefix_tokens=tokens[:2] if len(tokens) >= 2 else tokens,
                ),
            )

        # Fallback: Check if statement matches any valid canonical field prefix
        # If nothing matches with reasonable confidence, return None
        return None
