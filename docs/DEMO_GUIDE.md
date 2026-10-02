# NetAssure Demo Guide

This document outlines the commands and steps to successfully demonstrate NetAssure to the SIH judges.

## Prerequisites
- Node.js (v18+)
- Python (3.10+)
- Local SQLite (included with Python)

## Installation & Setup

1. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   # Windows
   .\venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   ```

## Starting the Application

1. **Start Backend**
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Start Frontend**
   ```bash
   cd frontend
   npm run dev
   ```
   (Alternatively, `npm run build` and serve from `dist/` for production speeds).

## Managing Demo Data

To ensure a pristine demonstration state without exposing real credentials, use the Demo Seed script. This will truncate synthetic audit databases and generate synthetic, judge-ready configurations, but **safely preserves** user-approved learned packs by default.

**Safe Demo Reset / Seed Command:**
```bash
python scripts/seed_demo.py
```

**Destructive Full Demo Reset:**
*(Use ONLY if you want to wipe all human-approved mapping packs)*
```bash
python scripts/seed_demo.py --reset-learned-demo-data
```

This generates three synthetic configurations in `sample_configs/demo/`:
- `cisco_demo.cfg`
- `fortigate_demo.conf`
- `juniper_demo.conf`

## Judge Demo Walkthrough Outline

1. **Ingestion & Parsing**: Upload `cisco_demo.cfg`. Show immediate Vendor Detection, Parser activation, and Secret Redaction.
2. **Audit Results**: Show the PASS/FAIL summary in the dashboard.
3. **Evidence Inspector**: Click a `FAIL` finding. Walk through the 4-step chain: Raw Line ➔ Canonical Fact ➔ Rule ➔ Finding.
4. **Remediation**: Show deterministic CLI remediation (Dry-run only).
5. **Phase 6 Unknown Syntax Gate**: Navigate to the Learning Queue. Show the unmapped `aaa new-model` statement. Approve the heuristic suggestion. Re-run the audit to show improved coverage.
6. **Multi-Vendor Consistency**: Upload `fortigate_demo.conf`. Show that despite radically different syntax, the same Canonical Rules apply.

## Offline Capabilities
NetAssure operates 100% offline. Disconnect from Wi-Fi during the demo to prove that no cloud APIs or external LLMs are being used for the core deterministic compliance engine.
