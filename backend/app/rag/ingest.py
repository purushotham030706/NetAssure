import hashlib
import logging
from pathlib import Path
from typing import Iterator
import uuid

import pypdf
from app.rag.client import get_rag_client
from app.core.config import settings

logger = logging.getLogger(__name__)

def generate_chunk_id(source: str, chunk_idx: int, text: str) -> str:
    """Generate deterministic ID for a chunk to prevent duplicate ingestion."""
    raw = f"{source}_{chunk_idx}_{text}".encode('utf-8')
    return hashlib.sha256(raw).hexdigest()

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> Iterator[str]:
    """Basic sliding-window text chunker."""
    words = text.split()
    if not words:
        return
        
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        yield chunk
        start += (chunk_size - overlap)

def ingest_directory(directory_path: str = None) -> dict:
    """Ingest documents from a directory into the vector store."""
    client = get_rag_client()
    if not client.is_available():
        logger.error("RAG client unavailable. Cannot ingest.")
        return {"error": "RAG disabled or unavailable."}
        
    collection = client.get_collection()
    
    path = Path(directory_path or settings.KNOWLEDGE_DIR)
    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)
        return {"status": "Directory created but empty", "count": 0}
        
    total_chunks = 0
    skipped_chunks = 0
    
    docs = []
    metadatas = []
    ids = []
    
    # Process TXT, MD, PDF
    for file_path in path.rglob("*"):
        if not file_path.is_file():
            continue
            
        ext = file_path.suffix.lower()
        if ext not in [".txt", ".md", ".pdf"]:
            continue
            
        logger.info(f"Processing {file_path.name}")
        text = ""
        
        try:
            if ext == ".pdf":
                with open(file_path, "rb") as f:
                    reader = pypdf.PdfReader(f)
                    for page in reader.pages:
                        extracted = page.extract_text()
                        if extracted:
                            text += extracted + "\n"
            else:
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()
                    
            if not text.strip():
                continue
                
            source_name = file_path.name
            folder_name = file_path.parent.name
            
            for idx, chunk in enumerate(chunk_text(text)):
                chunk_id = generate_chunk_id(source_name, idx, chunk)
                
                docs.append(chunk)
                ids.append(chunk_id)
                metadatas.append({
                    "source": source_name,
                    "folder": folder_name,
                    "chunk_index": idx
                })
                
        except Exception as e:
            logger.error(f"Error reading {file_path}: {e}")
            
    if docs:
        # Check existing to avoid duplication overhead
        try:
            existing = collection.get(ids=ids)
            existing_ids = set(existing["ids"]) if existing and existing["ids"] else set()
            
            new_docs, new_ids, new_metas = [], [], []
            for d, i, m in zip(docs, ids, metadatas):
                if i not in existing_ids:
                    new_docs.append(d)
                    new_ids.append(i)
                    new_metas.append(m)
                else:
                    skipped_chunks += 1
                    
            if new_ids:
                # Add to chroma
                collection.add(
                    documents=new_docs,
                    metadatas=new_metas,
                    ids=new_ids
                )
                total_chunks += len(new_ids)
                
        except Exception as e:
            logger.error(f"Failed to insert into ChromaDB: {e}")
            return {"error": str(e)}

    return {
        "status": "success",
        "inserted": total_chunks,
        "skipped": skipped_chunks,
        "total": total_chunks + skipped_chunks
    }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    res = ingest_directory()
    print("Ingestion result:", res)
