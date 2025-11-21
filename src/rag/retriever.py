"""Retriever - Retrieve relevant documents from knowledge base"""

from typing import List, Dict, Any, Optional
import logging

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from sentence_transformers import SentenceTransformer

from .knowledge_base import KnowledgeBase
from ..config.settings import settings

logger = logging.getLogger(__name__)


class Retriever:
    """Document retriever"""
    
    def __init__(self, knowledge_base: KnowledgeBase):
        self.knowledge_base = knowledge_base
        self.embedding_model = None
        self._init_embedding_model()
    
    def _init_embedding_model(self):
        """Initialize embedding model"""
        try:
            if settings.EMBEDDING_PROVIDER == "openai" and settings.OPENAI_API_KEY:
                # Will use OpenAI API for embeddings
                self.embedding_provider = "openai"
                logger.info("Using OpenAI for embeddings")
            else:
                # Use sentence-transformers as fallback
                self.embedding_provider = "sentence-transformers"
                model_name = "all-MiniLM-L6-v2"  # Lightweight model
                self.embedding_model = SentenceTransformer(model_name)
                logger.info(f"Using sentence-transformers model: {model_name}")
        except Exception as e:
            logger.error(f"Error initializing embedding model: {e}")
            self.embedding_provider = None
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text"""
        try:
            if self.embedding_provider == "openai" and OPENAI_AVAILABLE:
                client = OpenAI(api_key=settings.OPENAI_API_KEY)
                response = client.embeddings.create(
                    model=settings.EMBEDDING_MODEL,
                    input=text
                )
                return response.data[0].embedding
            elif self.embedding_model:
                return self.embedding_model.encode(text).tolist()
            else:
                logger.error("No embedding model available")
                return []
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return []
    
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant documents"""
        try:
            # Generate query embedding
            query_embedding = self.generate_embedding(query)
            if not query_embedding:
                logger.warning("Failed to generate embedding, returning empty results")
                return []
            
            # Search knowledge base
            documents = self.knowledge_base.search(
                query_embedding=query_embedding,
                top_k=top_k,
                filter_metadata=filter_metadata
            )
            
            return documents
        
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            return []

