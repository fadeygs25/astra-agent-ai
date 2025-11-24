"""
RAG-related Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class RAGResult(BaseModel):
    """RAG result schema"""
    answer: str = Field(..., description="Generated answer")
    citations: List[Dict[str, Any]] = Field(..., description="Source citations")
    sources: List[str] = Field(..., description="Unique source identifiers")
    retrieval_score: Optional[float] = Field(None, description="Retrieval relevance score")


