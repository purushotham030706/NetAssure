import re

with open('frontend/src/components/ConfigurationsView.tsx', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('hostname: string\n  filename: string', 'hostname: string\n  platform?: string\n  version?: string\n  model?: string\n  filename: string')

meta_rows = '''                <MetadataRow label="DEVICE ID" value={selectedDetail.device_id} copyable />
                <MetadataRow label="HOSTNAME" value={selectedDetail.hostname} />
                <MetadataRow label="PLATFORM" value={selectedDetail.platform || "unknown"} />
                <MetadataRow label="OS VERSION" value={selectedDetail.version || "Not available"} />
                <MetadataRow label="MODEL" value={selectedDetail.model || "Not available"} />'''

text = text.replace('                <MetadataRow label="DEVICE ID" value={selectedDetail.device_id} copyable />\n                <MetadataRow label="HOSTNAME" value={selectedDetail.hostname} />', meta_rows)

with open('frontend/src/components/ConfigurationsView.tsx', 'w', encoding='utf-8') as f:
    f.write(text)
