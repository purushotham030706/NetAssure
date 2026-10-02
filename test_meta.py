import re

def extract_metadata(text: str, vendor: str):
    """Extract OS version, model, and serial if available."""
    os_ver = None
    model = None
    serial = None
    
    if vendor == "cisco":
        # Cisco version: version 15.2 or version 16.12
        v_match = re.search(r'^\s*version\s+([A-Za-z0-9_.-]+)', text, re.MULTILINE | re.IGNORECASE)
        if v_match:
            os_ver = v_match.group(1)
        # Model might be in comments like ! Chassis type: C3900
        m_match = re.search(r'^\s*!\s*Chassis type:\s*([A-Za-z0-9_.-]+)', text, re.MULTILINE | re.IGNORECASE)
        if m_match:
            model = m_match.group(1)
            
    elif vendor == "fortinet":
        # # config-version=FG100D-5.6.3-FW-build1547-171213
        v_match = re.search(r'config-version=[A-Za-z0-9_.-]+-([0-9]+\.[0-9]+\.[0-9]+)', text, re.IGNORECASE)
        if v_match:
            os_ver = v_match.group(1)
            
    elif vendor == "juniper":
        # version 18.2R1.9;
        v_match = re.search(r'^\s*version\s+([A-Za-z0-9_.-]+);', text, re.MULTILINE | re.IGNORECASE)
        if v_match:
            os_ver = v_match.group(1)
            
    return os_ver, model, serial
