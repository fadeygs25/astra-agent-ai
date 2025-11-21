"""Post-processing for RAG results"""

from typing import List, Dict, Any, Optional
import logging
import re

logger = logging.getLogger(__name__)


class RAGPostProcessor:
    """Post-process RAG results for better quality"""
    
    def __init__(self):
        pass
    
    def process(
        self,
        answer: str,
        citations: List[Dict[str, Any]],
        documents: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Post-process RAG result
        
        Returns:
            Processed result with enhanced citations
        """
        # 1. Extract citations from answer
        extracted_citations = self._extract_citations_from_answer(answer)
        
        # 2. Verify citations match documents
        verified_citations = self._verify_citations(extracted_citations, documents)
        
        # 3. Enhance answer with proper citation format
        enhanced_answer = self._enhance_answer_with_citations(answer, verified_citations)
        
        # 4. Rank citations by relevance
        ranked_citations = self._rank_citations(citations, documents)
        
        return {
            "answer": enhanced_answer,
            "citations": ranked_citations,
            "extracted_citations": extracted_citations,
            "verified": len(verified_citations) > 0
        }
    
    def _extract_citations_from_answer(self, answer: str) -> List[Dict[str, Any]]:
        """Extract citation references from answer"""
        citations = []
        
        # Pattern: [1], [2], [source], etc.
        patterns = [
            r'\[(\d+)\]',  # [1], [2]
            r'\(([^)]+)\)',  # (source)
            r'Source:\s*([^\n]+)',  # Source: ...
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, answer)
            for match in matches:
                citations.append({
                    "reference": match.group(0),
                    "value": match.group(1),
                    "position": match.start()
                })
        
        return citations
    
    def _verify_citations(
        self,
        extracted_citations: List[Dict[str, Any]],
        documents: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Verify that citations match retrieved documents"""
        verified = []
        
        for citation in extracted_citations:
            value = citation.get("value", "")
            
            # Try to match with document index or source
            for i, doc in enumerate(documents, 1):
                if str(i) == value or doc.get("metadata", {}).get("source", "") == value:
                    verified.append({
                        **citation,
                        "document_index": i,
                        "document": doc
                    })
                    break
        
        return verified
    
    def _enhance_answer_with_citations(
        self,
        answer: str,
        verified_citations: List[Dict[str, Any]]
    ) -> str:
        """Enhance answer with properly formatted citations"""
        if not verified_citations:
            return answer
        
        # Add citation markers if not present
        enhanced = answer
        
        # Sort citations by position (reverse to maintain positions)
        sorted_citations = sorted(verified_citations, key=lambda x: x.get("position", 0), reverse=True)
        
        for citation in sorted_citations:
            ref = citation.get("reference", "")
            doc_idx = citation.get("document_index", 0)
            source = citation.get("document", {}).get("metadata", {}).get("source", "Unknown")
            
            # Replace with enhanced citation
            enhanced_ref = f"[{doc_idx}] ({source})"
            enhanced = enhanced.replace(ref, enhanced_ref, 1)
        
        return enhanced
    
    def _rank_citations(
        self,
        citations: List[Dict[str, Any]],
        documents: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Rank citations by relevance score"""
        # Sort by score (higher is better)
        ranked = sorted(
            citations,
            key=lambda x: x.get("score", 0.0),
            reverse=True
        )
        
        return ranked
    
    def format_citations_markdown(self, citations: List[Dict[str, Any]]) -> str:
        """Format citations as markdown"""
        if not citations:
            return ""
        
        markdown = "\n\n## References\n\n"
        for i, citation in enumerate(citations, 1):
            source = citation.get("source", "Unknown")
            text = citation.get("text", "")[:200]
            page = citation.get("page")
            score = citation.get("score", 0.0)
            
            markdown += f"{i}. **{source}**"
            if page:
                markdown += f" (Page {page})"
            markdown += f"\n   > {text}\n"
            markdown += f"   *Relevance: {score:.2f}*\n\n"
        
        return markdown
    
    def validate_answer_quality(
        self,
        answer: str,
        question: str,
        documents: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Validate answer quality"""
        quality_metrics = {
            "has_citations": len(self._extract_citations_from_answer(answer)) > 0,
            "answer_length": len(answer),
            "min_length": 50,
            "max_length": 2000,
            "documents_used": len(documents),
            "quality_score": 0.0
        }
        
        # Calculate quality score
        score = 0.0
        
        # Length check
        if quality_metrics["min_length"] <= quality_metrics["answer_length"] <= quality_metrics["max_length"]:
            score += 0.3
        
        # Citations check
        if quality_metrics["has_citations"]:
            score += 0.4
        
        # Documents used
        if quality_metrics["documents_used"] > 0:
            score += 0.3
        
        quality_metrics["quality_score"] = score
        
        return quality_metrics

