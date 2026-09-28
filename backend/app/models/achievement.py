import datetime
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(String(36), primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False) # e.g. "FIRST_CAPTURE", "RARE_SIGHT", "JDM_HUNTER"
    title = Column(String(100), nullable=False)
    description = Column(String(255), nullable=False)
    category = Column(String(50), default="GENERAL", nullable=False) # COLLECTION, RARITY, BRAND, REGIONAL, EXPLORATION
    icon = Column(String(50), default="Trophy") # icon name for UI
    required_count = Column(Integer, default=1, nullable=False)
    xp_reward = Column(Integer, default=100, nullable=False)
    rarity_tier = Column(String(50), default="COMMON") # Badge styling tier
    is_secret = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    user_achievements = relationship("UserAchievement", back_populates="achievement", cascade="all, delete-orphan")


class UserAchievement(Base):
    __tablename__ = "user_achievements"

    id = Column(String(36), primary_key=True, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    achievement_id = Column(String(36), ForeignKey("achievements.id", ondelete="CASCADE"), nullable=False, index=True)
    progress = Column(Integer, default=0, nullable=False)
    is_unlocked = Column(Boolean, default=False, nullable=False, index=True)
    unlocked_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement", back_populates="user_achievements")
