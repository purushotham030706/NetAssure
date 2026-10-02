# NetAssure — AI-Driven Multi-Vendor Network Security Compliance Auditor

**Smart India Hackathon (SIH) 2026 — Problem Statement 26155**  
**Organization:** National Technical Research Organisation (NTRO)  
**Theme:** Blockchain & Cybersecurity / Software  
**Current Status:** Phase 2 — Secure Configuration Ingestion Complete

---

## 1. Executive Overview

**NetAssure** is an offline-capable, multi-vendor network security compliance auditor. It ingests raw device configuration files (Cisco, Fortinet, Juniper, etc.), transforms syntactic statements into **canonical, vendor-neutral security facts** with line-level evidence preservation, and evaluates compliance deterministically against standard frameworks (NIST SP 800-53, DISA STIGs, CIS Benchmarks, ISO/IEC 27001).

### Core Architectural Principles
1. **Deterministic Rule Engine:** Compliance verdicts (`PASS`, `FAIL`, `UNKNOWN`, `NOT_APPLICABLE`) are computed purely by deterministic rules. AI never directly decides PASS or FAIL.
2. **Tri-State & Coverage-Aware:** Unknown or unmapped syntax evaluates honestly to `UNKNOWN` with explicit coverage metrics, rather than silently defaulting to `PASS`.
3. **Vendors as Data:** Vendor syntax mappings are declarative YAML packs, keeping the engine core modular and vendor-agnostic.
4. **AI Behind Human Gate:** AI is reserved strictly for proposing semantic mappings for unrecognized commands; no AI suggestion affects audits until explicitly approved by an administrator.
5. **Zero Execution & In-Memory Redaction:** Configurations are treated as inert text. Commands are never executed. Raw secrets are redacted in-memory prior to persistent storage or processing; original credentials are NEVER written to disk or the database.

---

## 2. Implemented Phases

### Phase 1: Project Foundation (Completed)
- [x] Monorepo Directory Structure (`backend`, `frontend`, `sample_configs`, `tests`, `docs`, `scripts`, `data`).
- [x] FastAPI Backend with operational `GET /health` endpoint.
- [x] Canonical Pydantic v2 Models: `Statement`, `Fact`, `Evidence`, `Unrecognised`, `SecurityState`, `Rule`, `Condition`, `Finding`.
- [x] `IndentCliParser`: Deterministic hierarchical Cisco IOS/IOS-XE parser preserving line numbers and context paths.
- [x] Synthetic Cisco Test Configuration: `sample_configs/cisco/cisco_ios_xe_partial.cfg`.
- [x] Frontend Application Shell (Vite + React 19 + TypeScript + Tailwind).

### Phase 2: Secure Configuration Ingestion (Completed)
- [x] **Ingestion Endpoints:** `POST /configs`, `GET /configs`, `GET /configs/{id}`, and `GET /audits/{id}`.
- [x] **Flexible Input:** Supports both multipart file upload (`.txt`, `.cfg`, `.conf`, `.log`, `.set`) and direct text paste.
- [x] **Secure File Validation:**
  - Strict 2 MB maximum upload cap (`413 Content Too Large`).
  - Text-only validation with UTF-8 verification.
  - Binary file and NUL-byte (`\x00`) rejection.
  - Filename sanitization against path traversal attacks (UUID-based disk persistence).
  - Empty and whitespace-only configuration rejection.
- [x] **In-Memory Secret Redaction (`app/core/redaction.py`):**
  - Structural redaction for Cisco Type-5 (MD5), Type-7 (Vigenère), Type-8/9 (PBKDF2/Scrypt), and plaintext passwords.
  - SNMP v1/v2c community string redaction (preserving RO/RW access modifiers).
  - IPsec ISAKMP pre-shared keys (PSK), AAA server keys, and routing authentication keys.
  - Zero raw secret persistence guarantee (verified by automated tests).
- [x] **Cryptographic SHA-256 Hashing:** Computed on original input for identification and deduplication.
- [x] **Deterministic Vendor Detection (`app/detection/`):** Signature fingerprinting identifying Cisco IOS/IOS-XE devices with honest `UNKNOWN` fallback.
- [x] **SQLite Relational Persistence (`app/models/orm.py`):** `DeviceModel`, `ConfigurationModel`, and `AuditRunModel`.
- [x] **Frontend Ingestion UI:** Interactive `/upload` interface with drag-and-drop, direct paste, copyable IDs, and real-time backend health monitor.
- [x] **Comprehensive Test Suite:** 41 passed pytest tests (including all 17 Phase 1 regression tests).

### What Has NOT Been Implemented Yet (Deferred to Later Phases)
- Fortinet (`fortios_block`) and Juniper (`junos_set`) syntax parsers (Phase 3).
- Vendor mapping packs and normalization engine (`Statement[]` -> `Fact[]`) (Phase 4).
- Deterministic compliance rule execution engine (~24 security rules) (Phase 5).
- Risk scoring algorithms and remediation command generation (Phase 5).
- AI suggestion providers (Heuristic, Embeddings, Ollama) and training review loop (Phase 6).
- Full audit findings drawer and fleet analytics (Phase 7).
- PDF report generation and hash-chained audit ledger (Phase 8).

---

## 3. Technology Stack

- **Backend:** Python 3.11+ / 3.14, FastAPI, Pydantic v2, SQLAlchemy 2, SQLite, PyYAML, pytest
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS
- **Testing:** pytest (41 automated unit, security, and golden fixture tests)

---

## 4. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check endpoint returning backend status |
| `POST` | `/configs` | Ingest configuration via multipart file or JSON text paste |
| `GET` | `/configs` | List all ingested configurations with sanitized metadata |
| `GET` | `/configs/{id}` | Retrieve configuration details and redacted text (never unredacted) |
| `GET` | `/audits/{id}` | Retrieve initialized audit run status |

---

## 5. Developer Guide & How to Run

### Running Tests
```powershell
# From workspace root
.\venv\Scripts\pytest.exe -v
```

### Running Backend
```powershell
cd backend
..\venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
- Interactive API Docs: `http://127.0.0.1:8000/docs`
- Health Endpoint: `http://127.0.0.1:8000/health`

### Running Frontend
```powershell
cd frontend
npm run dev
```
Open `http://localhost:5173`. Use the **Ingestion / Upload** tab to upload or paste configurations.

### Building Frontend
```powershell
cd frontend
npm run build
```

---

## 6. Next Recommended Phase

**Phase 3: Multi-Vendor Parsers & Detection Packs**
- Fortinet FortiOS block parser (`fortios_block.py` with `config/edit/set/next/end`).
- Juniper Junos set parser (`junos_set.py` with `set system ...`).
- Declarative vendor detection pack signatures for Fortinet and Juniper.
