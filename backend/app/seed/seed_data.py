"""
Database Seeding Script for ROVE.
Populates manufacturers, models, generations, variants, vehicles, specs, rarity, and lore.
Spans Indian, Japanese, German, American, Italian, British, and Korean automobiles
ranging from Common everyday street cars to Legendary holy grails.
"""

import uuid
from sqlalchemy.orm import Session
from app.models.user import User, UserProgression
from app.models.vehicle import (
    Manufacturer, CarModel, Generation, Variant, Vehicle,
    VehicleSpecification, VehicleRarity, VehicleLore, NicknameType
)
from app.models.achievement import Achievement
from app.services.rarity_service import RarityCalculator

DEMO_USER_ID = "usr_rove_demo_pilot"

def seed_database(db: Session):
    # 1. Create or ensure Demo User
    demo_user = db.query(User).filter(User.id == DEMO_USER_ID).first()
    if not demo_user:
        demo_user = User(
            id=DEMO_USER_ID,
            username="rove_spotter",
            email="spotter@rove.app"
        )
        db.add(demo_user)
        db.flush()

        progression = UserProgression(
            id="prog_demo_user",
            user_id=demo_user.id,
            current_level=3,
            current_xp=45,
            total_xp=245,
            title="Street Scout"
        )
        db.add(progression)
        db.flush()

    # 2. Seed Achievements
    achievements_data = [
        {
            "code": "FIRST_CAPTURE",
            "title": "First Capture",
            "description": "Spot and catalog your very first automobile.",
            "category": "COLLECTION",
            "icon": "Camera",
            "required_count": 1,
            "xp_reward": 50,
            "rarity_tier": "COMMON",
        },
        {
            "code": "GETTING_STARTED",
            "title": "Getting Started",
            "description": "Assemble 5 unique vehicles in your personal garage.",
            "category": "COLLECTION",
            "icon": "Trophy",
            "required_count": 5,
            "xp_reward": 100,
            "rarity_tier": "UNCOMMON",
        },
        {
            "code": "STREET_COLLECTOR",
            "title": "Street Collector",
            "description": "Discover 20 distinct automotive species out in the wild.",
            "category": "COLLECTION",
            "icon": "Award",
            "required_count": 20,
            "xp_reward": 250,
            "rarity_tier": "RARE",
        },
        {
            "code": "RARE_SIGHT",
            "title": "Rare Sight",
            "description": "Encounter your first verified RARE tier vehicle.",
            "category": "RARITY",
            "icon": "Sparkles",
            "required_count": 1,
            "xp_reward": 100,
            "rarity_tier": "RARE",
        },
        {
            "code": "EPIC_ENCOUNTER",
            "title": "Apex Encounter",
            "description": "Catalog your first EPIC tier high-performance icon.",
            "category": "RARITY",
            "icon": "Flame",
            "required_count": 1,
            "xp_reward": 200,
            "rarity_tier": "EPIC",
        },
        {
            "code": "LEGENDARY_FIND",
            "title": "Legendary Find",
            "description": "Cross paths with a LEGENDARY holy grail hypercar or homologation unicorn.",
            "category": "RARITY",
            "icon": "Crown",
            "required_count": 1,
            "xp_reward": 500,
            "rarity_tier": "LEGENDARY",
        },
        {
            "code": "BMW_COLLECTOR",
            "title": "Bavarian Fleet",
            "description": "Catalog 2 distinct BMW performance or classic icons.",
            "category": "BRAND",
            "icon": "ShieldCheck",
            "required_count": 2,
            "xp_reward": 150,
            "rarity_tier": "RARE",
        },
        {
            "code": "JDM_HUNTER",
            "title": "Midnight Runner",
            "description": "Capture 3 Japanese performance legends.",
            "category": "REGIONAL",
            "icon": "Compass",
            "required_count": 3,
            "xp_reward": 200,
            "rarity_tier": "EPIC",
        },
        {
            "code": "HOT_HATCH",
            "title": "Pocket Rocket",
            "description": "Identify 2 performance hot hatches.",
            "category": "COLLECTION",
            "icon": "Zap",
            "required_count": 2,
            "xp_reward": 100,
            "rarity_tier": "UNCOMMON",
        },
        {
            "code": "ROAD_TRIP",
            "title": "Road Tripper",
            "description": "Discover cars across 2 distinct cities or regions.",
            "category": "EXPLORATION",
            "icon": "MapPin",
            "required_count": 2,
            "xp_reward": 150,
            "rarity_tier": "RARE",
        },
        {
            "code": "GENERATION_HUNTER",
            "title": "Lineage Tracker",
            "description": "Capture multiple generations of the same nameplate.",
            "category": "COLLECTION",
            "icon": "GitFork",
            "required_count": 2,
            "xp_reward": 200,
            "rarity_tier": "EPIC",
        },
    ]

    for item in achievements_data:
        existing = db.query(Achievement).filter(Achievement.code == item["code"]).first()
        if not existing:
            ach = Achievement(
                id=f"ach_{item['code'].lower()}",
                code=item["code"],
                title=item["title"],
                description=item["description"],
                category=item["category"],
                icon=item["icon"],
                required_count=item["required_count"],
                xp_reward=item["xp_reward"],
                rarity_tier=item["rarity_tier"],
                is_secret=False
            )
            db.add(ach)

    # 3. Seed Automotive Data Tree
    cars_data = [
        # --- GERMAN: PORSCHE 911 GT3 (992) [EPIC] ---
        {
            "manufacturer": {"name": "Porsche", "country": "Germany", "founded_year": 1931},
            "model": {"name": "911", "body_type": "Coupe"},
            "generation": {"name": "992", "internal_code": "992.1", "start_year": 2021, "end_year": None},
            "variant": {"name": "GT3", "market_region": "Global"},
            "vehicle": {
                "id": "veh_porsche_992_gt3",
                "display_name": "Porsche 911 GT3 (992)",
                "year_range": "2021–Present",
                "primary_image_url": "https://images.unsplash.com/photo-1614162692292-7ac56d7f7f1e?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "TRACK WEAPON"
            },
            "specs": {
                "engine_type": "4.0L Naturally Aspirated Flat-6 (MA275)",
                "displacement_cc": 3996,
                "displacement_liters": 4.0,
                "cylinders": 6,
                "cylinder_config": "Boxer / Flat",
                "aspiration": "Naturally Aspirated",
                "horsepower": 502,
                "torque_nm": 470,
                "transmission": "7-Speed PDK Dual-Clutch / 6-Speed Manual",
                "drivetrain": "RWD",
                "curb_weight_kg": 1418,
                "zero_to_hundred_kmh": 3.4,
                "top_speed_kmh": 318,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 12000,
                "estimated_surviving": 11800,
                "regional_prevalence": "Selective Dealer Allocation",
                "market_tier": "High-Performance Track Weapon",
                "is_homologation": True,
            },
            "lore": [
                {
                    "nickname": "The Swan Neck",
                    "nickname_type": NicknameType.COMMUNITY.value,
                    "historical_overview": "Introduced for the 992 generation, featuring an authentic motorsport double-wishbone front axle derived from the 911 RSR racing car.",
                    "motorsport_heritage": "Nürburgring Nordschleife lap time of 6:59.927 minutes, breaking the sub-7-minute threshold on Michelin Pilot Sport Cup 2 R tires.",
                    "cultural_significance": "Celebrated by enthusiasts worldwide as one of the last remaining high-revving 9,000 RPM naturally aspirated road-legal supercars.",
                    "interesting_trivia": "The swan-neck top-mount rear wing creates clean airflow on the lower wing surface where most aerodynamic downforce is generated."
                }
            ]
        },

        # --- GERMAN: BMW M3 E46 [RARE] ---
        {
            "manufacturer": {"name": "BMW", "country": "Germany", "founded_year": 1916},
            "model": {"name": "M3", "body_type": "Coupe"},
            "generation": {"name": "E46", "internal_code": "E46/2S", "start_year": 2000, "end_year": 2006},
            "variant": {"name": "M3 Coupe", "market_region": "Global"},
            "vehicle": {
                "id": "veh_bmw_m3_e46",
                "display_name": "BMW M3 E46",
                "year_range": "2000–2006",
                "primary_image_url": "https://images.unsplash.com/photo-1555353540-64580b51c258?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "BAVARIAN ICON"
            },
            "specs": {
                "engine_type": "3.2L High-Revving S54B32 Inline-6",
                "displacement_cc": 3246,
                "displacement_liters": 3.2,
                "cylinders": 6,
                "cylinder_config": "Inline",
                "aspiration": "Naturally Aspirated",
                "horsepower": 338,
                "torque_nm": 365,
                "transmission": "6-Speed Getrag Manual / 6-Speed SMG II",
                "drivetrain": "RWD",
                "curb_weight_kg": 1570,
                "zero_to_hundred_kmh": 5.1,
                "top_speed_kmh": 250,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 56133,
                "estimated_surviving": 32000,
                "regional_prevalence": "Enthusiast Modern Classic",
                "market_tier": "Bavarian Motorsport Heritage",
                "is_homologation": False,
            },
            "lore": [
                {
                    "nickname": "The Silver Arrow of Munich",
                    "nickname_type": NicknameType.COMMUNITY.value,
                    "historical_overview": "Widely regarded by automotive journalists as the zenith of BMW M engineering, pairing individual throttle bodies with hydraulic rack steering.",
                    "motorsport_heritage": "Formed the homologation backbone for the legendary M3 GTR V8 that dominated the American Le Mans Series (ALMS).",
                    "cultural_significance": "Achieved legendary status as the hero cover car of Need for Speed: Most Wanted (2005).",
                    "interesting_trivia": "The S54 engine's piston speed at its 8,000 RPM redline was comparable to contemporary Formula One engines."
                }
            ]
        },

        # --- GERMAN: BMW Z3 M COUPE [RARE / EPIC] ---
        {
            "manufacturer": {"name": "BMW", "country": "Germany", "founded_year": 1916},
            "model": {"name": "Z3", "body_type": "Coupe Shooting Brake"},
            "generation": {"name": "E36/8", "internal_code": "E36/8", "start_year": 1998, "end_year": 2002},
            "variant": {"name": "M Coupe", "market_region": "Global"},
            "vehicle": {
                "id": "veh_bmw_z3_m_coupe",
                "display_name": "BMW Z3 M Coupe",
                "year_range": "1998–2002",
                "primary_image_url": "https://images.unsplash.com/photo-1580273916550-e323be2ae537?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "CULT CLASSIC"
            },
            "specs": {
                "engine_type": "3.2L S54 Inline-6",
                "displacement_cc": 3246,
                "displacement_liters": 3.2,
                "cylinders": 6,
                "cylinder_config": "Inline",
                "aspiration": "Naturally Aspirated",
                "horsepower": 321,
                "torque_nm": 350,
                "transmission": "5-Speed Manual ZF",
                "drivetrain": "RWD",
                "curb_weight_kg": 1420,
                "zero_to_hundred_kmh": 5.3,
                "top_speed_kmh": 250,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 6291,
                "estimated_surviving": 4500,
                "regional_prevalence": "Scarce Collector Spec",
                "market_tier": "Cult Shooting Brake",
                "is_homologation": False,
            },
            "lore": [
                {
                    "nickname": "Clown Shoe",
                    "nickname_type": NicknameType.COMMUNITY.value,
                    "historical_overview": "Developed as an underground skunkworks project by passionate BMW engineers under Burkhard Göschel to dramatically stiffen the Z3 roadster chassis.",
                    "motorsport_heritage": "Chassis torsional rigidity was 2.7 times stiffer than the convertible counterpart, transforming it into an unforgiving track purist tool.",
                    "cultural_significance": "Affectionately dubbed the 'Clown Shoe' in North America and 'Turnschuh' (sneaker) in Germany due to its idiosyncratic shooting-brake proportions.",
                    "interesting_trivia": "The management initially resisted producing it, but engineers demonstrated it could be built on existing tooling with minimal investment."
                }
            ]
        },

        # --- GERMAN: BMW 3.0 CSL [EPIC / LEGENDARY] ---
        {
            "manufacturer": {"name": "BMW", "country": "Germany", "founded_year": 1916},
            "model": {"name": "CSL", "body_type": "Coupe"},
            "generation": {"name": "E9", "internal_code": "E9 CSL", "start_year": 1971, "end_year": 1975},
            "variant": {"name": "3.0 CSL", "market_region": "Europe"},
            "vehicle": {
                "id": "veh_bmw_30_csl",
                "display_name": "BMW 3.0 CSL",
                "year_range": "1971–1975",
                "primary_image_url": "https://images.unsplash.com/photo-1617814076367-b759c7d7e738?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "MOTORSPORT GENESIS"
            },
            "specs": {
                "engine_type": "3.2L M30 Inline-6 Bosch D-Jetronic",
                "displacement_cc": 3153,
                "displacement_liters": 3.2,
                "cylinders": 6,
                "cylinder_config": "Inline",
                "aspiration": "Naturally Aspirated",
                "horsepower": 206,
                "torque_nm": 286,
                "transmission": "4-Speed Getrag Manual",
                "drivetrain": "RWD",
                "curb_weight_kg": 1165,
                "zero_to_hundred_kmh": 6.9,
                "top_speed_kmh": 220,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 1265,
                "estimated_surviving": 700,
                "regional_prevalence": "Ultra-Scarce Historic Classic",
                "market_tier": "Collector Holy Grail",
                "is_homologation": True,
            },
            "lore": [
                {
                    "nickname": "Batmobile",
                    "nickname_type": NicknameType.DOCUMENTED.value,
                    "historical_overview": "Built by BMW Motorsport GmbH as a homologation special to compete in the European Touring Car Championship, introducing the iconic M tricolor stripes.",
                    "motorsport_heritage": "Won the European Touring Car Championship in 1973, and continuously from 1975 to 1979.",
                    "cultural_significance": "Formed the canvas for the very first BMW Art Cars painted by Alexander Calder and Frank Stella in 1975-1976.",
                    "interesting_trivia": "The massive rear aerodynamic wing was illegal on German roads, so BMW delivered it inside the trunk for owners to bolt on themselves at race tracks."
                }
            ]
        },

        # --- JAPANESE: NISSAN SKYLINE GT-R R32 [RARE / EPIC] ---
        {
            "manufacturer": {"name": "Nissan", "country": "Japan", "founded_year": 1933},
            "model": {"name": "Skyline", "body_type": "Coupe"},
            "generation": {"name": "R32", "internal_code": "BNR32", "start_year": 1989, "end_year": 1994},
            "variant": {"name": "GT-R", "market_region": "Japan (JDM)"},
            "vehicle": {
                "id": "veh_nissan_skyline_r32",
                "display_name": "Nissan Skyline GT-R (R32)",
                "year_range": "1989–1994",
                "primary_image_url": "https://images.unsplash.com/photo-1618843479313-40f8afb4b4d8?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "JDM GODZILLA"
            },
            "specs": {
                "engine_type": "2.6L RB26DETT Twin-Turbo Inline-6",
                "displacement_cc": 2568,
                "displacement_liters": 2.6,
                "cylinders": 6,
                "cylinder_config": "Inline",
                "aspiration": "Twin-Turbocharged",
                "horsepower": 276,
                "torque_nm": 353,
                "transmission": "5-Speed Manual",
                "drivetrain": "ATTESA E-TS All-Wheel Drive",
                "curb_weight_kg": 1430,
                "zero_to_hundred_kmh": 5.4,
                "top_speed_kmh": 251,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 43937,
                "estimated_surviving": 25000,
                "regional_prevalence": "JDM Exclusivity / Global Import",
                "market_tier": "Motorsport Royalty",
                "is_homologation": True,
            },
            "lore": [
                {
                    "nickname": "Godzilla",
                    "nickname_type": NicknameType.DOCUMENTED.value,
                    "historical_overview": "Engineered from day one specifically to dominate Group A touring car racing with all-wheel-drive traction and electronically controlled torque vectoring.",
                    "motorsport_heritage": "Won 29 out of 29 races in the Japanese Touring Car Championship and crushed the Australian Touring Car Championship.",
                    "cultural_significance": "Australian magazine Wheels christened it 'Godzilla: The Monster from Japan' in July 1989 after it annihilated local V8 competition.",
                    "interesting_trivia": "The RB26 cast iron block was engineered to withstand over 600 HP in racing trim, far beyond the official Japanese gentleman's agreement limit of 276 HP."
                }
            ]
        },

        # --- BRITISH / MONSTER: McLAREN F1 [LEGENDARY] ---
        {
            "manufacturer": {"name": "McLaren", "country": "United Kingdom", "founded_year": 1963},
            "model": {"name": "F1", "body_type": "Coupe"},
            "generation": {"name": "XP/Road", "internal_code": "F1", "start_year": 1992, "end_year": 1998},
            "variant": {"name": "Standard Road Car", "market_region": "Global"},
            "vehicle": {
                "id": "veh_mclaren_f1",
                "display_name": "McLaren F1",
                "year_range": "1992–1998",
                "primary_image_url": "https://images.unsplash.com/photo-1542282088-72c9c27ed0cd?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "HOLY GRAIL"
            },
            "specs": {
                "engine_type": "6.1L BMW S70/2 60° V12",
                "displacement_cc": 6064,
                "displacement_liters": 6.1,
                "cylinders": 12,
                "cylinder_config": "V",
                "aspiration": "Naturally Aspirated",
                "horsepower": 618,
                "torque_nm": 650,
                "transmission": "6-Speed Transverse Manual",
                "drivetrain": "RWD",
                "curb_weight_kg": 1138,
                "zero_to_hundred_kmh": 3.2,
                "top_speed_kmh": 386,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 106,
                "estimated_surviving": 102,
                "regional_prevalence": "Pinnacle Collector Unicorn",
                "market_tier": "Collector Holy Grail ($20M+)",
                "is_homologation": True,
            },
            "lore": [
                {
                    "nickname": "Gordon Murray's Masterpiece",
                    "nickname_type": NicknameType.DOCUMENTED.value,
                    "historical_overview": "Designed by Gordon Murray as the ultimate purest driver's car with zero compromises, featuring central driver seating and carbon-fiber monocoque chassis.",
                    "motorsport_heritage": "Won the 1995 24 Hours of Le Mans outright on its very first attempt against bespoke racing prototypes.",
                    "cultural_significance": "Remains the fastest naturally aspirated production car ever built in human history (386.4 km/h record set at Ehra-Lessien).",
                    "interesting_trivia": "The engine bay is lined with pure 24-karat gold foil because gold is the most thermally reflective material known for heat management."
                }
            ]
        },

        # --- INDIAN STREET STALWART: MARUTI SUZUKI SWIFT [COMMON] ---
        {
            "manufacturer": {"name": "Maruti Suzuki", "country": "India", "founded_year": 1981},
            "model": {"name": "Swift", "body_type": "Hatchback"},
            "generation": {"name": "3rd Generation", "internal_code": "A2L", "start_year": 2018, "end_year": 2024},
            "variant": {"name": "ZXi+", "market_region": "India"},
            "vehicle": {
                "id": "veh_maruti_swift_gen3",
                "display_name": "Maruti Suzuki Swift ZXi+",
                "year_range": "2018–2024",
                "primary_image_url": "https://images.unsplash.com/photo-1549399542-7e3f8b79c341?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "STREET RULER"
            },
            "specs": {
                "engine_type": "1.2L K-Series K12M 4-Cylinder VVT",
                "displacement_cc": 1197,
                "displacement_liters": 1.2,
                "cylinders": 4,
                "cylinder_config": "Inline",
                "aspiration": "Naturally Aspirated",
                "horsepower": 89,
                "torque_nm": 113,
                "transmission": "5-Speed Manual / 5-Speed AGS",
                "drivetrain": "FWD",
                "curb_weight_kg": 880,
                "zero_to_hundred_kmh": 11.6,
                "top_speed_kmh": 165,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 2500000,
                "estimated_surviving": 2400000,
                "regional_prevalence": "Ubiquitous Daily Driver",
                "market_tier": "Mass Market Champion",
                "is_homologation": False,
            },
            "lore": [
                {
                    "nickname": "Pocket Swift",
                    "nickname_type": NicknameType.COMMUNITY.value,
                    "historical_overview": "The backbone of modern Indian car culture since its revolutionary 2005 launch, combining European styling with bulletproof reliability.",
                    "motorsport_heritage": "A mainstay of Indian National Rally Championship (INRC) privateer classes and grassroots gymkhana events.",
                    "cultural_significance": "One of the most modified enthusiast platforms in India, spawning vibrant Swift tuning clubs across Kerala, Karnataka, and Punjab.",
                    "interesting_trivia": "The Heartect platform architecture trimmed over 85 kg while improving structural torsional rigidity."
                }
            ]
        },

        # --- INDIAN OFF-ROAD ADVENTURE: MAHINDRA THAR [UNCOMMON] ---
        {
            "manufacturer": {"name": "Mahindra", "country": "India", "founded_year": 1945},
            "model": {"name": "Thar", "body_type": "SUV 4x4"},
            "generation": {"name": "2nd Generation", "internal_code": "Thar 2.0", "start_year": 2020, "end_year": None},
            "variant": {"name": "LX 4x4 Hard Top", "market_region": "India"},
            "vehicle": {
                "id": "veh_mahindra_thar_gen2",
                "display_name": "Mahindra Thar LX 4x4",
                "year_range": "2020–Present",
                "primary_image_url": "https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "OFF-ROAD TITAN"
            },
            "specs": {
                "engine_type": "2.0L mStallion Turbo-Petrol / 2.2L mHawk CRDe Diesel",
                "displacement_cc": 1997,
                "displacement_liters": 2.0,
                "cylinders": 4,
                "cylinder_config": "Inline",
                "aspiration": "Turbocharged",
                "horsepower": 150,
                "torque_nm": 320,
                "transmission": "6-Speed Torque Converter Automatic / 6-Speed Manual",
                "drivetrain": "Shift-on-the-fly 4WD with Low Range",
                "curb_weight_kg": 1750,
                "zero_to_hundred_kmh": 10.2,
                "top_speed_kmh": 155,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 180000,
                "estimated_surviving": 178000,
                "regional_prevalence": "Popular Adventure 4x4",
                "market_tier": "Rugged Adventure Icon",
                "is_homologation": False,
            },
            "lore": [
                {
                    "nickname": "Desi Wrangler",
                    "nickname_type": NicknameType.COMMUNITY.value,
                    "historical_overview": "Direct descendant of Mahindra's licensed Jeep CJ-3B builds dating back to 1949, reimagined into a civilized daily driver in 2020.",
                    "motorsport_heritage": "Regular victor at Rainforest Challenge India (RFC) and the Mahindra Great Escape expeditions across the Western Ghats.",
                    "cultural_significance": "A cultural status symbol in Indian youth and adventure communities, capable of tackling deep Himalayan passes with ease.",
                    "interesting_trivia": "The first vehicle of the 2020 generation was auctioned for charity and fetched an astounding 1.11 Crore INR."
                }
            ]
        },

        # --- ITALIAN SUPERCAR: FERRARI 458 ITALIA [EPIC] ---
        {
            "manufacturer": {"name": "Ferrari", "country": "Italy", "founded_year": 1939},
            "model": {"name": "458", "body_type": "Coupe"},
            "generation": {"name": "Italia", "internal_code": "F142", "start_year": 2009, "end_year": 2015},
            "variant": {"name": "Italia", "market_region": "Global"},
            "vehicle": {
                "id": "veh_ferrari_458_italia",
                "display_name": "Ferrari 458 Italia",
                "year_range": "2009–2015",
                "primary_image_url": "https://images.unsplash.com/photo-1583121274602-3e2820c69888?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "V8 SCREAMER"
            },
            "specs": {
                "engine_type": "4.5L Flat-Plane Crank F136 V8",
                "displacement_cc": 4497,
                "displacement_liters": 4.5,
                "cylinders": 8,
                "cylinder_config": "V",
                "aspiration": "Naturally Aspirated",
                "horsepower": 562,
                "torque_nm": 540,
                "transmission": "7-Speed Dual-Clutch Getrag",
                "drivetrain": "RWD",
                "curb_weight_kg": 1485,
                "zero_to_hundred_kmh": 3.4,
                "top_speed_kmh": 325,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 15000,
                "estimated_surviving": 14200,
                "regional_prevalence": "Maranello Exotic",
                "market_tier": "Naturally Aspirated Peak",
                "is_homologation": False,
            },
            "lore": [
                {
                    "nickname": "The Last Pure V8",
                    "nickname_type": NicknameType.COMMUNITY.value,
                    "historical_overview": "The final naturally aspirated mid-engine V8 supercar to ever roll out of Ferrari's Maranello factory before turbocharging took over.",
                    "motorsport_heritage": "Developed with direct input from 7-time Formula One World Champion Michael Schumacher.",
                    "cultural_significance": "Won 2011 World Performance Car of the Year, celebrated for its 9,000 RPM symphonic engine note.",
                    "interesting_trivia": "The small aeroelastic winglets in the front grille deform downward at high speed to reduce aerodynamic drag."
                }
            ]
        },

        # --- AMERICAN MUSCLE: FORD MUSTANG GT FASTBACK [UNCOMMON] ---
        {
            "manufacturer": {"name": "Ford", "country": "United States", "founded_year": 1903},
            "model": {"name": "Mustang", "body_type": "Fastback Coupe"},
            "generation": {"name": "S550", "internal_code": "S550", "start_year": 2015, "end_year": 2023},
            "variant": {"name": "GT Fastback", "market_region": "Global"},
            "vehicle": {
                "id": "veh_ford_mustang_gt_s550",
                "display_name": "Ford Mustang GT (S550)",
                "year_range": "2015–2023",
                "primary_image_url": "https://images.unsplash.com/photo-1584345604476-8ec5e12e42dd?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "V8 MUSCLE"
            },
            "specs": {
                "engine_type": "5.0L Coyote Gen 3 V8",
                "displacement_cc": 5038,
                "displacement_liters": 5.0,
                "cylinders": 8,
                "cylinder_config": "V",
                "aspiration": "Naturally Aspirated",
                "horsepower": 460,
                "torque_nm": 569,
                "transmission": "6-Speed Getrag MT82 Manual / 10-Speed SelectShift",
                "drivetrain": "RWD",
                "curb_weight_kg": 1680,
                "zero_to_hundred_kmh": 4.3,
                "top_speed_kmh": 250,
                "fuel_type": "Gasoline",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 450000,
                "estimated_surviving": 420000,
                "regional_prevalence": "Global American Muscle",
                "market_tier": "Modern Muscle Icon",
                "is_homologation": False,
            },
            "lore": [
                {
                    "nickname": "Five-Point-Oh",
                    "nickname_type": NicknameType.DOCUMENTED.value,
                    "historical_overview": "The first Mustang generation engineered with independent rear suspension (IRS) and sold globally in factory right-hand drive configuration.",
                    "motorsport_heritage": "Competes in Supercars Championship (Australia), NASCAR Cup Series, and GT4 global championships.",
                    "cultural_significance": "World's best-selling sports coupe for multiple consecutive years, retaining the iconic dual-cowl dashboard and tri-bar taillights.",
                    "interesting_trivia": "Includes an electronic 'Line Lock' feature specifically engineered to warm up rear tires at drag strips."
                }
            ]
        },

        # --- KOREAN ELECTRIC REVOLUTION: HYUNDAI IONIQ 5 N [RARE] ---
        {
            "manufacturer": {"name": "Hyundai", "country": "South Korea", "founded_year": 1967},
            "model": {"name": "Ioniq 5", "body_type": "Performance Crossover"},
            "generation": {"name": "NE", "internal_code": "NE N", "start_year": 2024, "end_year": None},
            "variant": {"name": "N High-Performance", "market_region": "Global"},
            "vehicle": {
                "id": "veh_hyundai_ioniq_5_n",
                "display_name": "Hyundai Ioniq 5 N",
                "year_range": "2024–Present",
                "primary_image_url": "https://images.unsplash.com/photo-1617788138017-80ad40651399?auto=format&fit=crop&w=1200&q=80",
                "hero_badge": "ELECTRIC APEX"
            },
            "specs": {
                "engine_type": "Dual Permanent Magnet Synchronous Motors",
                "displacement_cc": None,
                "displacement_liters": None,
                "cylinders": None,
                "cylinder_config": "Dual Electric Motors",
                "aspiration": "Electric",
                "horsepower": 641,
                "torque_nm": 770,
                "transmission": "Single-Speed Reduction with N e-Shift Virtual 8-Speed",
                "drivetrain": "AWD with Variable Torque Distribution",
                "curb_weight_kg": 2230,
                "zero_to_hundred_kmh": 3.4,
                "top_speed_kmh": 260,
                "fuel_type": "Electric",
                "is_authoritative": True
            },
            "rarity_meta": {
                "production_volume": 8000,
                "estimated_surviving": 8000,
                "regional_prevalence": "Specialist Allocation",
                "market_tier": "Next-Gen Enthusiast EV",
                "is_homologation": False,
            },
            "lore": [
                {
                    "nickname": "Corner Rascal",
                    "nickname_type": NicknameType.COMMUNITY.value,
                    "historical_overview": "Engineered by Albert Biermann's N performance team at the Nürburgring to prove electric vehicles can deliver visceral driver engagement.",
                    "motorsport_heritage": "Conquered Pikes Peak International Hill Climb with a record-setting production electric SUV run.",
                    "cultural_significance": "Features virtual dual-clutch gear shifts with tactile engine braking and simulated pops-and-bangs exhaust acoustics.",
                    "interesting_trivia": "The N Drift Optimizer calculates corner angle and steering input in real time to hold sustained power-slides."
                }
            ]
        }
    ]

    for item in cars_data:
        # Check manufacturer
        m_data = item["manufacturer"]
        manufacturer = db.query(Manufacturer).filter(Manufacturer.name == m_data["name"]).first()
        if not manufacturer:
            manufacturer = Manufacturer(
                id=f"mfg_{m_data['name'].lower().replace(' ', '_')}",
                name=m_data["name"],
                country=m_data["country"],
                founded_year=m_data.get("founded_year")
            )
            db.add(manufacturer)
            db.flush()

        # Check Model
        mod_data = item["model"]
        model = db.query(CarModel).filter(CarModel.manufacturer_id == manufacturer.id, CarModel.name == mod_data["name"]).first()
        if not model:
            model = CarModel(
                id=f"mod_{manufacturer.id}_{mod_data['name'].lower().replace(' ', '_')}",
                manufacturer_id=manufacturer.id,
                name=mod_data["name"],
                body_type=mod_data.get("body_type")
            )
            db.add(model)
            db.flush()

        # Check Generation
        gen_data = item["generation"]
        generation = db.query(Generation).filter(Generation.model_id == model.id, Generation.name == gen_data["name"]).first()
        if not generation:
            generation = Generation(
                id=f"gen_{model.id}_{gen_data['name'].lower().replace(' ', '_')}",
                model_id=model.id,
                name=gen_data["name"],
                internal_code=gen_data.get("internal_code"),
                start_year=gen_data["start_year"],
                end_year=gen_data.get("end_year")
            )
            db.add(generation)
            db.flush()

        # Check Variant
        var_data = item["variant"]
        variant = db.query(Variant).filter(Variant.generation_id == generation.id, Variant.name == var_data["name"]).first()
        if not variant:
            variant = Variant(
                id=f"var_{generation.id}_{var_data['name'].lower().replace(' ', '_')}",
                generation_id=generation.id,
                name=var_data["name"],
                market_region=var_data.get("market_region", "Global")
            )
            db.add(variant)
            db.flush()

        # Check Vehicle
        veh_data = item["vehicle"]
        vehicle = db.query(Vehicle).filter(Vehicle.id == veh_data["id"]).first()
        if not vehicle:
            vehicle = Vehicle(
                id=veh_data["id"],
                variant_id=variant.id,
                make=manufacturer.name,
                model_name=model.name,
                display_name=veh_data["display_name"],
                year_range=veh_data["year_range"],
                primary_image_url=veh_data.get("primary_image_url"),
                hero_badge=veh_data.get("hero_badge"),
                is_active=True
            )
            db.add(vehicle)
            db.flush()

        # Check Specs
        specs_data = item["specs"]
        spec = db.query(VehicleSpecification).filter(VehicleSpecification.vehicle_id == vehicle.id).first()
        if not spec:
            spec = VehicleSpecification(
                id=f"spec_{vehicle.id}",
                vehicle_id=vehicle.id,
                engine_type=specs_data["engine_type"],
                displacement_cc=specs_data.get("displacement_cc"),
                displacement_liters=specs_data.get("displacement_liters"),
                cylinders=specs_data.get("cylinders"),
                cylinder_config=specs_data.get("cylinder_config"),
                aspiration=specs_data["aspiration"],
                horsepower=specs_data["horsepower"],
                torque_nm=specs_data.get("torque_nm"),
                transmission=specs_data["transmission"],
                drivetrain=specs_data["drivetrain"],
                curb_weight_kg=specs_data.get("curb_weight_kg"),
                zero_to_hundred_kmh=specs_data.get("zero_to_hundred_kmh"),
                top_speed_kmh=specs_data.get("top_speed_kmh"),
                fuel_type=specs_data.get("fuel_type", "Gasoline"),
                is_authoritative=specs_data.get("is_authoritative", True)
            )
            db.add(spec)

        # Calculate data-driven Rarity
        rarity_meta = item["rarity_meta"]
        score, tier, calc_notes = RarityCalculator.calculate_rarity_score(
            production_volume=rarity_meta.get("production_volume"),
            estimated_surviving=rarity_meta.get("estimated_surviving"),
            start_year=gen_data["start_year"],
            regional_prevalence=rarity_meta.get("regional_prevalence", "Global"),
            is_homologation_or_special=rarity_meta.get("is_homologation", False),
            horsepower=specs_data.get("horsepower")
        )

        rarity = db.query(VehicleRarity).filter(VehicleRarity.vehicle_id == vehicle.id).first()
        if not rarity:
            rarity = VehicleRarity(
                id=f"rar_{vehicle.id}",
                vehicle_id=vehicle.id,
                rarity_tier=tier,
                rarity_score=score,
                production_volume=rarity_meta.get("production_volume"),
                estimated_surviving=rarity_meta.get("estimated_surviving"),
                regional_prevalence=rarity_meta.get("regional_prevalence", "Global"),
                market_tier=rarity_meta.get("market_tier"),
                calculation_notes=calc_notes
            )
            db.add(rarity)

        # Check Lore
        for lore_data in item.get("lore", []):
            existing_lore = db.query(VehicleLore).filter(
                VehicleLore.vehicle_id == vehicle.id,
                VehicleLore.nickname == lore_data.get("nickname")
            ).first()
            if not existing_lore:
                lore = VehicleLore(
                    id=f"lore_{uuid.uuid4().hex[:12]}",
                    vehicle_id=vehicle.id,
                    nickname=lore_data.get("nickname"),
                    nickname_type=lore_data.get("nickname_type", NicknameType.COMMUNITY.value),
                    historical_overview=lore_data.get("historical_overview"),
                    motorsport_heritage=lore_data.get("motorsport_heritage"),
                    cultural_significance=lore_data.get("cultural_significance"),
                    interesting_trivia=lore_data.get("interesting_trivia")
                )
                db.add(lore)

    db.commit()
    print("Database seeding completed successfully!")
