"""Deterministic compliance rule engine for NetAssure.

Evaluates canonical SecurityState facts against declarative rules,
producing structured Finding models with full line-level evidence chains.
No AI, no probabilistic guessing, no external network dependencies.
"""

from datetime import datetime
from pathlib import Path
from typing import Any
import uuid
import yaml

from app.compliance.evaluator import evaluate_condition
from app.models.device import Coverage
from app.models.finding import Finding, FindingStatus
from app.models.rule import FrameworkReference, Rule, RuleSeverity
from app.models.state import SecurityState


class RuleRegistry:
    """Manages loading and retrieval of declarative compliance rules."""

    _rules: list[Rule] = []
    _loaded: bool = False

    @classmethod
    def load_rules(cls, rules_path: Path | str | None = None) -> list[Rule]:
        """Load rules from YAML file safely."""
        if rules_path is None:
            rules_path = Path(__file__).parent / "rules.yaml"
        else:
            rules_path = Path(rules_path)

        if not rules_path.is_file():
            raise FileNotFoundError(f"Rules definition file not found: {rules_path}")

        with open(rules_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if not isinstance(data, dict) or "rules" not in data:
            raise ValueError(f"Invalid rules YAML format in {rules_path}: missing 'rules' key")

        parsed_rules: list[Rule] = []
        for raw in data.get("rules", []):
            # Parse framework references
            raw_refs = raw.get("framework_references", [])
            structured_refs: list[FrameworkReference] = []
            flat_refs: list[str] = raw.get("framework_refs", [])

            for fr in raw_refs:
                if isinstance(fr, dict):
                    structured_refs.append(FrameworkReference(**fr))
                    flat_refs.append(f"{fr.get('framework')}:{fr.get('control_id')}")

            raw["framework_references"] = structured_refs
            raw["framework_refs"] = list(dict.fromkeys(flat_refs))  # preserve unique order

            rule = Rule(**raw)
            parsed_rules.append(rule)

        cls._rules = parsed_rules
        cls._loaded = True
        return cls._rules

    @classmethod
    def get_rules(cls) -> list[Rule]:
        """Return cached rules or load default set."""
        if not cls._loaded:
            cls.load_rules()
        return cls._rules

    @classmethod
    def reset(cls) -> None:
        """Reset cached rules (useful for testing)."""
        cls._rules = []
        cls._loaded = False


class ComplianceReport:
    """Aggregated compliance audit results."""

    def __init__(
        self,
        audit_run_id: str | None,
        configuration_id: str | None,
        device_id: str,
        hostname: str,
        vendor: str,
        total_rules: int,
        pass_count: int,
        fail_count: int,
        unknown_count: int,
        not_applicable_count: int,
        compliance_score: float,
        semantic_coverage: Coverage,
        findings: list[Finding],
        evaluated_at: datetime,
    ):
        self.audit_run_id = audit_run_id
        self.configuration_id = configuration_id
        self.device_id = device_id
        self.hostname = hostname
        self.vendor = vendor
        self.total_rules = total_rules
        self.pass_count = pass_count
        self.fail_count = fail_count
        self.unknown_count = unknown_count
        self.not_applicable_count = not_applicable_count
        self.compliance_score = compliance_score
        self.semantic_coverage = semantic_coverage
        self.findings = findings
        self.evaluated_at = evaluated_at


class ComplianceEngine:
    """Core deterministic compliance evaluation engine."""

    def __init__(self, registry: RuleRegistry | None = None):
        self.registry = registry or RuleRegistry()

    def evaluate(
        self,
        security_state: SecurityState,
        rules: list[Rule] | None = None,
        configuration_id: str | None = None,
        audit_run_id: str | None = None,
    ) -> ComplianceReport:
        """Evaluate security facts against declarative compliance rules.

        Produces findings with end-to-end evidence chains.
        """
        if rules is None:
            rules = self.registry.get_rules()

        device = security_state.device
        facts = security_state.facts
        findings: list[Finding] = []
        now = datetime.utcnow()

        for rule in rules:
            run_hash = audit_run_id[:8] if audit_run_id else "local"
            finding_id = f"fnd-{run_hash}-{rule.id.lower()}"

            # 1. Applicability checking
            if rule.applies_to:
                vendors = rule.applies_to.get("vendors", "any")
                if vendors != "any" and device.vendor not in vendors:
                    findings.append(
                        Finding(
                            id=finding_id,
                            finding_id=finding_id,
                            audit_run_id=audit_run_id,
                            rule_id=rule.id,
                            title=rule.title,
                            severity=rule.severity,
                            verdict=FindingStatus.NOT_APPLICABLE,
                            category=rule.category,
                            description=rule.description,
                            field=rule.condition.field,
                            message=f"Rule not applicable to vendor '{device.vendor}'",
                            framework_refs=rule.framework_refs,
                            framework_references=rule.framework_references,
                            configuration_id=configuration_id,
                            vendor=device.vendor,
                            created_at=now,
                        )
                    )
                    continue

            if rule.applies_if:
                pre_res = evaluate_condition(rule.applies_if, rule, facts)
                if pre_res.verdict != FindingStatus.PASS:
                    findings.append(
                        Finding(
                            id=finding_id,
                            finding_id=finding_id,
                            audit_run_id=audit_run_id,
                            rule_id=rule.id,
                            title=rule.title,
                            severity=rule.severity,
                            verdict=FindingStatus.NOT_APPLICABLE,
                            category=rule.category,
                            description=rule.description,
                            field=rule.condition.field,
                            message=f"Precondition not met: {pre_res.reason}",
                            framework_refs=rule.framework_refs,
                            framework_references=rule.framework_references,
                            configuration_id=configuration_id,
                            vendor=device.vendor,
                            created_at=now,
                        )
                    )
                    continue

            # 2. Evaluate condition
            eval_res = evaluate_condition(rule.condition, rule, facts)

            # 3. Assemble evidence chain
            evidence_lines = eval_res.fact.evidence if eval_res.fact else []
            actual_state = eval_res.fact.state.value if eval_res.fact else None

            # Remediation guidance only for FAIL rules
            remediation_text: str | None = None
            if eval_res.verdict == FindingStatus.FAIL:
                if isinstance(rule.remediation, str):
                    remediation_text = rule.remediation
                elif isinstance(rule.remediation, dict):
                    remediation_text = rule.remediation.get(
                        device.vendor, rule.remediation.get("default", "Remediate according to organizational policy.")
                    )

            finding = Finding(
                id=finding_id,
                finding_id=finding_id,
                audit_run_id=audit_run_id,
                rule_id=rule.id,
                title=rule.title,
                severity=rule.severity,
                verdict=eval_res.verdict,
                category=rule.category,
                description=rule.description,
                field=rule.condition.field,
                actual=eval_res.actual,
                expected=eval_res.expected if eval_res.expected is not None else rule.condition.value,
                actual_state=actual_state,
                evidence=evidence_lines,
                framework_refs=rule.framework_refs,
                framework_references=rule.framework_references,
                message=eval_res.reason,
                remediation=remediation_text,
                configuration_id=configuration_id,
                vendor=device.vendor,
                created_at=now,
            )
            findings.append(finding)

        # 4. Compute coverage-aware metrics
        pass_count = sum(1 for f in findings if f.verdict == FindingStatus.PASS)
        fail_count = sum(1 for f in findings if f.verdict == FindingStatus.FAIL)
        unknown_count = sum(1 for f in findings if f.verdict == FindingStatus.UNKNOWN)
        not_applicable_count = sum(1 for f in findings if f.verdict == FindingStatus.NOT_APPLICABLE)
        total_rules = len(findings)

        applicable_count = pass_count + fail_count
        compliance_score = (
            round((pass_count / applicable_count) * 100.0, 1) if applicable_count > 0 else 0.0
        )

        return ComplianceReport(
            audit_run_id=audit_run_id,
            configuration_id=configuration_id,
            device_id=device.device_id,
            hostname=device.hostname,
            vendor=device.vendor,
            total_rules=total_rules,
            pass_count=pass_count,
            fail_count=fail_count,
            unknown_count=unknown_count,
            not_applicable_count=not_applicable_count,
            compliance_score=compliance_score,
            semantic_coverage=security_state.coverage,
            findings=findings,
            evaluated_at=now,
        )
