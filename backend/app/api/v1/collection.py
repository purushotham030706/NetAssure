from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.models.encounter import UserCollection, Encounter, Location
from app.models.vehicle import Vehicle, VehicleRarity
from app.schemas.encounter import UserCollectionItemOut
from app.schemas.vehicle import VehicleSimpleOut
from app.seed.seed_data import DEMO_USER_ID

router = APIRouter()

@router.get("", response_model=List[UserCollectionItemOut])
def get_user_collection(
    rarity: Optional[str] = None,
    make: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = (
        db.query(UserCollection)
        .join(Vehicle, Vehicle.id == UserCollection.vehicle_id)
        .filter(UserCollection.user_id == DEMO_USER_ID)
    )

    if rarity and rarity.upper() != "ALL":
        query = query.join(VehicleRarity, VehicleRarity.vehicle_id == Vehicle.id).filter(
            VehicleRarity.rarity_tier == rarity.upper()
        )

    if make:
        query = query.filter(Vehicle.make.ilike(f"%{make}%"))

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Vehicle.display_name.ilike(search_term)) |
            (Vehicle.make.ilike(search_term)) |
            (Vehicle.model_name.ilike(search_term))
        )

    items = query.order_by(UserCollection.last_encountered_at.desc()).all()

    result: List[UserCollectionItemOut] = []
    for item in items:
        v = item.vehicle
        first_city = None
        if item.first_encounter_id:
            first_enc = db.query(Encounter).filter(Encounter.id == item.first_encounter_id).first()
            if first_enc and first_enc.location:
                first_city = first_enc.location.city

        v_simple = VehicleSimpleOut(
            id=v.id,
            make=v.make,
            model_name=v.model_name,
            display_name=v.display_name,
            year_range=v.year_range,
            primary_image_url=v.primary_image_url,
            hero_badge=v.hero_badge,
            rarity_tier=v.rarity.rarity_tier if v.rarity else "COMMON"
        )

        result.append(
            UserCollectionItemOut(
                id=item.id,
                vehicle_id=item.vehicle_id,
                vehicle=v_simple,
                total_encounters=item.total_encounters,
                first_discovered_at=item.first_discovered_at,
                last_encountered_at=item.last_encountered_at,
                first_city=first_city,
                is_favorite=item.is_favorite
            )
        )

    return result


@router.post("/{vehicle_id}/favorite")
def toggle_favorite(vehicle_id: str, db: Session = Depends(get_db)):
    item = (
        db.query(UserCollection)
        .filter(UserCollection.user_id == DEMO_USER_ID, UserCollection.vehicle_id == vehicle_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Vehicle not in user collection")
    
    item.is_favorite = not item.is_favorite
    db.commit()
    return {"status": "ok", "is_favorite": item.is_favorite}
