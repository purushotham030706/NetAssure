from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from app.core.config import settings
from app.rag.client import get_rag_client
from app.rag.ingest import ingest_directory
from app.rag.retrieve import retrieve_context

router = APIRouter(prefix="/rag", tags=["RAG"])

class SearchRequest(BaseModel):
    query: str
    n_results: int = 3

@router.get("/status")
def get_rag_status():
    client = get_rag_client()
    return {
        "enabled": client.is_available(),
        "ollama_url": settings.OLLAMA_URL,
        "ollama_model": settings.OLLAMA_MODEL,
        "ollama_embed_model": settings.OLLAMA_EMBED_MODEL,
        "chroma_dir": settings.CHROMA_DB_DIR
    }

@router.post("/ingest")
def trigger_ingest():
    client = get_rag_client()
    if not client.is_available():
        raise HTTPException(status_code=503, detail="RAG system is disabled or unavailable")
        
    res = ingest_directory()
    if "error" in res:
        raise HTTPException(status_code=500, detail=res["error"])
        
    return res

@router.post("/search")
def trigger_search(req: SearchRequest):
    client = get_rag_client()
    if not client.is_available():
        raise HTTPException(status_code=503, detail="RAG system is disabled or unavailable")
        
    results = retrieve_context(req.query, req.n_results)
    return {"results": results}

@router.get("/sources")
def get_indexed_sources():
    client = get_rag_client()
    if not client.is_available():
        raise HTTPException(status_code=503, detail="RAG system is disabled or unavailable")
        
    collection = client.get_collection()
    res = collection.get()
    
    sources = set()
    if res and res.get("metadatas"):
        for m in res["metadatas"]:
            if m and "source" in m:
                sources.add(m["source"])
                
    return {"sources": list(sources)}
