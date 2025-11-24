"""
CRUD operations for exceptions
"""

from typing import List, Optional

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.exception import ExceptionModel
from app.schemas.exception import Exception as ExceptionSchema


class CRUDException(CRUDBase[ExceptionModel, ExceptionSchema, ExceptionSchema]):
    """CRUD operations for Exception model"""

    def get(self, db: Session, *, exception_id: str) -> Optional[ExceptionModel]:
        """Get exception by exception_id"""
        return db.query(self.model).filter(self.model.exception_id == exception_id).first()

    def get_by_case_id(self, db: Session, *, case_id: str) -> List[ExceptionModel]:
        """Get all exceptions for a case"""
        return db.query(self.model).filter(self.model.case_id == case_id).all()

    def get_by_status(
        self, db: Session, *, status: str, skip: int = 0, limit: int = 100
    ) -> List[ExceptionModel]:
        """Get exceptions by status"""
        return (
            db.query(self.model).filter(self.model.status == status).offset(skip).limit(limit).all()
        )

    def get_by_exception_id(self, db: Session, *, exception_id: str) -> Optional[ExceptionModel]:
        """Get exception by exception_id (alias for get)"""
        return self.get(db, exception_id=exception_id)


exception = CRUDException(ExceptionModel)
