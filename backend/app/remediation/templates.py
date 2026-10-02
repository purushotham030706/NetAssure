from typing import Any, Dict

# Map rule_id -> vendor -> template logic
REMEDIATION_TEMPLATES: Dict[str, Dict[str, Dict[str, Any]]] = {
    "NET-MGMT-001": {
        "cisco_iosxe": {
            "action_type": "remove",
            "commands": ["line vty 0 15", "transport input ssh"],
            "prerequisites": ["SSH must be enabled before restricting transport"],
            "warnings": ["MANUAL REVIEW REQUIRED: Applying this may lock you out if SSH is not fully configured.", "Take a backup before applying."]
        },
        "juniper_junos": {
            "action_type": "remove",
            "commands": ["delete system services telnet"],
            "prerequisites": ["Ensure system services ssh is enabled"],
            "warnings": ["MANUAL REVIEW REQUIRED: Validate SSH connectivity before committing."]
        },
        "fortinet_fortios": {
            "action_type": "modify",
            "commands": ["config system interface", "edit <interface>", "set allowaccess <remove-telnet>"],
            "prerequisites": ["Must be applied to all applicable interfaces"],
            "warnings": ["MANUAL REVIEW REQUIRED: Interface configs vary. Validate access."]
        }
    },
    "NET-MGMT-002": {
        "cisco_iosxe": {
            "action_type": "add",
            "commands": ["ip ssh version 2"],
            "prerequisites": [],
            "warnings": ["MANUAL REVIEW REQUIRED: Disconnects v1 clients."]
        },
        "juniper_junos": {
            "action_type": "add",
            "commands": ["set system services ssh protocol-version v2"],
            "prerequisites": [],
            "warnings": ["MANUAL REVIEW REQUIRED: Validate client compatibility."]
        }
    },
    "NET-MGMT-003": {
        "cisco_iosxe": {
            "action_type": "remove",
            "commands": ["no ip http server"],
            "prerequisites": [],
            "warnings": ["MANUAL REVIEW REQUIRED: May break some legacy automation tools."]
        }
    },
    "NET-AUTH-001": {
        "cisco_iosxe": {
            "action_type": "add",
            "commands": ["aaa new-model"],
            "prerequisites": ["Ensure local fallback accounts are configured"],
            "warnings": ["MANUAL REVIEW REQUIRED: You WILL be locked out if AAA is misconfigured. Ensure local accounts exist."]
        }
    }
}

def get_remediation_template(rule_id: str, vendor: str, description: str) -> Dict[str, Any]:
    """Retrieve deterministic remediation instructions, falling back to manual."""
    rule_map = REMEDIATION_TEMPLATES.get(rule_id, {})
    
    # Try specific vendor, or 'default' if it existed, otherwise fallback
    if vendor in rule_map:
        template = rule_map[vendor]
        return {
            "vendor": vendor,
            "action_type": template["action_type"],
            "commands": template["commands"],
            "prerequisites": template.get("prerequisites", []),
            "warnings": template.get("warnings", []) + ["ALWAYS verify commands against your specific firmware version."],
            "description": description
        }
        
    return {
        "vendor": vendor,
        "action_type": "manual",
        "commands": [],
        "prerequisites": [],
        "warnings": ["MANUAL REVIEW REQUIRED: No automated commands available. Apply manually.", "Backup device before making changes."],
        "description": description
    }
