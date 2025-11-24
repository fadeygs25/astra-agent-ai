"""
Case endpoints
"""
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app import crud
from app.schemas.case import StandardizedInput, OutputSchema

router = APIRouter()


@router.post("", response_model=OutputSchema)
async def create_case(
    case_input: StandardizedInput,
    db: Session = Depends(get_db)
):
    """Create and process a new case"""
    try:
        # TODO: Integrate with agent service to process the case
        # For now, just create a basic case record
        case = crud.case.create(db, obj_in=case_input)
        
        # Return a basic output schema
        return OutputSchema(
            case_id=case.case_id,
            status="pending",
            confidence=0.0,
            data={},
            processing_time=None
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{case_id}", response_model=Dict[str, Any])
async def get_case(
    case_id: str,
    db: Session = Depends(get_db)
):
    """Get case by ID"""
    try:
        case = crud.case.get_by_case_id(db, case_id=case_id)
        if not case:
            raise HTTPException(status_code=404, detail="Case not found")
        
        return {
            "case_id": case.case_id,
            "status": case.status,
            "confidence": case.confidence,
            "data": case.data,
            "timestamp": case.timestamp.isoformat() if case.timestamp else None,
            "processing_time": case.processing_time,
            "source": case.source,
            "input_data": case.input_data,
            "metadata": case.case_metadata
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[Dict[str, Any]])
async def list_cases(
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db)
):
    """List cases with optional filters"""
    try:
        cases = crud.case.get_multi(db, skip=offset, limit=limit)
        
        results = []
        for case in cases:
            if status and case.status != status:
                continue
            results.append({
                "case_id": case.case_id,
                "status": case.status,
                "confidence": case.confidence,
                "timestamp": case.timestamp.isoformat() if case.timestamp else None,
                "processing_time": case.processing_time
            })
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


