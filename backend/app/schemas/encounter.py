from pydantic import BaseModel, ConfigDict
from typing import Optional
import datetime
from app.schemas.vehicle import VehicleSimpleOut

class LocationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    city: Optional[str] = None
    state_region: Optional[str] = None
    country: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_approximate: bool = True
    address_summary: Optional[str] = None


class EncounterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    vehicle_id: str
    vehicle: VehicleSimpleOut
    location: Optional[LocationOut] = None
    captured_image_url: Optional[str] = None
    ai_confidence: float
    is_first_discovery: bool
    encounter_sequence: int
    notes: Optional[str] = None
    created_at: datetime.datetime


class UserCollectionItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    vehicle_id: str
    vehicle: VehicleSimpleOut
    total_encounters: int
    first_discovered_at: datetime.datetime
    last_encountered_at: datetime.datetime
    first_city: Optional[str] = None
    is_favorite: bool
