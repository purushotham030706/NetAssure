import logging
from typing import Any
import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

from app.core.config import settings

logger = logging.getLogger(__name__)

class RagClient:
    """Manages ChromaDB collections and Ollama embedding connections."""
    
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RagClient, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
            
        self.enabled = settings.RAG_ENABLED
        if not self.enabled:
            return
            
        try:
            self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_DB_DIR)
            
            # Setup Ollama embedding function
            self.embedding_function = OllamaEmbeddingFunction(
                url=f"{settings.OLLAMA_URL.rstrip('/')}/api/embeddings",
                model_name=settings.OLLAMA_EMBED_MODEL
            )
            
            # Get or create collection
            self.collection = self.chroma_client.get_or_create_collection(
                name="knowledge_base",
                embedding_function=self.embedding_function,
                metadata={"hnsw:space": "cosine"}
            )
            
            self._initialized = True
            logger.info("RAG Client initialized successfully")
        except Exception as e:
            logger.error("Failed to initialize RAG Client: %s", e)
            self.enabled = False
            self._initialized = True

    def is_available(self) -> bool:
        if not self.enabled:
            return False
        import requests
        try:
            resp = requests.get(settings.OLLAMA_URL.rstrip('/'), timeout=1.0)
            return resp.status_code == 200
        except Exception:
            return False

    def get_collection(self):
        if not self.is_available():
            raise RuntimeError("RAG is disabled or unavailable")
        return self.collection

# Singleton access
def get_rag_client() -> RagClient:
    return RagClient()
