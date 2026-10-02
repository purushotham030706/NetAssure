import logging
from typing import Any
from app.rag.client import get_rag_client

logger = logging.getLogger(__name__)

def retrieve_context(query: str, n_results: int = 3) -> list[dict[str, Any]]:
    """Retrieve top-k relevant chunks for a given query."""
    client = get_rag_client()
    if not client.is_available():
        logger.warning("RAG disabled or unavailable; returning empty context.")
        return []
        
    try:
        collection = client.get_collection()
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        # Format the output
        retrieved = []
        if results and "documents" in results and results["documents"]:
            docs = results["documents"][0]
            metas = results["metadatas"][0] if "metadatas" in results and results["metadatas"] else [{}] * len(docs)
            distances = results["distances"][0] if "distances" in results and results["distances"] else [0.0] * len(docs)
            
            for doc, meta, dist in zip(docs, metas, distances):
                # Distance is cosine distance, so relevance = 1 - distance (for normalized vectors)
                relevance = 1.0 - dist if dist <= 1.0 else 0.0
                retrieved.append({
                    "text": doc,
                    "source": meta.get("source", "Unknown"),
                    "folder": meta.get("folder", "Unknown"),
                    "relevance": round(relevance, 4)
                })
        return retrieved
    except Exception as e:
        logger.error(f"Error retrieving context from Chroma: {e}")
        return []
