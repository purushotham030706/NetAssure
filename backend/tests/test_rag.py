import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_rag_status_endpoint():
    """Verify RAG status endpoint returns schema properly."""
    res = client.get("/rag/status")
    assert res.status_code == 200
    data = res.json()
    assert "enabled" in data
    assert "ollama_model" in data
    assert data["ollama_embed_model"] == "nomic-embed-text"

def test_rag_ingest_fallback():
    """Verify RAG ingest endpoint handles unavailable Ollama gracefully."""
    res = client.post("/rag/ingest")
    # If Ollama is not installed locally, we expect 500 or 503
    # If it is, it might succeed
    assert res.status_code in [200, 500, 503]
    if res.status_code != 200:
        assert "disabled" in res.text or "Failed to connect to Ollama" in res.text

def test_rag_search_fallback():
    """Verify search returns empty/200 or 503 on failure."""
    res = client.post("/rag/search", json={"query": "test query", "n_results": 2})
    assert res.status_code in [200, 503]
    if res.status_code == 200:
        data = res.json()
        assert "results" in data
        assert isinstance(data["results"], list)
