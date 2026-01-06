from fastapi import APIRouter

from app.api.v1.endpoints import cases, exceptions, health

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["Health"])
api_router.include_router(exceptions.router, prefix="/exceptions", tags=["Exceptions"])
api_router.include_router(cases.router, prefix="/cases", tags=["Cases"])
