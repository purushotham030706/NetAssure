from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.models.encounter import UserCollection, Encounter, Location
from app.models.vehicle import Vehicle, VehicleRarity, Manufacturer
from app.models.achievement import Achievement, UserAchievement
from app.models.user import UserProgression
from app.schemas.stats import UserStatsOut, RarityCount
from app.schemas.achievement import ProgressionOut
from app.services.progression_service import ProgressionService
from app.seed.seed_data import DEMO_USER_ID

router = APIRouter()

@router.get("", response_model=UserStatsOut)
def get_user_stats(db: Session = Depends(get_db)):
    # 1. Total unique vehicles
    total_vehicles = db.query(UserCollection).filter(UserCollection.user_id == DEMO_USER_ID).count()
    
    # 2. Total encounters
    total_encounters = db.query(Encounter).filter(Encounter.user_id == DEMO_USER_ID).count()

    # 3. Rarity breakdown
    rarity_rows = (
        db.query(VehicleRarity.rarity_tier, func.count(UserCollection.id))
        .join(Vehicle, Vehicle.id == VehicleRarity.vehicle_id)
        .join(UserCollection, UserCollection.vehicle_id == Vehicle.id)
        .filter(UserCollection.user_id == DEMO_USER_ID)
        .group_by(VehicleRarity.rarity_tier)
        .all()
    )
    counts = {tier.lower(): 0 for tier in ["common", "uncommon", "rare", "epic", "legendary", "mythic"]}
    for tier, count in rarity_rows:
        if tier.lower() in counts:
            counts[tier.lower()] = count

    # 4. Total manufacturers
    mfg_count = (
        db.query(Vehicle.make)
        .join(UserCollection, UserCollection.vehicle_id == Vehicle.id)
        .filter(UserCollection.user_id == DEMO_USER_ID)
        .distinct()
        .count()
    )

    # 5. Total cities explored
    cities_count = (
        db.query(Location.city)
        .join(Encounter, Encounter.location_id == Location.id)
        .filter(Encounter.user_id == DEMO_USER_ID, Location.city != None)
        .distinct()
        .count()
    )

    # 6. Progression
    prog = db.query(UserProgression).filter(UserProgression.user_id == DEMO_USER_ID).first()
    if not prog:
        prog = UserProgression(
            id="prog_demo_user",
            user_id=DEMO_USER_ID,
            current_level=1,
            current_xp=0,
            total_xp=0,
            title="Novice Spotter"
        )
        db.add(prog)
        db.commit()

    lvl, curr_xp, to_next, pct, title = ProgressionService.calculate_level_from_total_xp(prog.total_xp)
    prog_out = ProgressionOut(
        current_level=lvl,
        current_xp=curr_xp,
        total_xp=prog.total_xp,
        title=title,
        xp_to_next_level=to_next,
        level_progress_percentage=pct
    )

    # 7. Achievements
    total_ach = db.query(Achievement).count()
    unlocked_ach = db.query(UserAchievement).filter(
        UserAchievement.user_id == DEMO_USER_ID,
        UserAchievement.is_unlocked == True
    ).count()

    # 8. Recent discoveries
    recent_encounters = (
        db.query(Encounter)
        .filter(Encounter.user_id == DEMO_USER_ID)
        .order_by(Encounter.created_at.desc())
        .limit(5)
        .all()
    )
    recent_list = []
    for enc in recent_encounters:
        recent_list.append({
            "encounter_id": enc.id,
            "vehicle_id": enc.vehicle.id,
            "display_name": enc.vehicle.display_name,
            "rarity_tier": enc.vehicle.rarity.rarity_tier if enc.vehicle.rarity else "COMMON",
            "image_url": enc.captured_image_url or enc.vehicle.primary_image_url,
            "city": enc.location.city if enc.location else "Unknown City",
            "captured_at": enc.created_at.isoformat()
        })

    return UserStatsOut(
        total_vehicles_discovered=total_vehicles,
        total_encounters=total_encounters,
        rarity_breakdown=RarityCount(**counts),
        total_manufacturers=mfg_count,
        total_cities_explored=cities_count,
        progression=prog_out,
        achievements_unlocked=unlocked_ach,
        total_achievements=total_ach,
        recent_discoveries=recent_list
    )
