from datetime import datetime
from typing import Any, Optional

from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.case import CaseModel
from app.schemas.case import OutputSchema, StandardizedInput
from app.schemas.enums import CaseStatus


class CRUDCase(CRUDBase[CaseModel, StandardizedInput, OutputSchema]):

    def get(
        self, db: Session, id: Any = None, *, case_id: Optional[str] = None
    ) -> Optional[CaseModel]:
        target_id = case_id if case_id is not None else id
        return db.query(self.model).filter(self.model.case_id == target_id).first()

    def get_by_case_id(self, db: Session, *, case_id: str) -> Optional[CaseModel]:
        return self.get(db, case_id=case_id)

    def create(self, db: Session, *, obj_in: StandardizedInput) -> CaseModel:
        obj_in_data = jsonable_encoder(obj_in)
        for k, v in getattr(obj_in, "__dict__", {}).items():
            if isinstance(v, datetime) and k in obj_in_data:
                obj_in_data[k] = v
        if "metadata" in obj_in_data:
            obj_in_data["case_metadata"] = obj_in_data.pop("metadata")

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
