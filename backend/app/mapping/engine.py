"""Declarative mapping engine: converts Statement stream into canonical Facts.

Interprets YAML vendor mapping packs without hardcoding vendor semantics in Python.
Performs deterministic matching, evidence tracking, conflict handling,
and transparent coverage accounting.
"""

from datetime import datetime, timezone
from typing import Any

from app.mapping.loader import default_pack_registry
from app.mapping.matcher import StatementMatcher
from app.mapping.schema import PackDefinition
from app.models.device import Coverage
from app.models.fact import Evidence, Fact, FactCategory, FactSource, FactState
from app.models.state import Unrecognised
from app.models.statement import Statement


SECURITY_KEYWORDS: set[str] = {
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
    "isakmp",
    "vpn",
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
    "permit",
    "deny",
    "shutdown",
}


def is_security_relevant(stmt: Statement) -> bool:
    """Determine if a statement contains security-relevant syntax/tokens."""
    raw_lower = stmt.raw.lower()
    tokens_lower = [t.lower() for t in stmt.tokens]
    return any(
        kw in raw_lower or any(kw in t for t in tokens_lower)
        for kw in SECURITY_KEYWORDS
    )


def cast_value(val: str, value_type: str) -> Any:
    """Safely cast regex-captured string values into expected types."""
    if value_type == "int":
        try:
            return int(val)
        except ValueError:
            return val
    elif value_type == "bool":
        return val.strip().lower() in ("true", "1", "yes", "enable", "enabled", "accept")
    return val


class MappingEngine:
    """Interprets declarative YAML packs against Statement streams."""

    def __init__(self, pack_registry=None) -> None:
        self.pack_registry = pack_registry or default_pack_registry

    def map_statements(
        self,
        statements: list[Statement],
        vendor: str,
        configuration_id: str | None = None,
    ) -> tuple[dict[str, Fact], list[Unrecognised], Coverage]:
        """Transform statements into canonical facts, unrecognised list, and coverage metrics.

        Returns:
            tuple[dict[str, Fact], list[Unrecognised], Coverage]
        """
        pack = self.pack_registry.get(vendor)
        total_statements = len(statements)

        # Handle UNKNOWN or unsupported vendor pack
        if not pack:
            unrecognised: list[Unrecognised] = []
            sec_candidates = 0
            other_candidates = 0

            for stmt in statements:
                is_sec = is_security_relevant(stmt)
                unrecognised.append(
                    Unrecognised(
                        line_no=stmt.line_no,
                        raw=stmt.raw,
                        context=stmt.context,
                        security_relevant=is_sec,
                    )
                )
                if is_sec:
                    sec_candidates += 1
                else:
                    other_candidates += 1

            cov = Coverage(
                total_statements=total_statements,
                mapped=0,
                unrecognised_security_candidates=sec_candidates,
                unparsed_other=other_candidates,
            )
            return {}, unrecognised, cov

        facts: dict[str, Fact] = {}
        unrecognised_list: list[Unrecognised] = []
        mapped_line_numbers: set[int] = set()

        now = datetime.now(timezone.utc)

        for stmt in statements:
            matched_any_rule = False

            for rule in pack.rules:
                is_match, captured_groups = StatementMatcher.matches(rule.match, stmt)
                if not is_match:
                    continue

                matched_any_rule = True
                mapped_line_numbers.add(stmt.line_no)

                # Determine emitted value
                if rule.emits.value_from_group and rule.emits.value_from_group in captured_groups:
                    raw_val = captured_groups[rule.emits.value_from_group]
                    emitted_val = cast_value(raw_val, rule.emits.value_type)
                else:
                    emitted_val = rule.emits.value

                ev = Evidence(
                    line_no=stmt.line_no,
                    raw=stmt.raw,
                    context=stmt.context,
                )

                field_name = rule.emits.field

                if field_name not in facts:
                    # New fact registration
                    facts[field_name] = Fact(
                        field=field_name,
                        value=emitted_val,
                        value_type=rule.emits.value_type,  # type: ignore[arg-type]
                        state=rule.emits.state,
                        category=rule.emits.category,
                        confidence=rule.emits.confidence,
                        evidence=[ev],
                        source=FactSource(
                            parser=stmt.parser_type,
                            pack=pack.pack_name,
                            origin="learned" if ("learned" in pack.pack_name.lower() or "learned" in rule.id.lower()) else "builtin",
                            mapping_id=rule.id,
                        ),
                        vendor=vendor,
                        extracted_at=now,
                    )
                else:
                    # Existing fact: check for conflict vs corroboration
                    existing_fact = facts[field_name]

                    # Detect conflict: differing values or conflicting states
                    if existing_fact.value != emitted_val or existing_fact.state != rule.emits.state:
                        existing_fact.state = FactState.CONFLICT
                    
                    # Preserve evidence from all matching lines
                    if not any(e.line_no == ev.line_no for e in existing_fact.evidence):
                        existing_fact.evidence.append(ev)

            # If no rule matched this statement, triage as unrecognised
            if not matched_any_rule:
                is_sec = is_security_relevant(stmt)
                unrecognised_list.append(
                    Unrecognised(
                        line_no=stmt.line_no,
                        raw=stmt.raw,
                        context=stmt.context,
                        security_relevant=is_sec,
                    )
                )

        # Coverage accounting
        mapped_count = len(mapped_line_numbers)
        sec_candidates = sum(1 for u in unrecognised_list if u.security_relevant)
        other_candidates = sum(1 for u in unrecognised_list if not u.security_relevant)

        coverage = Coverage(
            total_statements=total_statements,
            mapped=mapped_count,
            unrecognised_security_candidates=sec_candidates,
            unparsed_other=other_candidates,
        )

        return facts, unrecognised_list, coverage


# Global instance
default_mapping_engine = MappingEngine()
