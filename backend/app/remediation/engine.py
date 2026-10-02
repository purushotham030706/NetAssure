from typing import List
from app.models.finding import Finding, FindingStatus
from app.remediation.schemas import Remediation
from app.remediation.templates import get_remediation_template

class RemediationEngine:
    """Generates deterministic remediation plans for failed compliance findings."""

    @classmethod
    def generate_remediation(cls, finding: Finding) -> List[Remediation]:
        """Generate remediation objects for a given finding."""
        if finding.verdict != FindingStatus.FAIL:
            return []
            
        vendor = finding.vendor or "unknown"
        description = finding.remediation if isinstance(finding.remediation, str) else finding.description or ""
        
        template_data = get_remediation_template(finding.rule_id, vendor, description)
        
        remediation = Remediation(
            vendor=template_data["vendor"],
            action_type=template_data["action_type"],
            commands=template_data["commands"],
            prerequisites=template_data["prerequisites"],
            warnings=template_data["warnings"],
            description=template_data["description"]
        )
        return [remediation]
