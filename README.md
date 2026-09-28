# ROVE — Real-World Automotive Discovery & Collection

> **Working Title:** ROVE (Branding is fully centralized in `backend/app/core/branding.py` and `frontend/src/services/branding.ts` for rapid rebranding).

ROVE is a mobile-first automotive discovery and collection platform. Users spot vehicles in the physical world, capture them with optical computer vision, unveil data-driven rarity classifications, and curate an authentic digital garage while unlocking automotive achievements and learning genuine car lore.

---

## 🏎️ Core Gameplay & Product Loop

```mermaid
flowchart TD
    A[Open App & Camera HUD] --> B[Capture Vehicle / Target Reticle]
    B --> C[AI Multimodal / Silhouette Identification]
    C --> D{Confidence >= 70%?}
    D -- No --> E[Prompt User Confirmation / Alternative Candidates]
    D -- Yes --> F[Reveal Screen + Confetti Blast]
    E --> F
    F --> G[Data-Driven Rarity + Dynamic Glow]
    G --> H{In User Collection?}
    H -- No --> I[New Discovery Banner + Tier XP]
    H -- Yes --> J[Already Discovered Banner + 25 XP Repeat Bonus]
    I --> K[Store Encounter & Privacy-Approximate Location]
    J --> K
    K --> L[Evaluate Achievements & Progression Level-Up]
    L --> M[Inspect Full Specs, Nicknames & Heritage Lore]
    M --> N[View Collection Garage & Live Discovery Radar Map]
```

---

## 🏛️ System Architecture & Tech Stack

ROVE is built with an enterprise-grade, decoupled mobile architecture designed for high scalability:

- **Frontend:** React 19 + TypeScript + Vite + Tailwind CSS v4 + Lucide Icons + Leaflet (Dark Matter Carto tiles) + Canvas Confetti.
  - Mobile-first responsive shell optimized for mobile browsers, PWAs, or Capacitor / React Native wrappers.
  - Viewfinder with simulated exposure, targeting reticle, live camera stream support (`navigator.mediaDevices.getUserMedia`), and local image upload.
- **Backend:** FastAPI (Python 3.12+) with asynchronous lifespans and modular v1 REST endpoints.
- **Database:** PostgreSQL / PostGIS compatible via SQLAlchemy 2.0 ORM.
  - Defaults to local zero-dependency SQLite (`rove.db`) for instant turnkey demonstration out of the box.
  - Complete normalized schema: `users`, `manufacturers`, `models`, `generations`, `variants`, `vehicles`, `vehicle_specifications`, `vehicle_rarity`, `vehicle_lore`, `encounters`, `locations`, `user_collections`, `achievements`, `user_achievements`, `user_progressions`.
- **Rarity Engine:** Empirical, data-driven calculation (`backend/app/services/rarity_service.py`) based on production volumes, surviving population estimates, engineering tier, homologation provenance, regional allocation, and vintage survival.
- **Vision Abstraction Layer:** Pluggable `BaseVisionProvider` interface with an intelligent `MockVisionProvider` (zero external dependencies required) and drop-in integration for Google Gemini Multimodal Vision (`gemini-1.5-flash` / `gemini-2.0-flash`).
- **Privacy Engine:** Automatic coordinate truncation (~1.1km approximation) ensuring exact private user locations are never leaked.

---

## 📂 Project Structure

```text
CarSpot/
├── backend/
│   ├── app/
│   │   ├── api/v1/                # Modular REST API endpoints
│   │   │   ├── achievements.py    # Milestones & user unlock status
│   │   │   ├── collection.py      # User garage & favorites
│   │   │   ├── demo.py            # Reset garage & seed starter data
│   │   │   ├── encounters.py      # Live capture logs & map pins
│   │   │   ├── identify.py        # Vision inference & capture confirmation
│   │   │   ├── stats.py           # Dashboard analytics & rarity breakdown
│   │   │   ├── vehicles.py        # Vehicle catalog & full spec views
│   │   │   └── router.py          # Consolidated v1 router
│   │   ├── core/
│   │   │   ├── branding.py        # Centralized app branding & color tokens
│   │   │   └── config.py          # Environment settings & provider switches
│   │   ├── db/
│   │   │   ├── session.py         # SQLAlchemy engine & session factory
│   │   │   └── base.py
│   │   ├── models/                # Normalized relational entities
│   │   │   ├── achievement.py     # Achievements & UserAchievements
│   │   │   ├── encounter.py       # Encounters, Locations & UserCollections
│   │   │   ├── user.py            # User & UserProgression
│   │   │   └── vehicle.py         # Manufacturer -> Model -> Gen -> Variant -> Vehicle
│   │   ├── schemas/               # Pydantic v2 validation contracts
│   │   ├── seed/
│   │   │   └── seed_data.py       # Authentic automotive dataset & lore seeder
│   │   └── services/              # Pure domain services
│   │       ├── achievement_service.py      # Scalable rule-based milestone evaluator
│   │       ├── ai_identification_service.py# Vision abstraction & mock provider
│   │       ├── collection_service.py       # Duplicate detector & encounter recorder
│   │       ├── progression_service.py      # Level curve & title assigner
│   │       └── rarity_service.py           # Data-driven rarity calculation
│   ├── tests/
│   │   ├── conftest.py            # In-memory test database fixture
│   │   └── test_domain_rules.py   # Unit & regression test suite
│   ├── main.py                    # Application entrypoint & startup seeder
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── common/            # RarityBadge, ProgressBar
│   │   │   └── navigation/        # Header, BottomNav
│   │   ├── screens/               # 10 Dedicated Product Screens
│   │   │   ├── HomeScreen.tsx           # 1. Main Dashboard & Rarity Counters
│   │   │   ├── CameraScreen.tsx         # 2. Camera HUD Viewfinder & Presets
│   │   │   ├── AnalysisScreen.tsx       # 3. Computer Vision Scanning Animation
│   │   │   ├── DiscoveryRevealScreen.tsx# 4. Discovery Reveal & Confetti Card
│   │   │   ├── VehicleDetailScreen.tsx  # 5. Beginner Specs + Enthusiast Lore
│   │   │   ├── CollectionScreen.tsx     # 6. Garage View & Filter Tabs
│   │   │   ├── AchievementsScreen.tsx   # 7. Badges Grid & Milestones
│   │   │   ├── DiscoveryMapScreen.tsx   # 8. Leaflet Interactive Radar Map
│   │   │   ├── ProfileScreen.tsx        # 9. Spotter Career Metrics
│   │   │   └── SettingsScreen.tsx       # 10. Centralized Config & Privacy
│   │   ├── services/
│   │   │   ├── api.ts             # Typed REST API client
│   │   │   └── branding.ts        # Frontend color and branding tokens
│   │   ├── types/
│   │   │   └── index.ts           # Shared TypeScript interfaces
│   │   ├── App.tsx                # Master state controller & modal manager
│   │   └── index.css              # Automotive dark styling & laser animations
│   ├── vite.config.ts             # Vite + Tailwind v4 + API Proxy
│   └── package.json
└── README.md
```

---

## 🚀 How to Run (Zero External Keys Required)

### 1. Prerequisites
- Python 3.10+ (Tested on Python 3.14)
- Node.js 18+ (Tested on Node.js v24)

### 2. Backend Setup & Startup
```powershell
# In project root:
cd backend

# Create & activate virtual environment (if not already done):
python -m venv ../venv
..\venv\Scripts\Activate.ps1

# Install requirements:
pip install -r requirements.txt

# Run backend (tables are created and seeded automatically on first boot):
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
The backend API is now running at `http://127.0.0.1:8000` with interactive Swagger docs at `http://127.0.0.1:8000/docs`.

### 3. Frontend Setup & Startup
```powershell
# Open a second terminal in the project root:
cd frontend

# Install npm packages:
npm install

# Start Vite dev server:
npm run dev
```
Open **`http://localhost:5173`** in your browser.

---

## 🧪 Running Automated Tests

Run the backend pytest suite to verify vehicle lookups, duplicate detection, empirical rarity scores, progression math, achievements, and low-confidence handling:

```powershell
.\venv\Scripts\pytest backend\tests -v
```
All 6 test suites execute in an isolated in-memory SQLite database and pass cleanly.

---

## ⚡ Connecting Production Providers Later

### 1. Connecting a Real Vision Model (e.g. Google Gemini Multimodal)
1. In `backend/.env` (or via environment variables):
   ```env
   AI_VISION_PROVIDER=gemini
   AI_API_KEY=your_gemini_api_key_here
   ```
2. The `backend/app/services/ai_identification_service.py` service automatically routes images through `google-genai` when an API key is provided, while falling back to `MockVisionProvider` during offline or local development.

### 2. Connecting Production PostgreSQL / Supabase
1. Supply your Supabase Postgres connection string in `backend/.env`:
   ```env
   DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT_REF].supabase.co:5432/postgres
   ```
2. Install `psycopg2-binary` or `asyncpg`:
   ```powershell
   pip install psycopg2-binary
   ```
3. Restart the FastAPI backend. SQLAlchemy will automatically create all tables, indexes, and constraints.

### 3. Connecting Map Providers (e.g. Mapbox / Google Maps)
- The app defaults to CartoDB Dark Matter tiles via Leaflet, requiring **0 API keys**.
- To switch to Mapbox or Google Maps, update `MAP_PROVIDER` in `backend/app/core/config.py` and supply your tile URL in `DiscoveryMapScreen.tsx`.

---

## 🛡️ Privacy & Security Best Practices
- **Location Guard:** Location permissions are 100% optional. If denied, the app defaults gracefully to regional hubs (e.g. `Mysuru, India`).
- **Coordinate Truncation:** Stored encounter coordinates are rounded to two decimal places (~1.1 km precision) to prevent exposing private residences.
