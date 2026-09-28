from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.achievement import Achievement, UserAchievement
from app.schemas.achievement import AchievementOut
from app.seed.seed_data import DEMO_USER_ID

router = APIRouter()

@router.get("", response_model=List[AchievementOut])
def get_achievements(db: Session = Depends(get_db)):
    achievements = db.query(Achievement).all()
    user_map = {
        ua.achievement_id: ua
        for ua in db.query(UserAchievement).filter(UserAchievement.user_id == DEMO_USER_ID).all()
    }

    out: List[AchievementOut] = []
    for a in achievements:
        ua = user_map.get(a.id)
        is_unlocked = ua.is_unlocked if ua else False
        progress = ua.progress if ua else 0
        unlocked_at = ua.unlocked_at if ua else None

        out.append(
            AchievementOut(
                id=a.id,
                code=a.code,
                title=a.title,
                description=a.description,
                category=a.category,
                icon=a.icon,
                required_count=a.required_count,
                xp_reward=a.xp_reward,
                rarity_tier=a.rarity_tier,
                is_secret=a.is_secret,
                is_unlocked=is_unlocked,
                progress=progress,
                unlocked_at=unlocked_at
            )
        )
    return out
