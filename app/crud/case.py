"""
CRUD operations for cases
"""
from typing import Optional
from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.case import CaseModel
from app.schemas.case import StandardizedInput, OutputSchema


class CRUDCase(CRUDBase[CaseModel, StandardizedInput, OutputSchema]):
    """CRUD operations for Case model"""
    
    def get(self, db: Session, *, case_id: str) -> Optional[CaseModel]:
        """Get case by case_id"""
        return db.query(self.model).filter(self.model.case_id == case_id).first()
    
    def get_by_case_id(self, db: Session, *, case_id: str) -> Optional[CaseModel]:
        """Get case by case_id (alias for get)"""
        return self.get(db, case_id=case_id)


case = CRUDCase(CaseModel)

