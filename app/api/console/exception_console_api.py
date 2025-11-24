from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Query, APIRouter, Body
from pydantic import BaseModel
from datetime import datetime

from app.services.exception.exception_handler import ExceptionHandler
from app.schemas import Exception, ExceptionType, ExceptionSeverity

class ExceptionConsoleAPI:
    
    def __init__(self, exception_handler: Optional[ExceptionHandler] = None):
        self.exception_handler = exception_handler or ExceptionHandler()
        self.router = APIRouter(prefix="/api/exceptions", tags=["exceptions"])
        self._setup_routes()
    
    def _setup_routes(self):
        @self.router.get("", response_model=List[Dict[str, Any]])
        async def list_exceptions(
            case_id: Optional[str] = Query(None, description="Filter by case ID"),
            status: Optional[str] = Query(None, description="Filter by status (open, assigned, in_review, resolved, dismissed)"),
            exception_type: Optional[str] = Query(None, description="Filter by exception type"),
            severity: Optional[str] = Query(None, description="Filter by severity (low, medium, high, critical)"),
            assigned_to: Optional[str] = Query(None, description="Filter by assignee"),
            limit: int = Query(50, ge=1, le=100, description="Maximum number of results"),
            offset: int = Query(0, ge=0, description="Offset for pagination")
        ):
            """List exceptions with optional filters"""
            try:
                exceptions = self.exception_handler.get_exceptions(
                    case_id=case_id,
                    status=status,
                    limit=limit + offset
                )
                
                if exception_type:
                    exceptions = [e for e in exceptions if e.exception_type.value == exception_type]
                if severity:
                    exceptions = [e for e in exceptions if e.severity.value == severity]
                if assigned_to:
                    exceptions = [e for e in exceptions if e.assigned_to == assigned_to]
                
                exceptions = exceptions[offset:offset + limit]
                
                return [self._exception_to_dict(e) for e in exceptions]
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.router.get("/{exception_id}", response_model=Dict[str, Any])
        async def get_exception(exception_id: str):
            """Get exception details by ID"""
            try:
                exception = self.exception_handler.get_exception(exception_id)
                if not exception:
                    raise HTTPException(status_code=404, detail="Exception not found")
                return self._exception_to_dict(exception)
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.router.get("/stats", response_model=Dict[str, Any])
        async def get_exception_stats():
            """Get exception statistics"""
            try:
                all_exceptions = self.exception_handler.get_exceptions(limit=10000)
                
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
                    exc_type = exc.exception_type.value
                    severity = exc.severity.value
                    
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
        
        @self.router.post("/{exception_id}/assign", response_model=Dict[str, Any])
        async def assign_exception(
            exception_id: str,
            assignee: str = Body(..., embed=True, description="Assignee email or username")
        ):
            """Assign exception to a reviewer"""
            try:
                exception = self.exception_handler.assign_exception(exception_id, assignee)
                if not exception:
                    raise HTTPException(status_code=404, detail="Exception not found")
                return self._exception_to_dict(exception)
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
        class ResolveRequest(BaseModel):
            resolution: str
            notes: Optional[str] = None
        
        @self.router.post("/{exception_id}/resolve", response_model=Dict[str, Any])
        async def resolve_exception(
            exception_id: str,
            request: ResolveRequest = Body(...)
        ):
            """Resolve an exception"""
            try:
                exception = self.exception_handler.resolve_exception(
                    exception_id=exception_id,
                    resolution=request.resolution,
                    notes=request.notes
                )
                if not exception:
                    raise HTTPException(status_code=404, detail="Exception not found")
                return self._exception_to_dict(exception)
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
        class StatusUpdateRequest(BaseModel):
            status: str
        
        @self.router.put("/{exception_id}/status", response_model=Dict[str, Any])
        async def update_exception_status(
            exception_id: str,
            request: StatusUpdateRequest = Body(...)
        ):
            """Update exception status"""
            try:
                exception = self.exception_handler.get_exception(exception_id)
                if not exception:
                    raise HTTPException(status_code=404, detail="Exception not found")
                
                exception.status = request.status
                exception.updated_at = datetime.now()
                
                if request.status == "resolved" and not exception.resolved_at:
                    exception.resolved_at = datetime.now()
                
                return self._exception_to_dict(exception)
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
    
    def _exception_to_dict(self, exception: Exception) -> Dict[str, Any]:
        """Convert Exception model to dictionary"""
        return {
            "exception_id": exception.exception_id,
            "case_id": exception.case_id,
            "exception_type": exception.exception_type.value,
            "severity": exception.severity.value,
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
    
    def get_router(self) -> APIRouter:
        """Get FastAPI router instance"""
        return self.router

