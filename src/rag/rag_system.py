from typing import List, Dict, Any, Optional
import logging

from .knowledge_base import KnowledgeBase
from .retriever import Retriever
from .post_processor import RAGPostProcessor
from ..models.schemas import RAGResult
from ..config.settings import settings

logger = logging.getLogger(__name__)

class RAGSystem:

    def __init__(
        self,
        knowledge_base: Optional[KnowledgeBase] = None,
        retriever: Optional[Retriever] = None,
        post_processor: Optional[RAGPostProcessor] = None
    ):
        self.knowledge_base = knowledge_base or KnowledgeBase()
        self.retriever = retriever or Retriever(self.knowledge_base)
        self.post_processor = post_processor or RAGPostProcessor()
        self.llm_client = None
        self._init_llm_client()

    def _init_llm_client(self):

        if settings.LLM_PROVIDER == "openai" and settings.OPENAI_API_KEY:
            from openai import OpenAI
            self.llm_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        elif settings.LLM_PROVIDER == "anthropic" and settings.ANTHROPIC_API_KEY:
            from anthropic import Anthropic
            self.llm_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    def query(
        self,
        question: str,
        top_k: int = 5,
        context: Optional[Dict[str, Any]] = None,
        enable_post_processing: bool = True
    ) -> RAGResult:

        try:

            documents = self.retriever.retrieve(question, top_k=top_k)

            if not documents:
                logger.warning("No documents retrieved")
                return RAGResult(
                    answer="I don't have enough information to answer this question.",
                    citations=[],
                    sources=[],
                    retrieval_score=0.0
                )

            context_text = self._format_context(documents)

            answer = self._generate_response(question, context_text, context)

            initial_citations = self._format_citations(documents)

            if enable_post_processing:
                processed = self.post_processor.process(
                    answer=answer,
                    citations=initial_citations,
                    documents=documents
                )
                answer = processed["answer"]
                citations = processed["citations"]

                quality = self.post_processor.validate_answer_quality(
                    answer, question, documents
                )
                logger.debug(f"Answer quality: {quality}")
            else:
                citations = initial_citations

            sources = list(set([c["source"] for c in citations]))

            retrieval_score = sum([doc.get("score", 0.0) for doc in documents]) / len(documents) if documents else 0.0

            return RAGResult(
                answer=answer,
                citations=citations,
                sources=sources,
                retrieval_score=retrieval_score
            )

        except Exception as e:
            logger.error(f"Error in RAG query: {e}")
            return RAGResult(
                answer=f"Error processing query: {str(e)}",
                citations=[],
                sources=[],
                retrieval_score=0.0
            )

    def _format_context(self, documents: List[Dict[str, Any]]) -> str:

        context_parts = []
        for i, doc in enumerate(documents, 1):
            source = doc.get("metadata", {}).get("source", "Unknown")
            page = doc.get("metadata", {}).get("page", "")
            text = doc.get("text", "")[:500]

            context_parts.append(
                f"[{i}] {text}\n"
                f"Source: {source}"
                + (f", Page {page}" if page else "")
            )

        return "\n\n".join(context_parts)

    def _generate_response(
        self,
        question: str,
        context: str,
        additional_context: Optional[Dict[str, Any]] = None
    ) -> str:

        if not self.llm_client:
            logger.warning("LLM client not available, returning context only")
            return context

        prompt = f"""
Context:
{context}

Question: {question}

Answer the question based on the context above. When referencing information, cite the source using the format [number] where number corresponds to the source in the context.

        citations = []
        for doc in documents:
            citations.append({
                "source": doc.get("metadata", {}).get("source", "Unknown"),
                "text": doc.get("text", "")[:200],
                "score": doc.get("score", 0.0),
                "page": doc.get("metadata", {}).get("page")
            })
        return citations

    def get_citations_markdown(self, result: RAGResult) -> str:

        return self.post_processor.format_citations_markdown(result.citations)