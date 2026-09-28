"""
Collection and Encounter Service for ROVE.
Handles capture confirmation, duplicate checks, encounter creation,
privacy-preserving location recording, XP allocation, and achievement triggers.
"""

import uuid
import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User, UserProgression
from app.models.vehicle import Vehicle
from app.models.encounter import Encounter, Location, UserCollection
from app.services.rarity_service import RarityCalculator
from app.services.progression_service import ProgressionService
from app.services.achievement_service import AchievementService
from app.schemas.identification import DiscoveryResult, ConfirmDiscoveryRequest
from app.schemas.vehicle import VehicleDetailOut, VehicleSpecificationOut, VehicleRarityOut, VehicleLoreOut

class CollectionService:

    @classmethod
    def record_capture(cls, db: Session, user_id: str, request: ConfirmDiscoveryRequest) -> DiscoveryResult:
        """
        Executes the full post-capture game loop:
        1. Find vehicle & rarity.
        2. Check for existing collection item (Duplicate vs New Discovery).
        3. Save privacy-preserving location if provided (optional).
        4. Create encounter record with sequence number.
        5. Update collection stats.
        6. Calculate and award XP.
        7. Evaluate achievements.
        8. Return comprehensive DiscoveryResult.
        """
        vehicle = db.query(Vehicle).filter(Vehicle.id == request.vehicle_id).first()
        if not vehicle:
            raise ValueError(f"Vehicle {request.vehicle_id} not found")

        # 1. Location handling (Optional & privacy-preserving)
        location_record = None
        location_summary = None
        if request.city or (request.latitude is not None and request.longitude is not None):
            city_str = request.city or "Unknown City"
            state_str = request.state_region or ""
            country_str = request.country or "Global"
            
            # Privacy: round coordinates to ~1.1km approximation for default encounter storage
            approx_lat = round(request.latitude, 2) if request.latitude is not None else None
            approx_lon = round(request.longitude, 2) if request.longitude is not None else None

            location_record = Location(
                id=str(uuid.uuid4()),
                latitude=approx_lat,
                longitude=approx_lon,
                city=city_str,
                state_region=state_str,
                country=country_str,
                is_approximate=True,
                address_summary=f"{city_str}, {state_str}".strip(", ")
            )
            db.add(location_record)
            db.flush()
            location_summary = f"{city_str}, {country_str}".strip(", ")

        # 2. Check duplicate / collection status
        user_col = (
            db.query(UserCollection)
            .filter(UserCollection.user_id == user_id, UserCollection.vehicle_id == vehicle.id)
            .first()
        )

        now = datetime.datetime.now(datetime.timezone.utc)
        is_new_discovery = user_col is None
        encounter_sequence = 1

        # 3. Create encounter
        if is_new_discovery:
            encounter = Encounter(
                id=str(uuid.uuid4()),
                user_id=user_id,
                vehicle_id=vehicle.id,
                location_id=location_record.id if location_record else None,
                captured_image_url=request.captured_image_url or vehicle.primary_image_url,
                ai_confidence=0.96,
                is_first_discovery=True,
                encounter_sequence=1,
                notes=request.notes,
                created_at=now
            )
            db.add(encounter)
            db.flush()

            # Create UserCollection entry
            user_col = UserCollection(
                id=str(uuid.uuid4()),
                user_id=user_id,
                vehicle_id=vehicle.id,
                first_encounter_id=encounter.id,
                total_encounters=1,
                first_discovered_at=now,
                last_encountered_at=now,
                is_favorite=False
            )
            db.add(user_col)
            db.flush()
        else:
            user_col.total_encounters += 1
            user_col.last_encountered_at = now
            encounter_sequence = user_col.total_encounters

            encounter = Encounter(
                id=str(uuid.uuid4()),
                user_id=user_id,
                vehicle_id=vehicle.id,
                location_id=location_record.id if location_record else None,
                captured_image_url=request.captured_image_url or vehicle.primary_image_url,
                ai_confidence=0.96,
                is_first_discovery=False,
                encounter_sequence=encounter_sequence,
                notes=request.notes,
                created_at=now
            )
            db.add(encounter)
            db.flush()

        # 4. XP Calculation
        rarity_tier = vehicle.rarity.rarity_tier if vehicle.rarity else "COMMON"
        xp_to_award = RarityCalculator.get_discovery_xp(rarity_tier, is_duplicate=not is_new_discovery)

        # 5. User Progression Update
        progression = db.query(UserProgression).filter(UserProgression.user_id == user_id).first()
        if not progression:
            progression = UserProgression(
                id=str(uuid.uuid4()),
                user_id=user_id,
                current_level=1,
                current_xp=0,
                total_xp=0,
                title="Novice Spotter"
            )
            db.add(progression)
            db.flush()

        progression, leveled_up = ProgressionService.add_xp(progression, xp_to_award)

        # 6. Evaluate Achievements
        unlocked_achievements = AchievementService.evaluate_all(db, user_id, vehicle, location_record)
        
        # Award extra XP from achievements if any
        for ach in unlocked_achievements:
            progression, lvl_up_ach = ProgressionService.add_xp(progression, ach.xp_reward)
            if lvl_up_ach:
                leveled_up = True

        db.commit()
        db.refresh(vehicle)
        db.refresh(progression)

        # 7. Build detail response
        detail = cls._build_vehicle_detail(vehicle, user_col.total_encounters, user_col.first_discovered_at, location_summary)

        return DiscoveryResult(
            encounter_id=encounter.id,
            vehicle=detail,
            is_new_discovery=is_new_discovery,
            encounter_sequence=encounter_sequence,
            xp_gained=xp_to_award,
            user_current_xp=progression.current_xp,
            user_total_xp=progression.total_xp,
            user_level=progression.current_level,
            leveled_up=leveled_up,
            unlocked_achievements=unlocked_achievements,
            location_summary=location_summary,
            captured_at=encounter.created_at
        )

    @classmethod
    def _build_vehicle_detail(
        cls,
        vehicle: Vehicle,
        encounter_count: int,
        first_discovered_at: Optional[datetime.datetime],
        first_city: Optional[str]
    ) -> VehicleDetailOut:
        specs_out = None
        if vehicle.specifications:
            s = vehicle.specifications
            specs_out = VehicleSpecificationOut(
                engine_type=s.engine_type,
                displacement_cc=s.displacement_cc,
                displacement_liters=s.displacement_liters,
                cylinders=s.cylinders,
                cylinder_config=s.cylinder_config,
                aspiration=s.aspiration,
                horsepower=s.horsepower,
                torque_nm=s.torque_nm,
                transmission=s.transmission,
                drivetrain=s.drivetrain,
                curb_weight_kg=s.curb_weight_kg,
                zero_to_hundred_kmh=s.zero_to_hundred_kmh,
                top_speed_kmh=s.top_speed_kmh,
                fuel_type=s.fuel_type,
                is_authoritative=s.is_authoritative
            )

        rarity_out = None
        if vehicle.rarity:
            r = vehicle.rarity
            rarity_out = VehicleRarityOut(
                rarity_tier=r.rarity_tier,
                rarity_score=r.rarity_score,
                production_volume=r.production_volume,
                estimated_surviving=r.estimated_surviving,
                regional_prevalence=r.regional_prevalence,
                market_tier=r.market_tier,
                calculation_notes=r.calculation_notes
            )

        lores_out = [
            VehicleLoreOut(
                id=lore.id,
                nickname=lore.nickname,
                nickname_type=lore.nickname_type,
                historical_overview=lore.historical_overview,
                motorsport_heritage=lore.motorsport_heritage,
                cultural_significance=lore.cultural_significance,
                interesting_trivia=lore.interesting_trivia
            )
            for lore in (vehicle.lores or [])
        ]

        country = None
        if vehicle.variant and vehicle.variant.generation and vehicle.variant.generation.car_model and vehicle.variant.generation.car_model.manufacturer:
            country = vehicle.variant.generation.car_model.manufacturer.country

        return VehicleDetailOut(
            id=vehicle.id,
            make=vehicle.make,
            model_name=vehicle.model_name,
            display_name=vehicle.display_name,
            year_range=vehicle.year_range,
            primary_image_url=vehicle.primary_image_url,
            hero_badge=vehicle.hero_badge,
            generation_name=vehicle.variant.generation.name if vehicle.variant and vehicle.variant.generation else None,
            variant_name=vehicle.variant.name if vehicle.variant else None,
            country_of_origin=country,
            specifications=specs_out,
            rarity=rarity_out,
            lores=lores_out,
            user_encounter_count=encounter_count,
            first_discovered_at=first_discovered_at,
            first_discovered_city=first_city
        )
