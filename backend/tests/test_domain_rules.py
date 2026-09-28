import pytest
from app.models.vehicle import Vehicle, RarityTier
from app.models.encounter import UserCollection, Encounter
from app.services.rarity_service import RarityCalculator
from app.services.progression_service import ProgressionService
from app.services.ai_identification_service import MockVisionProvider
from app.services.collection_service import CollectionService
from app.schemas.identification import ConfirmDiscoveryRequest

def test_rarity_calculation():
    """Verify empirical rarity scoring produces expected tiers."""
    # Ultra-limited McLaren F1 (106 units) should be LEGENDARY or MYTHIC
    score, tier, explanation = RarityCalculator.calculate_rarity_score(
        production_volume=106,
        estimated_surviving=102,
        start_year=1992,
        regional_prevalence="Pinnacle Collector Unicorn",
        is_homologation_or_special=True,
        horsepower=618
    )
    assert tier in [RarityTier.LEGENDARY.value, RarityTier.MYTHIC.value]
    assert score >= 75.0
    assert "Ultra-limited" in explanation or "limited" in explanation

    # Mass volume Maruti Swift (2,500,000 units) should be COMMON
    swift_score, swift_tier, _ = RarityCalculator.calculate_rarity_score(
        production_volume=2500000,
        estimated_surviving=2400000,
        start_year=2018,
        regional_prevalence="Ubiquitous Daily Driver",
        is_homologation_or_special=False,
        horsepower=89
    )
    assert swift_tier == RarityTier.COMMON.value
    assert swift_score < 30.0

def test_xp_calculation():
    """Verify XP rewards scale by tier and duplicate captures reward standard 25 XP."""
    common_xp = RarityCalculator.get_discovery_xp(RarityTier.COMMON.value, is_duplicate=False)
    epic_xp = RarityCalculator.get_discovery_xp(RarityTier.EPIC.value, is_duplicate=False)
    dup_xp = RarityCalculator.get_discovery_xp(RarityTier.EPIC.value, is_duplicate=True)

    assert epic_xp > common_xp
    assert dup_xp == 25

    # Progression curve
    lvl1 = ProgressionService.calculate_level_from_total_xp(0)
    assert lvl1[0] == 1 # level 1
    assert lvl1[4] == "Novice Spotter"

    lvl5 = ProgressionService.calculate_level_from_total_xp(1000)
    assert lvl5[0] > 1

def test_vehicle_lookup(db_session):
    """Verify vehicles are populated with hierarchical relationships and specs."""
    porsche = db_session.query(Vehicle).filter(Vehicle.id == "veh_porsche_992_gt3").first()
    assert porsche is not None
    assert porsche.make == "Porsche"
    assert porsche.specifications is not None
    assert porsche.specifications.horsepower == 502
    assert porsche.rarity is not None
    assert porsche.rarity.rarity_tier == "EPIC"
    assert len(porsche.lores) > 0
    assert porsche.lores[0].nickname == "The Swan Neck"

def test_low_confidence_ai_handling(db_session):
    """Verify AI provider returns uncertainty flag and alternative candidate suggestions when low confidence."""
    provider = MockVisionProvider()
    resp = provider.identify_vehicle(db_session, force_low_confidence=True)
    
    assert resp.is_low_confidence is True
    assert resp.confidence < 0.70
    assert len(resp.alternatives) > 0
    assert "uncertainty" in resp.message.lower() or "confirm" in resp.message.lower()

def test_collection_updates_and_duplicate_detection(db_session):
    """Verify first discovery sets up collection item, duplicate adds to sequence and awards +25 XP."""
    test_user_id = "test_user_garage_1"
    # Ensure user exists
    from app.models.user import User, UserProgression
    user = User(id=test_user_id, username="driver_one")
    db_session.add(user)
    prog = UserProgression(id="prog_driver_one", user_id=test_user_id, total_xp=0, current_level=1)
    db_session.add(prog)
    db_session.commit()

    # Capture 1: BMW M3 E46
    req1 = ConfirmDiscoveryRequest(
        vehicle_id="veh_bmw_m3_e46",
        city="Mysuru",
        state_region="Karnataka",
        country="India"
    )
    result1 = CollectionService.record_capture(db_session, test_user_id, req1)
    assert result1.is_new_discovery is True
    assert result1.encounter_sequence == 1
    assert result1.xp_gained == 75 # RARE new discovery XP
    assert result1.location_summary == "Mysuru, India"

    # Verify collection item
    col_item = db_session.query(UserCollection).filter(
        UserCollection.user_id == test_user_id,
        UserCollection.vehicle_id == "veh_bmw_m3_e46"
    ).first()
    assert col_item is not None
    assert col_item.total_encounters == 1

    # Capture 2 (Duplicate): BMW M3 E46 spotted again in Bengaluru
    req2 = ConfirmDiscoveryRequest(
        vehicle_id="veh_bmw_m3_e46",
        city="Bengaluru",
        state_region="Karnataka",
        country="India"
    )
    result2 = CollectionService.record_capture(db_session, test_user_id, req2)
    assert result2.is_new_discovery is False
    assert result2.encounter_sequence == 2
    assert result2.xp_gained == 25 # Duplicate XP rule
    assert col_item.total_encounters == 2

def test_achievement_unlocking(db_session):
    """Verify first capture unlocks the FIRST_CAPTURE achievement."""
    test_user_id = "test_user_achiever"
    from app.models.user import User, UserProgression
    user = User(id=test_user_id, username="achiever_one")
    db_session.add(user)
    prog = UserProgression(id="prog_achiever", user_id=test_user_id, total_xp=0, current_level=1)
    db_session.add(prog)
    db_session.commit()

    req = ConfirmDiscoveryRequest(
        vehicle_id="veh_porsche_992_gt3",
        city="Munich",
        country="Germany"
    )
    result = CollectionService.record_capture(db_session, test_user_id, req)
    
    # Should have unlocked FIRST_CAPTURE and EPIC_ENCOUNTER
    unlocked_codes = [a.code for a in result.unlocked_achievements]
    assert "FIRST_CAPTURE" in unlocked_codes
    assert "EPIC_ENCOUNTER" in unlocked_codes
