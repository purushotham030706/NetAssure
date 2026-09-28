import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

class Location(Base):
    __tablename__ = "locations"

    id = Column(String(36), primary_key=True, index=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    city = Column(String(100), nullable=True, index=True) # e.g. "Mysuru", "Bengaluru", "Tokyo", "Munich"
    state_region = Column(String(100), nullable=True)     # e.g. "Karnataka", "Bavaria"
    country = Column(String(100), nullable=True, index=True) # e.g. "India", "Germany", "Japan"
    is_approximate = Column(Boolean, default=True, nullable=False) # Privacy guard: hides high-precision coordinates by default
    address_summary = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    encounters = relationship("Encounter", back_populates="location")


class Encounter(Base):
    """
    Every capture becomes an encounter, preserving timestamp, user, vehicle, location, and AI confidence.
    """
    __tablename__ = "encounters"

    id = Column(String(36), primary_key=True, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    vehicle_id = Column(String(36), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    location_id = Column(String(36), ForeignKey("locations.id", ondelete="SET NULL"), nullable=True, index=True)
    
    captured_image_url = Column(String(500), nullable=True)
    ai_confidence = Column(Float, default=0.95, nullable=False)
    is_first_discovery = Column(Boolean, default=True, nullable=False)
    encounter_sequence = Column(Integer, default=1, nullable=False) # 1 for 1st time, 2 for 2nd time, etc.
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="encounters")
    vehicle = relationship("Vehicle", back_populates="encounters")
    location = relationship("Location", back_populates="encounters")


class UserCollection(Base):
    """
    User's unique collected garage of vehicles.
    """
    __tablename__ = "user_collections"

    id = Column(String(36), primary_key=True, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    vehicle_id = Column(String(36), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    
    first_encounter_id = Column(String(36), ForeignKey("encounters.id", ondelete="SET NULL"), nullable=True)
    total_encounters = Column(Integer, default=1, nullable=False)
    first_discovered_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    last_encountered_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    is_favorite = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="collection_items")
    vehicle = relationship("Vehicle", back_populates="collection_items")
    first_encounter = relationship("Encounter", foreign_keys=[first_encounter_id])
