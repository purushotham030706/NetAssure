import io
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.models.orm import AuditRunModel
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import json
from app.compliance.service import run_compliance_audit

router = APIRouter(prefix="", tags=["Reports"])

@router.get("/audits/{audit_run_id}/report.pdf", response_class=Response)
def generate_audit_report_pdf(audit_run_id: str, db: Session = Depends(get_db)):
    """Generate a PDF report for an audit run."""
    audit_run = db.query(AuditRunModel).filter(AuditRunModel.id == audit_run_id).first()
    if not audit_run:
        raise HTTPException(status_code=404, detail="Audit run not found")
        
    config = audit_run.configuration
    if not config:
        raise HTTPException(status_code=400, detail="Configuration missing")
        
    device = config.device

    # Evaluate compliance on the fly
    report_data = run_compliance_audit(audit_run, db)
    findings = [f.model_dump() for f in report_data.findings]

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    # 1. Header
    elements.append(Paragraph("NetAssure Security Compliance Report", styles['Title']))
    elements.append(Spacer(1, 12))

    # 2. Device Identification
    elements.append(Paragraph("Device Identification", styles['Heading2']))
    dev_data = [
        ["Hostname", device.hostname if device else "Not available"],
        ["Vendor", device.vendor if device else config.vendor],
        ["Platform", device.device_type if device else "Not available"],
        ["OS Version", device.version if device and device.version else "Not available in configuration"],
        ["Model", device.model if device and device.model else "Not available in configuration"],
        ["Serial Number", "Not available in configuration"], # We don't extract serial reliably yet
        ["Configuration ID", config.id],
        ["SHA-256", config.sha256]
    ]
    t_dev = Table(dev_data, colWidths=[150, 300])
    t_dev.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(t_dev)
    elements.append(Spacer(1, 20))

    # 3. Audit Metadata
    elements.append(Paragraph("Audit Summary", styles['Heading2']))
    meta_data = [
        ["Audit ID", audit_run.id],
        ["Timestamp", str(audit_run.created_at)],
        ["Overall Score", f"{report_data.compliance_score}%"],
        ["Total Rules Evaluated", str(len(findings))],
        ["Pass", str(report_data.pass_count)],
        ["Fail", str(report_data.fail_count)],
        ["Unknown", str(report_data.unknown_count)],
    ]
    t_meta = Table(meta_data, colWidths=[150, 300])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(t_meta)
    elements.append(Spacer(1, 20))

    # 4. Findings
    elements.append(Paragraph("Findings Details", styles['Heading2']))
    for f in findings:
        verdict = f.get('verdict', 'UNKNOWN')
        color = colors.green if verdict == 'PASS' else (colors.red if verdict == 'FAIL' else colors.orange)
        
        # We construct a table per finding
        f_data = [
            ["Rule ID", f.get('rule_id', '')],
            ["Title", f.get('title', '')],
            ["Severity", f.get('severity', '')],
            ["Verdict", Paragraph(f"<font color='{color}'><b>{verdict}</b></font>")],
        ]
        
        # Remediation
        rem = f.get('remediation')
        if isinstance(rem, dict):
            cli = rem.get('cli', 'MANUAL REVIEW (No deterministic CLI available)')
        elif isinstance(rem, str):
            cli = rem
        else:
            cli = 'MANUAL REVIEW (No deterministic CLI available)'
            
        f_data.append(["Remediation", Paragraph(str(cli), styles['Normal'])])
        
        t_f = Table(f_data, colWidths=[100, 350])
        t_f.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(t_f)
        elements.append(Spacer(1, 12))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return Response(content=pdf_bytes, media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename=netassure_report_{audit_run.id}.pdf"
    })
