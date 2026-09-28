from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.db.session import get_db
from app.models.encounter import Encounter, Location
from app.models.vehicle import Vehicle, VehicleRarity
from app.schemas.encounter import EncounterOut, LocationOut
from app.schemas.vehicle import VehicleSimpleOut
from app.seed.seed_data import DEMO_USER_ID

router = APIRouter()

@router.get("", response_model=List[EncounterOut])
def get_user_encounters(limit: int = 50, db: Session = Depends(get_db)):
    encounters = (
        db.query(Encounter)
        .filter(Encounter.user_id == DEMO_USER_ID)
        .order_by(Encounter.created_at.desc())
        .limit(limit)
        .all()
    )

    results: List[EncounterOut] = []
    for enc in encounters:
        v = enc.vehicle
        loc = enc.location
        loc_out = None
        if loc:
            loc_out = LocationOut(
                id=loc.id,
                city=loc.city,
                state_region=loc.state_region,
                country=loc.country,
                latitude=loc.latitude,
                longitude=loc.longitude,
                is_approximate=loc.is_approximate,
                address_summary=loc.address_summary
            )

        v_out = VehicleSimpleOut(
            id=v.id,
            make=v.make,
            model_name=v.model_name,
            display_name=v.display_name,
            year_range=v.year_range,
            primary_image_url=v.primary_image_url,
            hero_badge=v.hero_badge,
            rarity_tier=v.rarity.rarity_tier if v.rarity else "COMMON"
        )

        results.append(
            EncounterOut(
                id=enc.id,
                user_id=enc.user_id,
                vehicle_id=enc.vehicle_id,
                vehicle=v_out,
                location=loc_out,
                captured_image_url=enc.captured_image_url,
                ai_confidence=enc.ai_confidence,
                is_first_discovery=enc.is_first_discovery,
                encounter_sequence=enc.encounter_sequence,
                notes=enc.notes,
                created_at=enc.created_at
            )
        )

    return results


@router.get("/map")
def get_map_encounters(db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """
    Returns map-optimized encounter pins.
    Coordinates are privacy-approximated.
    """
    encounters = (
        db.query(Encounter)
        .join(Location, Location.id == Encounter.location_id)
        .filter(Encounter.user_id == DEMO_USER_ID)
        .filter(Location.latitude != None, Location.longitude != None)
        .order_by(Encounter.created_at.desc())
        .all()
    )

    pins = []
    for enc in encounters:
        v = enc.vehicle
        loc = enc.location
        pins.append({
            "encounter_id": enc.id,
            "vehicle_id": v.id,
            "display_name": v.display_name,
            "make": v.make,
            "rarity_tier": v.rarity.rarity_tier if v.rarity else "COMMON",
            "image_url": enc.captured_image_url or v.primary_image_url,
            "latitude": loc.latitude,
            "longitude": loc.longitude,
            "city": loc.city,
            "country": loc.country,
            "captured_at": enc.created_at.isoformat(),
            "is_first_discovery": enc.is_first_discovery
        })
    return pins
