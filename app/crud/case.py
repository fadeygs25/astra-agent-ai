"""
CRUD operations for cases
"""

from typing import Optional

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.case import CaseModel
from app.schemas.case import OutputSchema, StandardizedInput


class CRUDCase(CRUDBase[CaseModel, StandardizedInput, OutputSchema]):
    """CRUD operations for Case model"""

    def get(self, db: Session, *, case_id: str) -> Optional[CaseModel]:
        """Get case by case_id"""
        return db.query(self.model).filter(self.model.case_id == case_id).first()

    def get_by_case_id(self, db: Session, *, case_id: str) -> Optional[CaseModel]:
        """Get case by case_id (alias for get)"""
        return self.get(db, case_id=case_id)

    def create(self, db: Session, *, obj_in: StandardizedInput) -> CaseModel:
        """Create a new case, mapping metadata to case_metadata"""
        from fastapi.encoders import jsonable_encoder

        from app.schemas.enums import CaseStatus

        obj_in_data = jsonable_encoder(obj_in)
        # Map metadata from schema to case_metadata in model
        if "metadata" in obj_in_data:
            obj_in_data["case_metadata"] = obj_in_data.pop("metadata")

        # Set default values for required fields
        if "status" not in obj_in_data or obj_in_data["status"] is None:
            obj_in_data["status"] = CaseStatus.PENDING.value
        if "confidence" not in obj_in_data or obj_in_data["confidence"] is None:
            obj_in_data["confidence"] = 0.0

        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj


case = CRUDCase(CaseModel)
