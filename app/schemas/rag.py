"""
RAG-related Pydantic schemas
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class RAGResult(BaseModel):
    """RAG result schema"""

    answer: str = Field(..., description="Generated answer")
    citations: List[Dict[str, Any]] = Field(..., description="Source citations")
    sources: List[str] = Field(..., description="Unique source identifiers")
    retrieval_score: Optional[float] = Field(None, description="Retrieval relevance score")
