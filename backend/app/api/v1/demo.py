from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.encounter import Encounter, UserCollection, Location
from app.models.achievement import UserAchievement
from app.models.user import UserProgression
from app.models.vehicle import Vehicle
from app.services.collection_service import CollectionService
from app.schemas.identification import ConfirmDiscoveryRequest
from app.seed.seed_data import DEMO_USER_ID

router = APIRouter()

@router.post("/reset")
def reset_demo_data(db: Session = Depends(get_db)):
    """
    Clears all encounters, collections, and achievements for the demo user,
    resetting XP to 0 so the user can experience the first capture loop from scratch.
    """
    db.query(Encounter).filter(Encounter.user_id == DEMO_USER_ID).delete()
    db.query(UserCollection).filter(UserCollection.user_id == DEMO_USER_ID).delete()
    db.query(UserAchievement).filter(UserAchievement.user_id == DEMO_USER_ID).delete()
    
    prog = db.query(UserProgression).filter(UserProgression.user_id == DEMO_USER_ID).first()
    if prog:
        prog.current_level = 1
        prog.current_xp = 0
        prog.total_xp = 0
        prog.title = "Novice Spotter"

    db.commit()
    return {"status": "success", "message": "Demo garage reset to clean slate"}


@router.post("/seed-starter")
def seed_starter_discoveries(db: Session = Depends(get_db)):
    """
    Seeds a couple of starter vehicles (e.g. Maruti Swift in Mysuru and Mahindra Thar in Bengaluru)
    so the collection and map have visual depth immediately if desired.
    """
    # 1. Swift in Mysuru
    swift = db.query(Vehicle).filter(Vehicle.id == "veh_maruti_swift_gen3").first()
    if swift:
        req = ConfirmDiscoveryRequest(
            vehicle_id=swift.id,
            city="Mysuru",
            state_region="Karnataka",
            country="India",
            latitude=12.2958,
            longitude=76.6394,
            notes="Spotted outside Mysore Palace"
        )
        CollectionService.record_capture(db, DEMO_USER_ID, req)

    # 2. Thar in Bengaluru
    thar = db.query(Vehicle).filter(Vehicle.id == "veh_mahindra_thar_gen2").first()
    if thar:
        req = ConfirmDiscoveryRequest(
            vehicle_id=thar.id,
            city="Bengaluru",
            state_region="Karnataka",
            country="India",
            latitude=12.9716,
            longitude=77.5946,
            notes="Parked in Indiranagar 100ft road"
        )
        CollectionService.record_capture(db, DEMO_USER_ID, req)

    return {"status": "success", "message": "Starter discoveries added"}
