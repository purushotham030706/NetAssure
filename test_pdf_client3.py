from fastapi.testclient import TestClient
from app.main import app
import sys

client = TestClient(app)

res = client.post('/configs', json={'text': 'hostname Core-Router\nno ip http server\n'})
config_id = res.json()['configuration_id']
client.post(f'/configs/{config_id}/facts')
conf_detail = client.get(f'/configs/{config_id}').json()
audit_run_id = conf_detail['audit_runs'][0]['id']
audit_res = client.post(f'/audits/{audit_run_id}/evaluate')
pdf_res = client.get(f'/audits/{audit_run_id}/report.pdf')
if pdf_res.status_code == 200:
    with open('test_report.pdf', 'wb') as f:
        f.write(pdf_res.content)
    print('PDF generated:', len(pdf_res.content), 'bytes')
else:
    print('Failed', pdf_res.status_code, pdf_res.text)
