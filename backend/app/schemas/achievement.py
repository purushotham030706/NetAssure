from pydantic import BaseModel, ConfigDict
from typing import Optional
import datetime

class AchievementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    title: str
    description: str
    category: str
    icon: str
    required_count: int
    xp_reward: int
    rarity_tier: str
    is_secret: bool
    is_unlocked: bool = False
    progress: int = 0
    unlocked_at: Optional[datetime.datetime] = None


class ProgressionOut(BaseModel):
    current_level: int
    current_xp: int
    total_xp: int
    title: str
    xp_to_next_level: int
    level_progress_percentage: float
