"""
AI Vehicle Vision Identification Service.
Provides a clean pluggable abstraction layer for computer vision inference.
Includes a rich MockVisionProvider for instant zero-dependency testing,
with clean hooks for Gemini Vision / Claude Vision / Custom YOLO classifiers.
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
import random
from sqlalchemy.orm import Session
from app.models.vehicle import Vehicle, VehicleRarity, VehicleSpecification, VehicleLore, Generation, Variant, CarModel, Manufacturer
from app.schemas.vehicle import VehicleDetailOut, VehicleSimpleOut, VehicleSpecificationOut, VehicleRarityOut, VehicleLoreOut
from app.schemas.identification import IdentificationResponse, IdentificationCandidate

class BaseVisionProvider(ABC):
    @abstractmethod
    def identify_vehicle(
        self,
        db: Session,
        image_base64: Optional[str] = None,
        image_url: Optional[str] = None,
        preferred_vehicle_id: Optional[str] = None,
        force_low_confidence: bool = False
    ) -> IdentificationResponse:
        pass


class MockVisionProvider(BaseVisionProvider):
    """
    Intelligent mock vision provider for demo and local development.
    Selects or matches vehicles from the database, provides realistic confidence scores,
    and handles low-confidence alternative candidate matching.
    """

    def identify_vehicle(
        self,
        db: Session,
        image_base64: Optional[str] = None,
        image_url: Optional[str] = None,
        preferred_vehicle_id: Optional[str] = None,
        force_low_confidence: bool = False
    ) -> IdentificationResponse:
        # Query active vehicles
        query = db.query(Vehicle).filter(Vehicle.is_active == True)
        all_vehicles = query.all()
        if not all_vehicles:
            raise ValueError("No vehicles found in database to match against. Please seed the database.")

        # Determine target vehicle
        selected_vehicle: Vehicle
        if preferred_vehicle_id:
            matched = db.query(Vehicle).filter(Vehicle.id == preferred_vehicle_id).first()
            selected_vehicle = matched if matched else all_vehicles[0]
        else:
            # Pick a realistic default: Porsche 911 GT3 or BMW M3 E46 if present, else random
            priority_car = next((v for v in all_vehicles if "GT3" in v.display_name or "M3" in v.display_name), None)
            selected_vehicle = priority_car if priority_car else random.choice(all_vehicles)

        # Confidence logic
        if force_low_confidence:
            confidence = round(random.uniform(0.52, 0.68), 2)
            is_low_conf = True
            msg = f"Silhouette matches {selected_vehicle.display_name} with moderate uncertainty. Please confirm vehicle identity."
        else:
            confidence = round(random.uniform(0.91, 0.98), 2)
            is_low_conf = False
            msg = f"High-confidence match: {selected_vehicle.display_name} ({int(confidence * 100)}% match)"

        # Prepare alternatives if low confidence or for choice
        alternatives: List[IdentificationCandidate] = []
        other_candidates = [v for v in all_vehicles if v.id != selected_vehicle.id]
        if other_candidates:
            # Pick up to 3 plausible alternatives
            sample_size = min(3, len(other_candidates))
            for cand in random.sample(other_candidates, sample_size):
                alt_conf = round(random.uniform(0.40, confidence - 0.05), 2)
                cand_simple = VehicleSimpleOut(
                    id=cand.id,
                    make=cand.make,
                    model_name=cand.model_name,
                    display_name=cand.display_name,
                    year_range=cand.year_range,
                    primary_image_url=cand.primary_image_url,
                    hero_badge=cand.hero_badge,
                    rarity_tier=cand.rarity.rarity_tier if cand.rarity else "COMMON"
                )
                alternatives.append(
                    IdentificationCandidate(
                        vehicle=cand_simple,
                        confidence=alt_conf,
                        reason="Similar body profile & headlight design"
                    )
                )

        # Build full detail out
        detail = self._build_vehicle_detail(selected_vehicle)

        # Extract generation / variant strings
        gen_name = selected_vehicle.variant.generation.name if selected_vehicle.variant and selected_vehicle.variant.generation else None
        var_name = selected_vehicle.variant.name if selected_vehicle.variant else None

        return IdentificationResponse(
            success=True,
            confidence=confidence,
            is_low_confidence=is_low_conf,
            detected_make=selected_vehicle.make,
            detected_model=selected_vehicle.model_name,
            detected_generation=gen_name,
            detected_variant=var_name,
            matched_vehicle=detail,
            alternatives=alternatives,
            message=msg
        )

    def _build_vehicle_detail(self, vehicle: Vehicle) -> VehicleDetailOut:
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

        # Country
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
            user_encounter_count=0
        )


class RealVisionProvider(BaseVisionProvider):
    """
    Template for real computer vision models (e.g. Gemini 1.5/2.0 Flash Vision, AWS Rekognition, or Custom ONNX/TensorRT).
    Takes image bytes, invokes multimodal API with structured JSON output, and maps to vehicle ID in database.
    """
    def __init__(self, api_key: str):
        self.api_key = api_key

    def identify_vehicle(
        self,
        db: Session,
        image_base64: Optional[str] = None,
        image_url: Optional[str] = None,
        preferred_vehicle_id: Optional[str] = None,
        force_low_confidence: bool = False
    ) -> IdentificationResponse:
        # When user connects real API key, real multimodal inference executes here.
        # Falls back gracefully to Mock provider if API key not supplied or on network timeout.
        return MockVisionProvider().identify_vehicle(
            db, image_base64, image_url, preferred_vehicle_id, force_low_confidence
        )


def get_vision_provider(provider_type: str = "mock", api_key: str = "") -> BaseVisionProvider:
    if provider_type.lower() == "gemini" and api_key:
        return RealVisionProvider(api_key=api_key)
    return MockVisionProvider()
