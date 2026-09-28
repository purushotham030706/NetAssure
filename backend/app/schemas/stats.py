from pydantic import BaseModel
from typing import Dict, List, Optional
from app.schemas.achievement import ProgressionOut

class RarityCount(BaseModel):
    common: int = 0
    uncommon: int = 0
    rare: int = 0
    epic: int = 0
    legendary: int = 0
    mythic: int = 0

class UserStatsOut(BaseModel):
    total_vehicles_discovered: int
    total_encounters: int
    rarity_breakdown: RarityCount
    total_manufacturers: int
    total_cities_explored: int
    progression: ProgressionOut
    achievements_unlocked: int
    total_achievements: int
    recent_discoveries: List[dict] = []
