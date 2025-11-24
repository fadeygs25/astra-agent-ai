"""
Exception endpoints
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query, Body, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app import crud
from app.schemas.exception import Exception as ExceptionSchema
from app.schemas.enums import ExceptionType, ExceptionSeverity

router = APIRouter()


@router.get("", response_model=List[Dict[str, Any]])
async def list_exceptions(
    case_id: Optional[str] = Query(None, description="Filter by case ID"),
    status: Optional[str] = Query(None, description="Filter by status"),
    exception_type: Optional[str] = Query(None, description="Filter by exception type"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    assigned_to: Optional[str] = Query(None, description="Filter by assignee"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db)
):
    """List exceptions with optional filters"""
    try:
        # Get exceptions from database
        if case_id:
            exceptions = crud.exception.get_by_case_id(db, case_id=case_id)
        elif status:
            exceptions = crud.exception.get_by_status(db, status=status, skip=offset, limit=limit)
        else:
            exceptions = crud.exception.get_multi(db, skip=offset, limit=limit)
        
        # Apply additional filters
        results = []
        for exc in exceptions:
            # Handle enum comparison
            exc_type = exc.exception_type.value if hasattr(exc.exception_type, 'value') else exc.exception_type
            exc_severity = exc.severity.value if hasattr(exc.severity, 'value') else exc.severity
            
            if exception_type and exc_type != exception_type:
                continue
            if severity and exc_severity != severity:
                continue
            if assigned_to and exc.assigned_to != assigned_to:
                continue
            results.append(_exception_to_dict(exc))
        
        # Apply pagination if not already applied
        if not case_id and not status:
            results = results[offset:offset + limit]
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{exception_id}", response_model=Dict[str, Any])
async def get_exception(
    exception_id: str,
    db: Session = Depends(get_db)
):
    """Get exception details by ID"""
    try:
        exception = crud.exception.get_by_exception_id(db, exception_id=exception_id)
        if not exception:
            raise HTTPException(status_code=404, detail="Exception not found")
        return _exception_to_dict(exception)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", response_model=Dict[str, Any])
@router.get("/stats/summary", response_model=Dict[str, Any])
async def get_exception_stats(
    db: Session = Depends(get_db)
):
    """Get exception statistics"""
    try:
        all_exceptions = crud.exception.get_multi(db, skip=0, limit=10000)
        
        stats = {
            "total": len(all_exceptions),
            "by_status": {},
            "by_type": {},
            "by_severity": {},
            "open_count": 0,
            "resolved_count": 0
        }
        
        for exc in all_exceptions:
            status = exc.status
            exc_type = exc.exception_type.value if hasattr(exc.exception_type, 'value') else exc.exception_type
            severity = exc.severity.value if hasattr(exc.severity, 'value') else exc.severity
            
            stats["by_status"][status] = stats["by_status"].get(status, 0) + 1
            stats["by_type"][exc_type] = stats["by_type"].get(exc_type, 0) + 1
            stats["by_severity"][severity] = stats["by_severity"].get(severity, 0) + 1
            
            if status == "open":
                stats["open_count"] += 1
            elif status == "resolved":
                stats["resolved_count"] += 1
        
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{exception_id}/assign", response_model=Dict[str, Any])
async def assign_exception(
    exception_id: str,
    assignee: str = Body(..., embed=True, description="Assignee email or username"),
    db: Session = Depends(get_db)
):
    """Assign exception to a reviewer"""
    try:
        exception = crud.exception.get_by_exception_id(db, exception_id=exception_id)
        if not exception:
            raise HTTPException(status_code=404, detail="Exception not found")
        
        exception.assigned_to = assignee
        exception.status = "assigned"
        exception.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(exception)
        
        return _exception_to_dict(exception)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class ResolveRequest(BaseModel):
    resolution: str
    notes: Optional[str] = None


@router.post("/{exception_id}/resolve", response_model=Dict[str, Any])
async def resolve_exception(
    exception_id: str,
    request: ResolveRequest = Body(...),
    db: Session = Depends(get_db)
):
    """Resolve an exception"""
    try:
        exception = crud.exception.get_by_exception_id(db, exception_id=exception_id)
        if not exception:
            raise HTTPException(status_code=404, detail="Exception not found")
        
        exception.status = "resolved"
        exception.resolution = request.resolution
        exception.resolution_notes = request.notes
        exception.resolved_at = datetime.utcnow()
        exception.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(exception)
        
        return _exception_to_dict(exception)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class StatusUpdateRequest(BaseModel):
    status: str


@router.put("/{exception_id}/status", response_model=Dict[str, Any])
async def update_exception_status(
    exception_id: str,
    request: StatusUpdateRequest = Body(...),
    db: Session = Depends(get_db)
):
    """Update exception status"""
    try:
        exception = crud.exception.get_by_exception_id(db, exception_id=exception_id)
        if not exception:
            raise HTTPException(status_code=404, detail="Exception not found")
        
        exception.status = request.status
        exception.updated_at = datetime.utcnow()
        
        if request.status == "resolved" and not exception.resolved_at:
            exception.resolved_at = datetime.utcnow()
        
        db.commit()
        db.refresh(exception)
        
        return _exception_to_dict(exception)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _exception_to_dict(exception) -> Dict[str, Any]:
    """Convert Exception model to dictionary"""
    # Handle enum values
    exc_type = exception.exception_type.value if hasattr(exception.exception_type, 'value') else exception.exception_type
    exc_severity = exception.severity.value if hasattr(exception.severity, 'value') else exception.severity
    
    return {
        "exception_id": exception.exception_id,
        "case_id": exception.case_id,
        "exception_type": exc_type,
        "severity": exc_severity,
        "message": exception.message,
        "details": exception.details,
        "status": exception.status,
        "assigned_to": exception.assigned_to,
        "created_at": exception.created_at.isoformat() if exception.created_at else None,
        "updated_at": exception.updated_at.isoformat() if exception.updated_at else None,
        "resolved_at": exception.resolved_at.isoformat() if exception.resolved_at else None,
        "resolution": exception.resolution,
        "resolution_notes": exception.resolution_notes
    }

