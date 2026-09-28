from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.models.vehicle import Vehicle, VehicleRarity, VehicleSpecification, VehicleLore
from app.models.encounter import UserCollection, Encounter, Location
from app.schemas.vehicle import VehicleSimpleOut, VehicleDetailOut
from app.services.ai_identification_service import MockVisionProvider
from app.seed.seed_data import DEMO_USER_ID

router = APIRouter()

@router.get("", response_model=List[VehicleSimpleOut])
def list_vehicles(
    make: Optional[str] = None,
    rarity: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Vehicle).filter(Vehicle.is_active == True)
    if make:
        query = query.filter(Vehicle.make.ilike(f"%{make}%"))
    if rarity:
        query = query.join(VehicleRarity).filter(VehicleRarity.rarity_tier == rarity.upper())
    
    vehicles = query.all()
    results = []
    for v in vehicles:
        results.append(
            VehicleSimpleOut(
                id=v.id,
                make=v.make,
                model_name=v.model_name,
                display_name=v.display_name,
                year_range=v.year_range,
                primary_image_url=v.primary_image_url,
                hero_badge=v.hero_badge,
                rarity_tier=v.rarity.rarity_tier if v.rarity else "COMMON"
            )
        )
    return results


@router.get("/{vehicle_id}", response_model=VehicleDetailOut)
def get_vehicle_detail(vehicle_id: str, db: Session = Depends(get_db)):
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    # Get user collection details if discovered
    user_col = db.query(UserCollection).filter(
        UserCollection.user_id == DEMO_USER_ID,
        UserCollection.vehicle_id == vehicle_id
    ).first()

    first_city = None
    if user_col and user_col.first_encounter_id:
        enc = db.query(Encounter).filter(Encounter.id == user_col.first_encounter_id).first()
        if enc and enc.location:
            first_city = enc.location.city

    # Use provider helper to assemble detail schema
    detail = MockVisionProvider()._build_vehicle_detail(vehicle)
    detail.user_encounter_count = user_col.total_encounters if user_col else 0
    detail.first_discovered_at = user_col.first_discovered_at if user_col else None
    detail.first_discovered_city = first_city

    return detail
