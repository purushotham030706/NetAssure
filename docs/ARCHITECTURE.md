# NetAssure Architecture
*(SIH 2026 Problem Statement 26155)*

## Overview
NetAssure is an AI-Driven Multi-Vendor Network Security Compliance Auditor. It processes raw configurations from disparate network vendors, standardizes them into canonical security facts, and evaluates them deterministically against industry-standard frameworks (NIST, CIS, DISA STIG). 

## Component Pipeline
The system operates through a strictly deterministic pipeline to ensure audit integrity:

1. **Secure Ingestion (`app/ingestion/`)**: Accepts configurations via multipart upload or text paste. Enforces 2MB size limit, rejects binary/NUL bytes, computes SHA-256 fingerprints, and performs immediate in-memory secret redaction before data hits the filesystem or database.
2. **Vendor Detection & Parsing (`app/parsers/`)**: Detects vendor syntax (Cisco IOS-XE, FortiOS, Junos) and transforms raw text blocks into flat `Statement` objects, preserving 1-indexed line numbers and context hierarchy for evidence tracking.
3. **Canonical Normalization (`app/compliance/mapping_engine.py`)**: Uses declarative YAML packs (`app/packs/`) to map vendor-specific statements into `Fact` objects with a vendor-neutral vocabulary (e.g., `management.ssh.enabled`).
4. **Deterministic Compliance (`app/compliance/engine.py`)**: Evaluates `Fact` objects against strict conditions defined in `rules.yaml`. Does not rely on probabilistic LLMs for compliance evaluation. Assigns `PASS`, `FAIL`, `UNKNOWN`, or `NOT_APPLICABLE` verdicts.
5. **Evidence Chain (`app/api/audits.py`)**: Re-maps parser statements and rules to exact line numbers dynamically, exposing the full provenance of a finding without duplicating massive database rows.
6. **Remediation Engine (`app/remediation/`)**: Generates deterministic, vendor-specific CLI commands to remediate failures. Flags complex combinations for "MANUAL REVIEW".

## Phase 6: Unknown Syntax Learning Loop
To handle novel firmware commands not present in standard packs:
1. Unmapped statements are flagged during parsing.
2. The `HeuristicProvider` (or optional offline Ollama Engine) generates a candidate `MappingProposal`.
3. An Administrator reviews, edits, and **Approves** the proposal via the Human-in-the-Loop UI.
4. The system deterministically appends the rule to a versioned `learned_pack.yaml`.
5. Subsequent audits use the learned rule, preserving `origin: learned` provenance for full transparency.

## Offline First Design
NetAssure requires zero external cloud dependencies.
- **Database**: SQLite.
- **Frontend**: React/Vite standard SPA.
- **Backend**: FastAPI.
- **AI**: Local deterministic heuristics + Optional local Ollama.

## Phase 9: Local RAG (Retrieval-Augmented Generation) Pipeline
To augment the AI mapping proposals for unknown syntax, NetAssure integrates a local RAG pipeline:
1. **Document Ingestion (`app/rag/ingest.py`)**: Admins place vendor configuration PDFs, text, or markdown files into `backend/knowledge/`.
2. **Embedding & Storage (`app/rag/client.py`)**: The system chunks documents, hashes them for deduplication, and stores semantic embeddings in a local `ChromaDB` using the configured local `Ollama` embedding model (e.g., `nomic-embed-text`).
3. **Contextual Retrieval (`app/rag/retrieve.py`)**: During the Human-in-the-Loop review of an unknown statement, the `OllamaProvider` searches ChromaDB for semantically similar vendor documentation.
4. **Prompt Injection & Formatting**: The retrieved excerpts are strictly isolated via `<RETRIEVED_KNOWLEDGE>` tags inside the LLM prompt. The LLM utilizes this trusted reference to generate a precise `MappingProposal`.
5. **Transparency**: The original excerpt and source metadata are appended to the proposal's explanation, ensuring the administrator can verify the LLM's conclusion against the official vendor guide before clicking Approve.
6. **Air-gapped & Degradable**: If Ollama or ChromaDB is offline, the system degrades seamlessly to the `HeuristicProvider`.
