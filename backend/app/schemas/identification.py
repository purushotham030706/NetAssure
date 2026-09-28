from pydantic import BaseModel, Field
from typing import Optional, List
import datetime
from app.schemas.vehicle import VehicleDetailOut, VehicleSimpleOut

class IdentificationRequest(BaseModel):
    image_base64: Optional[str] = None
    image_url: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    city: Optional[str] = None
    state_region: Optional[str] = None
    country: Optional[str] = None
    # For demo mode selection or direct testing
    preferred_vehicle_id: Optional[str] = None
    force_low_confidence: Optional[bool] = False


class IdentificationCandidate(BaseModel):
    vehicle: VehicleSimpleOut
    confidence: float
    reason: str


class IdentificationResponse(BaseModel):
    success: bool
    confidence: float
    is_low_confidence: bool
    detected_make: str
    detected_model: str
    detected_generation: Optional[str] = None
    detected_variant: Optional[str] = None
    matched_vehicle: VehicleDetailOut
    alternatives: List[IdentificationCandidate] = []
    message: str


class ConfirmDiscoveryRequest(BaseModel):
    vehicle_id: str
    captured_image_url: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    city: Optional[str] = None
    state_region: Optional[str] = None
    country: Optional[str] = None
    notes: Optional[str] = None


class AchievementUnlockedNotice(BaseModel):
    code: str
    title: str
    description: str
    xp_reward: int
    rarity_tier: str
    icon: str


class DiscoveryResult(BaseModel):
    encounter_id: str
    vehicle: VehicleDetailOut
    is_new_discovery: bool
    encounter_sequence: int
    xp_gained: int
    user_current_xp: int
    user_total_xp: int
    user_level: int
    leveled_up: bool
    unlocked_achievements: List[AchievementUnlockedNotice] = []
    location_summary: Optional[str] = None
    captured_at: datetime.datetime
