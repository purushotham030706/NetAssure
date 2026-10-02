from fastapi.testclient import TestClient
from app.main import app
import sys

client = TestClient(app)

res = client.get("/configs")
if res.status_code == 200 and len(res.json()) > 0:
    conf = res.json()[0]
    c_res = client.get(f"/configs/{conf['id']}")
    audit_runs = c_res.json().get('audit_runs', [])
    if audit_runs:
        ar_id = audit_runs[0]['id']
        pdf_res = client.get(f"/audits/{ar_id}/report.pdf")
        if pdf_res.status_code == 200:
            with open('test_report.pdf', 'wb') as f:
                f.write(pdf_res.content)
            print(f'PDF generated successfully: {len(pdf_res.content)} bytes')
        else:
            print(f'PDF GET failed: {pdf_res.status_code} {pdf_res.text}')
    else:
        print('No audit runs for config')
else:
    print('Failed to get configs or no configs exist.')
