"""API routers package."""

from fastapi import APIRouter
from app.api.configs import router as configs_router
from app.api.audits import router as audits_router
from app.api.learning import router as learning_router
from app.api.reports import router as reports_router
from app.api.rag import router as rag_router

api_router = APIRouter()
api_router.include_router(configs_router)
api_router.include_router(audits_router)
api_router.include_router(learning_router)
api_router.include_router(reports_router)
api_router.include_router(rag_router)

__all__ = ["api_router", "configs_router", "audits_router", "learning_router", "reports_router", "rag_router"]

