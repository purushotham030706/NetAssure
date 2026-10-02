"""Deterministic statement matching engine for declarative mapping rules."""

import re
from typing import Any

from app.mapping.schema import MatchCriteria
from app.models.statement import Statement


class StatementMatcher:
    """Evaluates declarative MatchCriteria against Statement objects deterministically."""

    @staticmethod
    def matches(criteria: MatchCriteria, stmt: Statement) -> tuple[bool, dict[str, str]]:
        """Determine if a Statement satisfies all specified criteria.

        Returns:
            tuple[bool, dict[str, str]]: (is_match, captured_regex_groups)
        """
        captured_groups: dict[str, str] = {}
        tokens_lower = [t.lower() for t in stmt.tokens]
        raw_stripped = stmt.raw.strip()
        path_lower = stmt.normalized_path.lower()

        # 1. Exact tokens match
        if criteria.exact_tokens is not None:
            expected_lower = [t.lower() for t in criteria.exact_tokens]
            if tokens_lower != expected_lower:
                return False, {}

        # 2. Prefix tokens match
        if criteria.prefix_tokens is not None:
            expected_prefix = [t.lower() for t in criteria.prefix_tokens]
            if len(tokens_lower) < len(expected_prefix) or tokens_lower[: len(expected_prefix)] != expected_prefix:
                return False, {}

        # 3. Context contains match
        if criteria.context_contains is not None:
            target = criteria.context_contains.lower()
            context_matched = any(target in ctx.lower() for ctx in stmt.context)
            if not context_matched:
                return False, {}

        # 4. Context equals match
        if criteria.context_equals is not None:
            target = criteria.context_equals.lower()
            context_matched = any(target == ctx.lower() for ctx in stmt.context)
            if not context_matched:
                return False, {}

        # 5. Path contains match
        if criteria.path_contains is not None:
            if criteria.path_contains.lower() not in path_lower:
                return False, {}

        # 6. Path equals match
        if criteria.path_equals is not None:
            if criteria.path_equals.lower() != path_lower:
                return False, {}

        # 7. Regex pattern match
        if criteria.pattern is not None:
            try:
                rx = re.compile(criteria.pattern, re.IGNORECASE)
                m = rx.search(raw_stripped)
                if not m:
                    # Also try search on normalized_path
                    m = rx.search(stmt.normalized_path)
                if not m:
                    return False, {}
                captured_groups = m.groupdict()
            except re.error:
                return False, {}

        return True, captured_groups
