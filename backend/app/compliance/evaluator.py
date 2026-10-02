"""Deterministic rule condition evaluator for NetAssure.

Evaluates canonical SecurityState facts against explicit, declarative rule conditions.
No probabilistic decisions, no external API calls, no silent type coercions.
"""

from typing import Any
from app.models.fact import Fact, FactState
from app.models.finding import FindingStatus
from app.models.rule import Condition, Rule, RuleOperator


def _is_number(val: Any) -> bool:
    """Return True if val is int or float and NOT bool."""
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def normalize_op(op: RuleOperator | str | None) -> str:
    """Normalize operator string to uppercase canonical form."""
    if op is None:
        return "EQUALS"
    if isinstance(op, RuleOperator):
        val = op.value
    else:
        val = str(op)

    val_upper = val.upper()
    mapping = {
        "EQ": "EQUALS",
        "NE": "NOT_EQUALS",
        "GT": "GREATER_THAN",
        "GTE": "GREATER_THAN_OR_EQUAL",
        "LT": "LESS_THAN",
        "LTE": "LESS_THAN_OR_EQUAL",
        "IN": "IN",
        "NOT_IN": "NOT_IN",
        "CONTAINS": "CONTAINS",
        "NOT_CONTAINS": "NOT_CONTAINS",
        "IS_TRUE": "IS_TRUE",
        "IS_FALSE": "IS_FALSE",
        "EXISTS": "EXISTS",
        "NOT_EXISTS": "NOT_EXISTS",
        "REGEX": "REGEX",
    }
    return mapping.get(val_upper, val_upper)


class EvaluationResult:
    """Detailed result of a condition evaluation."""

    def __init__(
        self,
        verdict: FindingStatus,
        actual: Any = None,
        expected: Any = None,
        reason: str | None = None,
        fact: Fact | None = None,
    ):
        self.verdict = verdict
        self.actual = actual
        self.expected = expected
        self.reason = reason
        self.fact = fact


def evaluate_operator(op: str, actual: Any, expected: Any) -> tuple[bool, str | None]:
    """Execute deterministic comparison with strict type validation.

    Returns:
        tuple of (passed: bool, error_reason: str | None)
    """
    # 1. Existence operators
    if op == "EXISTS":
        return actual is not None, None
    if op == "NOT_EXISTS":
        return actual is None, None

    # 2. Boolean operators
    if op == "IS_TRUE":
        if not isinstance(actual, bool):
            return False, f"Type mismatch: expected boolean for IS_TRUE, got {type(actual).__name__}"
        return actual is True, None

    if op == "IS_FALSE":
        if not isinstance(actual, bool):
            return False, f"Type mismatch: expected boolean for IS_FALSE, got {type(actual).__name__}"
        return actual is False, None

    # 3. Equality / Inequality
    if op == "EQUALS":
        if actual is None and expected is None:
            return True, None
        if actual is None or expected is None:
            return False, None

        # Boolean vs non-boolean check
        if isinstance(actual, bool) or isinstance(expected, bool):
            if not (isinstance(actual, bool) and isinstance(expected, bool)):
                return False, f"Type mismatch: cannot compare bool with non-bool ({type(actual).__name__} vs {type(expected).__name__})"
            return actual == expected, None

        # Numeric equality
        if _is_number(actual) and _is_number(expected):
            return actual == expected, None

        # String or other type equality
        if type(actual) != type(expected):
            return False, f"Type mismatch: cannot compare {type(actual).__name__} with {type(expected).__name__}"

        return actual == expected, None

    if op == "NOT_EQUALS":
        passed, err = evaluate_operator("EQUALS", actual, expected)
        if err:
            return False, err
        return not passed, None

    # 4. Numeric comparisons
    if op in ("GREATER_THAN", "GREATER_THAN_OR_EQUAL", "LESS_THAN", "LESS_THAN_OR_EQUAL"):
        if not _is_number(actual) or not _is_number(expected):
            return False, f"Type mismatch: numeric comparison '{op}' requires numbers, got actual={type(actual).__name__}, expected={type(expected).__name__}"

        if op == "GREATER_THAN":
            return actual > expected, None
        if op == "GREATER_THAN_OR_EQUAL":
            return actual >= expected, None
        if op == "LESS_THAN":
            return actual < expected, None
        if op == "LESS_THAN_OR_EQUAL":
            return actual <= expected, None

    # 5. Containment
    if op == "CONTAINS":
        if isinstance(actual, list):
            return expected in actual, None
        if isinstance(actual, str):
            if not isinstance(expected, str):
                return False, f"Type mismatch: string CONTAINS requires string expected value, got {type(expected).__name__}"
            return expected in actual, None
        return False, f"Type mismatch: CONTAINS requires list or str actual value, got {type(actual).__name__}"

    if op == "NOT_CONTAINS":
        passed, err = evaluate_operator("CONTAINS", actual, expected)
        if err:
            return False, err
        return not passed, None

    if op == "IN":
        if not isinstance(expected, (list, tuple, set)):
            return False, f"Type mismatch: IN requires collection expected value, got {type(expected).__name__}"
        return actual in expected, None

    if op == "NOT_IN":
        if not isinstance(expected, (list, tuple, set)):
            return False, f"Type mismatch: NOT_IN requires collection expected value, got {type(expected).__name__}"
        return actual not in expected, None

    return False, f"Unsupported operator: {op}"


def resolve_fact(field_id: str, facts: dict[str, Fact]) -> tuple[str, Fact | None]:
    """Resolve field_id in facts dictionary, supporting canonical category aliases."""
    if field_id in facts:
        return field_id, facts[field_id]

    aliases = [
        ("mgmt.", "management."),
        ("management.", "mgmt."),
        ("auth.", "authentication."),
        ("authentication.", "auth."),
        ("sess.", "session."),
        ("session.", "sess."),
    ]
    for prefix, target in aliases:
        if field_id.startswith(prefix):
            alt_id = target + field_id[len(prefix):]
            if alt_id in facts:
                return alt_id, facts[alt_id]
    return field_id, None


def evaluate_leaf_condition(
    cond: Condition,
    rule: Rule,
    facts: dict[str, Fact],
) -> EvaluationResult:
    """Evaluate a single condition against the facts dictionary."""
    field_id = cond.field
    op = normalize_op(cond.op)
    expected = cond.value

    if not field_id:
        return EvaluationResult(
            verdict=FindingStatus.UNKNOWN,
            expected=expected,
            reason="Condition has no field specified",
        )

    field_id, fact = resolve_fact(field_id, facts)

    # 1. Fact completely missing from facts dictionary
    if fact is None:
        if op == "NOT_EXISTS":
            return EvaluationResult(
                verdict=FindingStatus.PASS,
                actual=None,
                expected=expected,
                reason=f"Fact '{field_id}' does not exist as required by NOT_EXISTS",
            )
        if op == "EXISTS":
            return EvaluationResult(
                verdict=FindingStatus.FAIL,
                actual=None,
                expected=expected,
                reason=f"Required fact '{field_id}' does not exist in configuration",
            )

        # Fall back to rule.on_absent or rule.on_unknown
        default_outcome = rule.on_absent
        if default_outcome == "PASS_DEFAULT":
            return EvaluationResult(
                verdict=FindingStatus.PASS,
                actual=None,
                expected=expected,
                reason=f"Fact '{field_id}' is not configured; passing based on safe default",
            )
        if default_outcome == "FAIL":
            return EvaluationResult(
                verdict=FindingStatus.FAIL,
                actual=None,
                expected=expected,
                reason=f"Fact '{field_id}' is absent from configuration (required by rule)",
            )
        if default_outcome == "NOT_APPLICABLE":
            return EvaluationResult(
                verdict=FindingStatus.NOT_APPLICABLE,
                actual=None,
                expected=expected,
                reason=f"Fact '{field_id}' is absent and control is not applicable",
            )

        return EvaluationResult(
            verdict=FindingStatus.UNKNOWN,
            actual=None,
            expected=expected,
            reason=f"Fact '{field_id}' was not found in configuration or mapping pack",
        )

    # 2. Fact exists with CONFLICT state
    if fact.state == FactState.CONFLICT:
        return EvaluationResult(
            verdict=FindingStatus.UNKNOWN,
            actual=fact.value,
            expected=expected,
            reason=f"Fact '{field_id}' has conflicting statements across configuration lines",
            fact=fact,
        )

    # 3. Fact exists with ABSENT state
    if fact.state == FactState.ABSENT:
        if op == "NOT_EXISTS":
            return EvaluationResult(
                verdict=FindingStatus.PASS,
                actual=None,
                expected=expected,
                reason=f"Fact '{field_id}' is marked ABSENT",
                fact=fact,
            )
        if op == "EXISTS":
            return EvaluationResult(
                verdict=FindingStatus.FAIL,
                actual=None,
                expected=expected,
                reason=f"Fact '{field_id}' is marked ABSENT but rule requires EXISTS",
                fact=fact,
            )

        if rule.on_absent == "PASS_DEFAULT":
            return EvaluationResult(
                verdict=FindingStatus.PASS,
                actual=fact.value,
                expected=expected,
                reason=f"Fact '{field_id}' is absent; passing based on safe default",
                fact=fact,
            )
        if rule.on_absent == "FAIL":
            return EvaluationResult(
                verdict=FindingStatus.FAIL,
                actual=fact.value,
                expected=expected,
                reason=f"Fact '{field_id}' is absent; rule requires configuration",
                fact=fact,
            )
        if rule.on_absent == "NOT_APPLICABLE":
            return EvaluationResult(
                verdict=FindingStatus.NOT_APPLICABLE,
                actual=fact.value,
                expected=expected,
                reason=f"Fact '{field_id}' is absent; control not applicable",
                fact=fact,
            )

        return EvaluationResult(
            verdict=FindingStatus.UNKNOWN,
            actual=fact.value,
            expected=expected,
            reason=f"Fact '{field_id}' state is ABSENT",
            fact=fact,
        )

    # 4. Fact exists with UNKNOWN state
    if fact.state == FactState.UNKNOWN:
        return EvaluationResult(
            verdict=FindingStatus.UNKNOWN,
            actual=fact.value,
            expected=expected,
            reason=f"Fact '{field_id}' state is UNKNOWN",
            fact=fact,
        )

    # 5. Fact is PRESENT: evaluate operator on typed value
    actual_value = fact.value
    passed, err = evaluate_operator(op, actual_value, expected)

    if err:
        return EvaluationResult(
            verdict=FindingStatus.FAIL,
            actual=actual_value,
            expected=expected,
            reason=f"Evaluation error on '{field_id}': {err}",
            fact=fact,
        )

    verdict = FindingStatus.PASS if passed else FindingStatus.FAIL
    reason = (
        f"Fact '{field_id}' ({actual_value!r}) satisfies {op} {expected!r}"
        if passed
        else f"Fact '{field_id}' ({actual_value!r}) violates {op} {expected!r}"
    )

    return EvaluationResult(
        verdict=verdict,
        actual=actual_value,
        expected=expected,
        reason=reason,
        fact=fact,
    )


def evaluate_condition(
    cond: Condition,
    rule: Rule,
    facts: dict[str, Fact],
) -> EvaluationResult:
    """Evaluate leaf or compound Condition using Kleene tri-state logic."""
    # 1. Compound ALL (Logical AND)
    if cond.all:
        sub_results = [evaluate_condition(c, rule, facts) for c in cond.all]
        if any(r.verdict == FindingStatus.FAIL for r in sub_results):
            failing = next(r for r in sub_results if r.verdict == FindingStatus.FAIL)
            return EvaluationResult(
                verdict=FindingStatus.FAIL,
                actual=failing.actual,
                expected=failing.expected,
                reason=f"Compound AND failed: {failing.reason}",
                fact=failing.fact,
            )
        if any(r.verdict == FindingStatus.UNKNOWN for r in sub_results):
            unknown = next(r for r in sub_results if r.verdict == FindingStatus.UNKNOWN)
            return EvaluationResult(
                verdict=FindingStatus.UNKNOWN,
                actual=unknown.actual,
                expected=unknown.expected,
                reason=f"Compound AND unresolved: {unknown.reason}",
                fact=unknown.fact,
            )
        if all(r.verdict == FindingStatus.NOT_APPLICABLE for r in sub_results):
            return EvaluationResult(
                verdict=FindingStatus.NOT_APPLICABLE,
                reason="All compound sub-conditions are not applicable",
            )
        return EvaluationResult(
            verdict=FindingStatus.PASS,
            reason="All compound AND sub-conditions passed",
            fact=sub_results[0].fact if sub_results else None,
        )

    # 2. Compound ANY (Logical OR)
    if cond.any:
        sub_results = [evaluate_condition(c, rule, facts) for c in cond.any]
        if any(r.verdict == FindingStatus.PASS for r in sub_results):
            passing = next(r for r in sub_results if r.verdict == FindingStatus.PASS)
            return EvaluationResult(
                verdict=FindingStatus.PASS,
                actual=passing.actual,
                expected=passing.expected,
                reason=f"Compound OR passed: {passing.reason}",
                fact=passing.fact,
            )
        if all(r.verdict == FindingStatus.FAIL for r in sub_results):
            return EvaluationResult(
                verdict=FindingStatus.FAIL,
                reason="All compound OR sub-conditions failed",
                fact=sub_results[0].fact if sub_results else None,
            )
        if all(r.verdict == FindingStatus.NOT_APPLICABLE for r in sub_results):
            return EvaluationResult(
                verdict=FindingStatus.NOT_APPLICABLE,
                reason="All compound sub-conditions are not applicable",
            )
        return EvaluationResult(
            verdict=FindingStatus.UNKNOWN,
            reason="Compound OR condition contains unresolved sub-conditions",
        )

    # 3. Compound NOT
    if cond.not_:
        sub_res = evaluate_condition(cond.not_, rule, facts)
        if sub_res.verdict == FindingStatus.PASS:
            return EvaluationResult(
                verdict=FindingStatus.FAIL,
                actual=sub_res.actual,
                expected=sub_res.expected,
                reason=f"NOT condition inverted PASS to FAIL: {sub_res.reason}",
                fact=sub_res.fact,
            )
        if sub_res.verdict == FindingStatus.FAIL:
            return EvaluationResult(
                verdict=FindingStatus.PASS,
                actual=sub_res.actual,
                expected=sub_res.expected,
                reason=f"NOT condition inverted FAIL to PASS: {sub_res.reason}",
                fact=sub_res.fact,
            )
        return sub_res

    # 4. Leaf Condition
    return evaluate_leaf_condition(cond, rule, facts)
