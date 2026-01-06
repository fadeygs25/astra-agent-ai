from typing import List, Optional

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.exception import ExceptionModel
from app.schemas.exception import Exception as ExceptionSchema


class CRUDException(CRUDBase[ExceptionModel, ExceptionSchema, ExceptionSchema]):

    def get(self, db: Session, *, exception_id: str) -> Optional[ExceptionModel]:
        return db.query(self.model).filter(self.model.exception_id == exception_id).first()

    def get_by_case_id(self, db: Session, *, case_id: str) -> List[ExceptionModel]:
        return db.query(self.model).filter(self.model.case_id == case_id).all()

    def get_by_status(
        self, db: Session, *, status: str, skip: int = 0, limit: int = 100
    ) -> List[ExceptionModel]:
        return (
            db.query(self.model).filter(self.model.status == status).offset(skip).limit(limit).all()
        )

    def get_by_exception_id(self, db: Session, *, exception_id: str) -> Optional[ExceptionModel]:
        return self.get(db, exception_id=exception_id)


exception = CRUDException(ExceptionModel)
