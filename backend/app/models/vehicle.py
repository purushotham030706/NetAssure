import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
import enum
from app.db.session import Base

class NicknameType(str, enum.Enum):
    DOCUMENTED = "DOCUMENTED"
    COMMUNITY = "COMMUNITY"

class RarityTier(str, enum.Enum):
    COMMON = "COMMON"
    UNCOMMON = "UNCOMMON"
    RARE = "RARE"
    EPIC = "EPIC"
    LEGENDARY = "LEGENDARY"
    MYTHIC = "MYTHIC"


class Manufacturer(Base):
    __tablename__ = "manufacturers"

    id = Column(String(36), primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    country = Column(String(100), nullable=False, index=True)
    founded_year = Column(Integer, nullable=True)
    logo_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    models = relationship("CarModel", back_populates="manufacturer", cascade="all, delete-orphan")


class CarModel(Base):
    __tablename__ = "models"

    id = Column(String(36), primary_key=True, index=True)
    manufacturer_id = Column(String(36), ForeignKey("manufacturers.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False, index=True)
    body_type = Column(String(50), nullable=True)  # Coupe, Sedan, Hatchback, SUV, Targa, etc.
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    manufacturer = relationship("Manufacturer", back_populates="models")
    generations = relationship("Generation", back_populates="car_model", cascade="all, delete-orphan")


class Generation(Base):
    __tablename__ = "generations"

    id = Column(String(36), primary_key=True, index=True)
    model_id = Column(String(36), ForeignKey("models.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False)  # e.g., "E46", "992", "R32", "MK4"
    internal_code = Column(String(50), nullable=True)
    start_year = Column(Integer, nullable=False)
    end_year = Column(Integer, nullable=True) # None = Present
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    car_model = relationship("CarModel", back_populates="generations")
    variants = relationship("Variant", back_populates="generation", cascade="all, delete-orphan")


class Variant(Base):
    __tablename__ = "variants"

    id = Column(String(36), primary_key=True, index=True)
    generation_id = Column(String(36), ForeignKey("generations.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False)  # e.g., "GT3", "CSL", "V-Spec II", "Z-Tune", "Base"
    market_region = Column(String(100), default="Global")
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    generation = relationship("Generation", back_populates="variants")
    vehicles = relationship("Vehicle", back_populates="variant", cascade="all, delete-orphan")


class Vehicle(Base):
    """
    Core collectible entity tying together Make -> Model -> Generation -> Variant.
    """
    __tablename__ = "vehicles"

    id = Column(String(36), primary_key=True, index=True)
    variant_id = Column(String(36), ForeignKey("variants.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Denormalized fields for high-speed indexing, search & presentation
    make = Column(String(100), nullable=False, index=True)
    model_name = Column(String(100), nullable=False, index=True)
    display_name = Column(String(200), nullable=False, index=True) # e.g., "Porsche 911 GT3 (992)"
    year_range = Column(String(50), nullable=False) # e.g., "2021–Present"
    primary_image_url = Column(String(500), nullable=True)
    hero_badge = Column(String(50), nullable=True) # e.g., "TRACK WEAPON", "JDM ICON", "HOT HATCH"
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    variant = relationship("Variant", back_populates="vehicles")
    specifications = relationship("VehicleSpecification", back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    rarity = relationship("VehicleRarity", back_populates="vehicle", uselist=False, cascade="all, delete-orphan")
    lores = relationship("VehicleLore", back_populates="vehicle", cascade="all, delete-orphan")
    encounters = relationship("Encounter", back_populates="vehicle")
    collection_items = relationship("UserCollection", back_populates="vehicle")


class VehicleSpecification(Base):
    __tablename__ = "vehicle_specifications"

    id = Column(String(36), primary_key=True, index=True)
    vehicle_id = Column(String(36), ForeignKey("vehicles.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    engine_type = Column(String(100), nullable=False)  # e.g., "4.0L Naturally Aspirated Flat-6", "Inline-6 Twin-Turbo"
    displacement_cc = Column(Integer, nullable=True)   # e.g., 3996
    displacement_liters = Column(Float, nullable=True) # e.g., 4.0
    cylinders = Column(Integer, nullable=True)         # e.g., 6
    cylinder_config = Column(String(50), nullable=True) # Boxer/Flat, Inline, V, W, Rotary
    aspiration = Column(String(50), nullable=False)    # Naturally Aspirated, Turbocharged, Twin-Turbo, Supercharged, Electric
    horsepower = Column(Integer, nullable=False)       # e.g., 502
    torque_nm = Column(Integer, nullable=True)         # e.g., 470
    transmission = Column(String(100), nullable=False) # e.g., "7-Speed Dual-Clutch (PDK) / 6-Speed Manual"
    drivetrain = Column(String(50), nullable=False)    # RWD, AWD, FWD, 4WD
    curb_weight_kg = Column(Integer, nullable=True)    # e.g., 1418
    zero_to_hundred_kmh = Column(Float, nullable=True) # e.g., 3.4
    top_speed_kmh = Column(Integer, nullable=True)     # e.g., 318
    fuel_type = Column(String(50), default="Gasoline") # Gasoline, Diesel, Hybrid, Electric
    is_authoritative = Column(Boolean, default=True)   # Distinguishes verified manufacturer specs vs estimated demo
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    vehicle = relationship("Vehicle", back_populates="specifications")


class VehicleRarity(Base):
    __tablename__ = "vehicle_rarity"

    id = Column(String(36), primary_key=True, index=True)
    vehicle_id = Column(String(36), ForeignKey("vehicles.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    rarity_tier = Column(String(50), nullable=False, index=True) # COMMON, UNCOMMON, RARE, EPIC, LEGENDARY, MYTHIC
    rarity_score = Column(Float, default=50.0, nullable=False)   # 0 to 100 calculated score
    production_volume = Column(Integer, nullable=True)           # e.g., 1383 for E46 CSL, or 1000000+ for Swift
    estimated_surviving = Column(Integer, nullable=True)
    regional_prevalence = Column(String(50), default="Global")   # High, Moderate, Scarce, Ultra-Scarce
    market_tier = Column(String(50), nullable=True)              # Mass Market, Premium Enthusiast, Supercar, Collector Holy Grail
    calculation_notes = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow, nullable=False)

    vehicle = relationship("Vehicle", back_populates="rarity")


class VehicleLore(Base):
    __tablename__ = "vehicle_lore"

    id = Column(String(36), primary_key=True, index=True)
    vehicle_id = Column(String(36), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    
    nickname = Column(String(100), nullable=True)
    nickname_type = Column(String(50), default=NicknameType.COMMUNITY.value, nullable=False) # DOCUMENTED or COMMUNITY
    historical_overview = Column(Text, nullable=True)
    motorsport_heritage = Column(Text, nullable=True)
    cultural_significance = Column(Text, nullable=True)
    interesting_trivia = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    vehicle = relationship("Vehicle", back_populates="lores")
