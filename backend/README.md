# NetAssure Backend

This directory contains the Python backend for the NetAssure Multi-Vendor Network Security Compliance Auditor.

## Architecture

The backend is built using **FastAPI** and uses **SQLite** + **SQLAlchemy** for persistence. It operates fully offline without any external cloud dependencies.

### Key Components

- **`app/api/`**: FastAPI REST routes grouped by domain (audits, configs, learning, reports, rules, rag).
- **`app/ai/`**: AI Suggestion Providers. Contains the `HeuristicProvider` (deterministic regex fallback) and `OllamaProvider` (local LLM integration) for mapping unknown syntax.
- **`app/compliance/`**: The deterministic compliance evaluation engine. It runs evaluated canonical facts against `rules.yaml` to assign PASS/FAIL/UNKNOWN/NOT_APPLICABLE verdicts.
- **`app/mapping/`**: Canonical Mapping Engine. Uses declarative YAML packs (found in `app/packs/`) to convert parsed vendor-specific statements into vendor-neutral canonical facts.
- **`app/parsers/`**: Multi-vendor parser registry. Contains logic to safely ingest and normalize configurations from Cisco IOS/IOS-XE, FortiOS, Junos, etc.
- **`app/rag/`**: Retrieval-Augmented Generation pipeline. Uses ChromaDB and local Ollama embeddings to contextualize the LLM with official vendor documentation during the Human-in-the-Loop learning phase.
- **`app/remediation/`**: Deterministic remediation engine. Generates exact CLI commands needed to fix compliance failures safely.

## Environment & Setup

Ensure you activate the virtual environment from the project root and install dependencies:

```bash
cd ..
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Unix/macOS:
source venv/bin/activate

pip install -r backend/requirements.txt
```

## Running the Server

Start the backend server using Uvicorn (from the project root):

```bash
uvicorn backend.app.main:app --reload
```
The API will be available at `http://127.0.0.1:8000`. 
Interactive API documentation is auto-generated and available at `http://127.0.0.1:8000/docs`.

## Testing

The backend contains a robust test suite (`backend/tests/`) running on `pytest`. To run tests from the root:
```bash
PYTHONPATH=backend pytest backend/tests -v
```
