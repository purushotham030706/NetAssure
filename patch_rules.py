import yaml

with open('backend/app/compliance/rules.yaml', 'r') as f:
    rules_data = yaml.safe_load(f)

for rule in rules_data['rules']:
    iso_control = None
    iso_title = None
    
    if "telnet" in rule['id'].lower() or "http" in rule['id'].lower() or "ssh" in rule['id'].lower():
        iso_control = "A.8.21"
        iso_title = "Security of network services"
    elif "log" in rule['id'].lower():
        iso_control = "A.8.15"
        iso_title = "Logging"
    elif "ntp" in rule['id'].lower():
        iso_control = "A.8.17"
        iso_title = "Clock synchronization"
    elif "password" in rule['id'].lower() or "aaa" in rule['id'].lower() or "lockout" in rule['id'].lower():
        iso_control = "A.5.17"
        iso_title = "Authentication information"
    elif "snmp" in rule['id'].lower():
        iso_control = "A.8.20"
        iso_title = "Networks security"
        
    if iso_control:
        rule['framework_references'].append({
            "framework": "ISO_27001",
            "control_id": iso_control,
            "title": iso_title,
            "rationale": "Verified mapping for " + iso_title
        })

with open('backend/app/compliance/rules.yaml', 'w') as f:
    yaml.dump(rules_data, f, sort_keys=False, default_flow_style=False)
