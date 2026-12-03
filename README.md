# NetAssure — AI-Driven Multi-Vendor Network Security Compliance Auditor

**Smart India Hackathon (SIH) 2026 — Problem Statement 26155**  
**Organization:** National Technical Research Organisation (NTRO)  
**Theme:** Blockchain & Cybersecurity / Software  
**Current Status:** Phase 9 — Local RAG + Human-in-the-Loop Learning Complete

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

### Current Implementation Scope & Limitations
- The implemented parser scope is Cisco IOS/IOS-XE, FortiOS, and Junos, plus a generic fallback; the SIH-listed vendor ecosystem is broader than current parser coverage.
- Complex data-plane areas such as every possible ACL, BGP, IPsec, cloud-native, and specialized-network syntax are not comprehensively modeled.
- Framework coverage depends on verified mappings actually present in the project; do not interpret references as certification.
- Device serial/hardware information may be unavailable when it is not present in the supplied configuration snapshot.
- Learned packs are local filesystem artifacts rather than a distributed multi-instance learning service.
- NetAssure audits configuration snapshots; it is not a live network monitoring platform.

---

## 3. Technology Stack

- **Backend:** Python 3.11+ / 3.14, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2, SQLite, PyYAML, ReportLab
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, shadcn/ui, TanStack Query, React Router, Recharts, Tabler Icons
- **Network analysis:** Cisco IOS/IOS-XE, FortiOS, Junos parsers, parser registry, canonical vendor-neutral security facts
- **Compliance:** Deterministic YAML rule engine with PASS / FAIL / UNKNOWN / NOT_APPLICABLE verdicts
- **AI/RAG:** Ollama, Llama 3.2 3B, nomic-embed-text, ChromaDB, HeuristicProvider fallback, human-approved learned YAML mappings
- **Testing:** pytest — current regression suite: 107 passing

---

## 4. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Backend health |
| `POST` | `/configs` | Ingest configuration via upload or text |
| `POST` | `/configs/bulk` | Bulk configuration ingestion |
| `GET` | `/configs` | List configurations |
| `GET` | `/configs/{id}` | Configuration details |
| `GET` | `/configs/{id}/statements` | Normalized statements |
| `GET` | `/configs/{id}/facts` | Canonical security facts |
| `GET` | `/audits` | List audits |
| `POST` | `/audits/{id}/evaluate` | Run deterministic compliance evaluation |
| `GET` | `/audits/{id}/results` | Compliance results |
| `GET` | `/audits/{id}/findings/{finding_id}/evidence` | Finding evidence chain |
| `GET` | `/audits/{id}/report.pdf` | PDF compliance report |
| `GET` | `/learning/unknown` | Unknown syntax queue |
| `POST` | `/learning/unknown/{id}/propose` | Generate mapping proposal |
| `POST` | `/learning/proposals/{id}/approve` | Approve proposal |
| `POST` | `/learning/proposals/{id}/reject` | Reject proposal |
| `POST` | `/learning/proposals/{id}/edit` | Edit proposal |
| `GET` | `/learning/packs/{vendor}` | Learned mapping pack |
| `POST` | `/learning/packs/{vendor}/rollback` | Roll back learned pack |
| `GET` | `/rag/status` | RAG/Ollama status |
| `POST` | `/rag/ingest` | Index knowledge documents |
| `POST` | `/search` | Semantic RAG search |
| `GET` | `/sources` | Indexed RAG sources |

---
---|---|
| `GET` | `/health` | Health check endpoint returning backend status |
| `POST` | `/configs` | Ingest configuration via multipart file or JSON text paste |
| `GET` | `/configs` | List all ingested configurations with sanitized metadata |
| `GET` | `/configs/{id}` | Retrieve configuration details and redacted text (never unredacted) |
| `GET` | `/audits/{id}` | Retrieve initialized audit run status |

---

## 5. RAG / Local LLM Architecture

NetAssure now includes a real local Retrieval-Augmented Generation pipeline for the unknown-syntax learning workflow.

```text
Unknown configuration
        |
        v
Learning Queue
        |
        +----------------------+
        |                      |
        v                      v
HeuristicProvider       RAG Retrieval
                              |
                              v
                         ChromaDB
                              |
                              v
                    Retrieved knowledge
                              |
                              v
                       Ollama
                              |
                              v
                     Llama 3.2 3B
                              |
                              v
                  Structured proposal
                              |
                              v
                    Human approval
                              |
                              v
                    Learned YAML pack
                              |
                              v
                 Deterministic audit
```

### Local AI Stack

- **LLM runtime:** Ollama
- **LLM:** `llama3.2:3b`
- **Embedding model:** `nomic-embed-text`
- **Vector database:** ChromaDB
- **Fallback:** deterministic HeuristicProvider
- **Approval:** mandatory administrator review

RAG is used to retrieve relevant knowledge for interpreting unfamiliar configuration syntax. It does **not** determine compliance. Final PASS/FAIL/UNKNOWN/N/A results remain deterministic.

### Example Configuration

```ini
NETASSURE_OLLAMA_ENABLED=true
NETASSURE_OLLAMA_URL=http://127.0.0.1:11434
NETASSURE_OLLAMA_MODEL=llama3.2:3b
NETASSURE_OLLAMA_EMBED_MODEL=nomic-embed-text
NETASSURE_ALLOW_REMOTE_LLM=false
NETASSURE_RAG_ENABLED=true
NETASSURE_CHROMA_DB_DIR=./data/chroma
NETASSURE_KNOWLEDGE_DIR=./backend/knowledge
```

## 6. Developer Guide & How to Run

### Backend dependencies

```powershell
.\venv\Scripts\activate
cd backend
pip install -r requirements.txt
```

Phase 9 dependencies include:

```text
chromadb
pypdf
ollama
```

### Ollama models

```powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
ollama list
```

### Backend

```powershell
.\venv\Scripts\activate
cd backend
python -m uvicorn app.main:app --reload
```

- API: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`
- RAG status: `http://127.0.0.1:8000/rag/status`

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### Tests

```powershell
.\venv\Scripts\pytest.exe -v
```

Current validated result: **107 backend tests passing**.

### Frontend build

```powershell
cd frontend
npm run build
```

## 7. Security Model

- Configuration secrets are redacted before persistence and AI/RAG processing.
- SHA-256 hashes identify configurations without storing raw credentials as identifiers.
- Retrieved documents and raw configuration lines are treated as untrusted data.
- Prompt-injection defenses isolate retrieved knowledge from system instructions.
- LLM proposals are Pydantic-validated.
- LLMs cannot invent arbitrary canonical fact IDs.
- Human approval is mandatory before learned mappings become authoritative.
- NetAssure never automatically executes remediation commands against network devices.

## 8. Demo Flow

1. Upload a network configuration.
2. Detect the vendor and parse statements.
3. Inspect canonical security facts and evidence.
4. Run a deterministic compliance audit.
5. Open a finding and trace it to its source line.
6. Inspect remediation guidance.
7. Open the Unknown Syntax Learning Queue.
8. Generate a RAG-assisted proposal.
9. Inspect retrieved knowledge sources.
10. Review the local Llama 3.2 3B proposal.
11. Approve, edit, or reject the mapping.
12. Re-run the audit.
13. Generate the PDF compliance report.

## 9. Current Limitations

- Current parser coverage is Cisco IOS/IOS-XE, FortiOS, and Junos plus generic fallback; it does not cover every vendor listed in the SIH problem statement.
- Complex data-plane syntax is not comprehensively modeled.
- Framework mappings must be treated according to their verified implementation scope; NetAssure does not claim certification.
- Serial/hardware metadata may be unavailable if it is absent from the configuration snapshot.
- RAG quality depends on the legitimate knowledge documents indexed into the local store.
- Local LLM inference requires Ollama and adequate local hardware resources.
- If Ollama/RAG is unavailable, mapping suggestions fall back to the deterministic HeuristicProvider.
- Learned packs are local filesystem artifacts, not a distributed multi-instance service.
- NetAssure is a configuration-snapshot auditor, not a live network monitoring platform.

## 10. Architecture Principle

> **AI suggests. Human decides. Deterministic rules audit.**

NetAssure uses AI/RAG to help interpret unfamiliar vendor syntax while keeping compliance decisions explainable, evidence-backed, and deterministic.

## Copyright
© 2026 Purushotham M. All Rights Reserved. 
This repository is publicly visible for portfolio and evaluation purposes only. Copying, modifying, or redistributing this code without explicit permission is prohibited.
