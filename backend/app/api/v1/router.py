from fastapi import APIRouter
from app.api.v1 import identify, vehicles, collection, encounters, achievements, stats, demo
from app.core.branding import BRANDING_CONFIG

api_router = APIRouter()

api_router.include_router(identify.router, prefix="", tags=["Identification & Capture"])
api_router.include_router(vehicles.router, prefix="/vehicles", tags=["Vehicles"])
api_router.include_router(collection.router, prefix="/collection", tags=["Collection"])
api_router.include_router(encounters.router, prefix="/encounters", tags=["Encounters & Map"])
api_router.include_router(achievements.router, prefix="/achievements", tags=["Achievements"])
api_router.include_router(stats.router, prefix="/stats", tags=["Dashboard & Stats"])
api_router.include_router(demo.router, prefix="/demo", tags=["Demo Mode & Utilities"])

@api_router.get("/branding", tags=["Branding"])
def get_branding():
    """Returns centralized application branding and rarity color tokens."""
    return BRANDING_CONFIG
