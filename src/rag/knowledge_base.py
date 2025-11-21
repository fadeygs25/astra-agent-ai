"""Knowledge base - Store and manage documents for RAG"""

from typing import List, Dict, Any, Optional
import logging
from pathlib import Path
import json

try:
    import chromadb
    from chromadb.config import Settings
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logging.warning("ChromaDB not available")

from ..config.settings import settings

logger = logging.getLogger(__name__)


class KnowledgeBase:
    """Knowledge base manager"""
    
    def __init__(self, persist_dir: Optional[str] = None):
        self.persist_dir = persist_dir or settings.CHROMA_PERSIST_DIR
        self.client = None
        self.collection = None
        
        if CHROMA_AVAILABLE:
            self._init_chroma()
        else:
            logger.warning("ChromaDB not available, using in-memory storage")
            self.documents = []
    
    def _init_chroma(self):
        """Initialize ChromaDB"""
        try:
            self.client = chromadb.PersistentClient(
                path=self.persist_dir,
                settings=Settings(anonymized_telemetry=False)
            )
            self.collection = self.client.get_or_create_collection(
                name="knowledge_base",
                metadata={"description": "Knowledge base for RAG"}
            )
            logger.info(f"ChromaDB initialized at {self.persist_dir}")
        except Exception as e:
            logger.error(f"Error initializing ChromaDB: {e}")
            self.client = None
    
    def add_documents(
        self,
        documents: List[Dict[str, Any]],
        embeddings: Optional[List[List[float]]] = None
    ):
        """Add documents to knowledge base"""
        if not documents:
            return
        
        try:
            if CHROMA_AVAILABLE and self.collection:
                # Prepare data for ChromaDB
                ids = [doc.get("id", f"doc_{i}") for i, doc in enumerate(documents)]
                texts = [doc.get("text", "") for doc in documents]
                metadatas = [
                    {
                        "source": doc.get("source", "unknown"),
                        "page": doc.get("page", 0),
                        **doc.get("metadata", {})
                    }
                    for doc in documents
                ]
                
                # Add to ChromaDB
                if embeddings:
                    self.collection.add(
                        ids=ids,
                        embeddings=embeddings,
                        documents=texts,
                        metadatas=metadatas
                    )
                else:
                    self.collection.add(
                        ids=ids,
                        documents=texts,
                        metadatas=metadatas
                    )
                
                logger.info(f"Added {len(documents)} documents to knowledge base")
            else:
                # Fallback to in-memory storage
                self.documents.extend(documents)
                logger.info(f"Added {len(documents)} documents to in-memory storage")
        
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
    
    def get_document_count(self) -> int:
        """Get number of documents in knowledge base"""
        if CHROMA_AVAILABLE and self.collection:
            return self.collection.count()
        else:
            return len(self.documents)
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search knowledge base"""
        try:
            if CHROMA_AVAILABLE and self.collection:
                # Search in ChromaDB
                where = filter_metadata if filter_metadata else None
                results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=top_k,
                    where=where
                )
                
                # Format results
                documents = []
                if results["documents"] and len(results["documents"]) > 0:
                    for i in range(len(results["documents"][0])):
                        documents.append({
                            "id": results["ids"][0][i] if results["ids"] else None,
                            "text": results["documents"][0][i],
                            "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                            "score": results["distances"][0][i] if results["distances"] else 0.0
                        })
                
                return documents
            else:
                # Fallback: simple text search
                logger.warning("ChromaDB not available, using simple text search")
                return []
        
        except Exception as e:
            logger.error(f"Error searching knowledge base: {e}")
            return []

