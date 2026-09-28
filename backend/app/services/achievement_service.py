"""
Scalable Achievement Engine for ROVE.
Evaluates achievement conditions whenever a user captures an encounter,
unlocks rewards, and emits notification payloads.
"""

import datetime
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.achievement import Achievement, UserAchievement
from app.models.encounter import Encounter, UserCollection, Location
from app.models.vehicle import Vehicle, CarModel, Generation, Variant, Manufacturer, VehicleRarity
from app.schemas.identification import AchievementUnlockedNotice

class AchievementService:

    @classmethod
    def evaluate_all(cls, db: Session, user_id: str, current_vehicle: Vehicle, current_location: Location | None = None) -> List[AchievementUnlockedNotice]:
        """
        Evaluates all potential achievements for the user after an encounter.
        Returns any newly unlocked achievements.
        """
        all_achievements = db.query(Achievement).all()
        user_achievements_map = {
            ua.achievement_id: ua
            for ua in db.query(UserAchievement).filter(UserAchievement.user_id == user_id).all()
        }

        # Gather metrics efficiently
        total_unique_vehicles = db.query(UserCollection).filter(UserCollection.user_id == user_id).count()
        total_encounters = db.query(Encounter).filter(Encounter.user_id == user_id).count()
        
        # Rarity collections
        rarity_counts = {}
        user_items = (
            db.query(VehicleRarity.rarity_tier)
            .join(Vehicle, Vehicle.id == VehicleRarity.vehicle_id)
            .join(UserCollection, UserCollection.vehicle_id == Vehicle.id)
            .filter(UserCollection.user_id == user_id)
            .all()
        )
        for row in user_items:
            tier = row[0]
            rarity_counts[tier] = rarity_counts.get(tier, 0) + 1

        # Make collections
        make_counts = {}
        make_items = (
            db.query(Vehicle.make)
            .join(UserCollection, UserCollection.vehicle_id == Vehicle.id)
            .filter(UserCollection.user_id == user_id)
            .all()
        )
        for row in make_items:
            m = row[0]
            make_counts[m] = make_counts.get(m, 0) + 1

        # Japanese / JDM count
        jdm_count = (
            db.query(UserCollection)
            .join(Vehicle, Vehicle.id == UserCollection.vehicle_id)
            .join(Variant, Variant.id == Vehicle.variant_id)
            .join(Generation, Generation.id == Variant.generation_id)
            .join(CarModel, CarModel.id == Generation.model_id)
            .join(Manufacturer, Manufacturer.id == CarModel.manufacturer_id)
            .filter(UserCollection.user_id == user_id, Manufacturer.country == "Japan")
            .count()
        )

        # Hot hatch count (body_type == 'Hatchback' or hero_badge == 'HOT HATCH')
        hot_hatch_count = (
            db.query(UserCollection)
            .join(Vehicle, Vehicle.id == UserCollection.vehicle_id)
            .join(Variant, Variant.id == Vehicle.variant_id)
            .join(Generation, Generation.id == Variant.generation_id)
            .join(CarModel, CarModel.id == Generation.model_id)
            .filter(UserCollection.user_id == user_id)
            .filter((CarModel.body_type == "Hatchback") | (Vehicle.hero_badge == "HOT HATCH"))
            .count()
        )

        # Unique cities count
        cities_count = (
            db.query(Location.city)
            .join(Encounter, Encounter.location_id == Location.id)
            .filter(Encounter.user_id == user_id, Location.city != None)
            .distinct()
            .count()
        )

        unlocked_notices: List[AchievementUnlockedNotice] = []

        for ach in all_achievements:
            ua = user_achievements_map.get(ach.id)
            if not ua:
                ua = UserAchievement(
                    id=f"ua_{user_id}_{ach.id}",
                    user_id=user_id,
                    achievement_id=ach.id,
                    progress=0,
                    is_unlocked=False
                )
                db.add(ua)
                user_achievements_map[ach.id] = ua

            if ua.is_unlocked:
                continue

            current_progress = 0
            code = ach.code

            if code == "FIRST_CAPTURE":
                current_progress = total_encounters
            elif code == "GETTING_STARTED":
                current_progress = total_unique_vehicles
            elif code == "STREET_COLLECTOR":
                current_progress = total_unique_vehicles
            elif code == "RARE_SIGHT":
                current_progress = rarity_counts.get("RARE", 0)
            elif code == "EPIC_ENCOUNTER":
                current_progress = rarity_counts.get("EPIC", 0)
            elif code == "LEGENDARY_FIND":
                current_progress = rarity_counts.get("LEGENDARY", 0)
            elif code == "BMW_COLLECTOR":
                current_progress = make_counts.get("BMW", 0)
            elif code == "JDM_HUNTER":
                current_progress = jdm_count
            elif code == "HOT_HATCH":
                current_progress = hot_hatch_count
            elif code == "ROAD_TRIP":
                current_progress = cities_count
            elif code == "GENERATION_HUNTER":
                # Check if user has collected >= 2 generations of any single model
                model_gens = (
                    db.query(CarModel.id)
                    .join(Generation, Generation.model_id == CarModel.id)
                    .join(Variant, Variant.generation_id == Generation.id)
                    .join(Vehicle, Vehicle.variant_id == Variant.id)
                    .join(UserCollection, UserCollection.vehicle_id == Vehicle.id)
                    .filter(UserCollection.user_id == user_id)
                    .group_by(CarModel.id)
                    .having(func.count(func.distinct(Generation.id)) >= 2)
                    .count()
                )
                current_progress = model_gens
            else:
                current_progress = ua.progress

            ua.progress = current_progress
            if current_progress >= ach.required_count and not ua.is_unlocked:
                ua.is_unlocked = True
                ua.unlocked_at = datetime.datetime.now(datetime.timezone.utc)
                unlocked_notices.append(
                    AchievementUnlockedNotice(
                        code=ach.code,
                        title=ach.title,
                        description=ach.description,
                        xp_reward=ach.xp_reward,
                        rarity_tier=ach.rarity_tier,
                        icon=ach.icon
                    )
                )

        return unlocked_notices
