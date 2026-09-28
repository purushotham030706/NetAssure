from pydantic import BaseModel, ConfigDict
from typing import Optional, List
import datetime

class VehicleSpecificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    engine_type: str
    displacement_cc: Optional[int] = None
    displacement_liters: Optional[float] = None
    cylinders: Optional[int] = None
    cylinder_config: Optional[str] = None
    aspiration: str
    horsepower: int
    torque_nm: Optional[int] = None
    transmission: str
    drivetrain: str
    curb_weight_kg: Optional[int] = None
    zero_to_hundred_kmh: Optional[float] = None
    top_speed_kmh: Optional[int] = None
    fuel_type: str = "Gasoline"
    is_authoritative: bool = True


class VehicleRarityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    rarity_tier: str
    rarity_score: float
    production_volume: Optional[int] = None
    estimated_surviving: Optional[int] = None
    regional_prevalence: str
    market_tier: Optional[str] = None
    calculation_notes: Optional[str] = None


class VehicleLoreOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nickname: Optional[str] = None
    nickname_type: str = "COMMUNITY"
    historical_overview: Optional[str] = None
    motorsport_heritage: Optional[str] = None
    cultural_significance: Optional[str] = None
    interesting_trivia: Optional[str] = None


class VehicleSimpleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    make: str
    model_name: str
    display_name: str
    year_range: str
    primary_image_url: Optional[str] = None
    hero_badge: Optional[str] = None
    rarity_tier: str = "COMMON"


class VehicleDetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    make: str
    model_name: str
    display_name: str
    year_range: str
    primary_image_url: Optional[str] = None
    hero_badge: Optional[str] = None
    
    generation_name: Optional[str] = None
    variant_name: Optional[str] = None
    country_of_origin: Optional[str] = None
    
    specifications: Optional[VehicleSpecificationOut] = None
    rarity: Optional[VehicleRarityOut] = None
    lores: List[VehicleLoreOut] = []
    
    user_encounter_count: int = 0
    first_discovered_at: Optional[datetime.datetime] = None
    first_discovered_city: Optional[str] = None
