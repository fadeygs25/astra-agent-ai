"""
CRUD operations package
"""

from app.crud.base import CRUDBase
from app.crud.case import case as case
from app.crud.exception import exception as exception

# Backwards-compatible aliases
crud_case = case
crud_exception = exception

__all__ = ["CRUDBase", "exception", "case", "crud_exception", "crud_case"]
