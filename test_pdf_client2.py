from fastapi.testclient import TestClient
from app.main import app
import sys

client = TestClient(app)

res = client.post("/configs", json={"text": "hostname Core-Router\nno ip http server\n"})
config_id = res.json()['configuration_id']
client.post(f"/configs/{config_id}/facts")
audit_res = client.post(f"/audits/{config_id}/evaluate")
ar_id = audit_res.json()['id']
pdf_res = client.get(f"/audits/{ar_id}/report.pdf")
if pdf_res.status_code == 200:
    with open('test_report.pdf', 'wb') as f:
        f.write(pdf_res.content)
    print(f'PDF generated successfully: {len(pdf_res.content)} bytes')
else:
    print(f'PDF GET failed: {pdf_res.status_code} {pdf_res.text}')
