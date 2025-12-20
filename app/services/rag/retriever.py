import logging
from typing import Any, Dict, List, Optional

try:
    from openai import OpenAI

    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from sentence_transformers import SentenceTransformer

from app.core.config import settings

from .knowledge_base import KnowledgeBase

logger = logging.getLogger(__name__)


class Retriever:

    def __init__(self, knowledge_base: KnowledgeBase):
        self.knowledge_base = knowledge_base
        self.embedding_model = None
        self._init_embedding_model()

    def _init_embedding_model(self):

        try:
            if settings.EMBEDDING_PROVIDER == "openai" and settings.OPENAI_API_KEY:

                self.embedding_provider = "openai"
                logger.info("Using OpenAI for embeddings")
            else:

                self.embedding_provider = "sentence-transformers"
                model_name = "all-MiniLM-L6-v2"
                self.embedding_model = SentenceTransformer(model_name)
                logger.info(f"Using sentence-transformers model: {model_name}")
        except Exception as e:
            logger.error(f"Error initializing embedding model: {e}")
            self.embedding_provider = None

    def generate_embedding(self, text: str) -> List[float]:

        try:
            if self.embedding_provider == "openai" and OPENAI_AVAILABLE:
                client = OpenAI(api_key=settings.OPENAI_API_KEY)
                response = client.embeddings.create(model=settings.EMBEDDING_MODEL, input=text)
                embedding = response.data[0].embedding
                if isinstance(embedding, (list, tuple)):
                    return [float(x) for x in embedding]
                else:
                    return [float(embedding)] if embedding is not None else []
            elif self.embedding_model:
                return self.embedding_model.encode(text).tolist()
            else:
                logger.error("No embedding model available")
                return []
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return []

    def retrieve(
        self, query: str, top_k: int = 5, filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:

        try:

            query_embedding = self.generate_embedding(query)
            if not query_embedding:
                logger.warning("Failed to generate embedding, returning empty results")
                return []

            documents = self.knowledge_base.search(
                query_embedding=query_embedding, top_k=top_k, filter_metadata=filter_metadata
            )

            return documents

        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            return []
