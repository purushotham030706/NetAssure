"""API routers package."""

from fastapi import APIRouter
from app.api.configs import router as configs_router
from app.api.audits import router as audits_router

api_router = APIRouter()
api_router.include_router(configs_router)
api_router.include_router(audits_router)

__all__ = ["api_router", "configs_router", "audits_router"]
