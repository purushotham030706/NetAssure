# NetAssure Root Tests

This directory contains overarching integration and smoke tests for the entire NetAssure project. 

> **Note**: The majority of the application's domain-specific unit and integration tests (including parsers, compliance engines, APIs, and the RAG pipeline) are located inside `backend/tests/`.

## Running Tests

To run the root smoke tests:

```bash
# Execute from the project root
pytest tests/
```

To run the comprehensive backend test suite:

```bash
# Execute from the project root
PYTHONPATH=backend pytest backend/tests/ -v
```
