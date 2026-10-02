with open('backend/app/services/ingestion.py', 'r', encoding='utf-8') as f:
    text = f.read()

metadata_fn = '''
    def extract_metadata(self, text: str, vendor: str) -> tuple[str | None, str | None, str | None]:
        """Extract OS version, model, and serial if available."""
        import re
        os_ver = None
        model = None
        serial = None
        
        if vendor == "cisco":
            v_match = re.search(r'^\\s*version\\s+([A-Za-z0-9_.-]+)', text, re.MULTILINE | re.IGNORECASE)
            if v_match:
                os_ver = v_match.group(1)
            m_match = re.search(r'^\\s*!\\s*Chassis type:\\s*([A-Za-z0-9_.-]+)', text, re.MULTILINE | re.IGNORECASE)
            if m_match:
                model = m_match.group(1)
                
        elif vendor == "fortinet":
            v_match = re.search(r'config-version=[A-Za-z0-9_.-]+-([0-9]+\\.[0-9]+\\.[0-9]+)', text, re.IGNORECASE)
            if v_match:
                os_ver = v_match.group(1)
                
        elif vendor == "juniper":
            v_match = re.search(r'^\\s*version\\s+([A-Za-z0-9_.-]+);', text, re.MULTILINE | re.IGNORECASE)
            if v_match:
                os_ver = v_match.group(1)
                
        return os_ver, model, serial
'''

# insert method before extract_hostname
text = text.replace('def extract_hostname', metadata_fn + '\n    def extract_hostname')

text = text.replace(
'''        if not device:
            device = DeviceModel(
                id=str(uuid.uuid4()),
                hostname=hostname,
                vendor=detected_vendor,
                device_type=device_type,
            )
            self.db.add(device)''',
'''        os_ver, model, serial = self.extract_metadata(redacted_text, detected_vendor)
        if not device:
            device = DeviceModel(
                id=str(uuid.uuid4()),
                hostname=hostname,
                vendor=detected_vendor,
                device_type=device_type,
                version=os_ver,
                model=model,
            )
            self.db.add(device)
        else:
            if os_ver: device.version = os_ver
            if model: device.model = model'''
)

with open('backend/app/services/ingestion.py', 'w', encoding='utf-8') as f:
    f.write(text)
