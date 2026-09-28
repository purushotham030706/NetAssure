export type RarityTier = 'COMMON' | 'UNCOMMON' | 'RARE' | 'EPIC' | 'LEGENDARY' | 'MYTHIC';

export interface VehicleSpecification {
  engine_type: string;
  displacement_cc?: number | null;
  displacement_liters?: number | null;
  cylinders?: number | null;
  cylinder_config?: string | null;
  aspiration: string;
  horsepower: number;
  torque_nm?: number | null;
  transmission: string;
  drivetrain: string;
  curb_weight_kg?: number | null;
  zero_to_hundred_kmh?: number | null;
  top_speed_kmh?: number | null;
  fuel_type: string;
  is_authoritative: boolean;
}

export interface VehicleRarity {
  rarity_tier: RarityTier;
  rarity_score: number;
  production_volume?: number | null;
  estimated_surviving?: number | null;
  regional_prevalence: string;
  market_tier?: string | null;
  calculation_notes?: string | null;
}

export interface VehicleLore {
  id: string;
  nickname?: string | null;
  nickname_type: 'DOCUMENTED' | 'COMMUNITY';
  historical_overview?: string | null;
  motorsport_heritage?: string | null;
  cultural_significance?: string | null;
  interesting_trivia?: string | null;
}

export interface VehicleSimple {
  id: string;
  make: string;
  model_name: string;
  display_name: string;
  year_range: string;
  primary_image_url?: string | null;
  hero_badge?: string | null;
  rarity_tier: RarityTier;
}

export interface VehicleDetail extends VehicleSimple {
  generation_name?: string | null;
  variant_name?: string | null;
  country_of_origin?: string | null;
  specifications?: VehicleSpecification | null;
  rarity?: VehicleRarity | null;
  lores: VehicleLore[];
  user_encounter_count: number;
  first_discovered_at?: string | null;
  first_discovered_city?: string | null;
}

export interface LocationData {
  id?: string;
  city?: string | null;
  state_region?: string | null;
  country?: string | null;
  latitude?: number | null;
  longitude?: number | null;
  is_approximate?: boolean;
  address_summary?: string | null;
}

export interface Encounter {
  id: string;
  user_id: string;
  vehicle_id: string;
  vehicle: VehicleSimple;
  location?: LocationData | null;
  captured_image_url?: string | null;
  ai_confidence: number;
  is_first_discovery: boolean;
  encounter_sequence: number;
  notes?: string | null;
  created_at: string;
}

export interface UserCollectionItem {
  id: string;
  vehicle_id: string;
  vehicle: VehicleSimple;
  total_encounters: number;
  first_discovered_at: string;
  last_encountered_at: string;
  first_city?: string | null;
  is_favorite: boolean;
}

export interface Achievement {
  id: string;
  code: string;
  title: string;
  description: string;
  category: string;
  icon: string;
  required_count: number;
  xp_reward: number;
  rarity_tier: string;
  is_secret: boolean;
  is_unlocked: boolean;
  progress: number;
  unlocked_at?: string | null;
}

export interface Progression {
  current_level: number;
  current_xp: number;
  total_xp: number;
  title: string;
  xp_to_next_level: number;
  level_progress_percentage: number;
}

export interface AchievementUnlockedNotice {
  code: string;
  title: string;
  description: string;
  xp_reward: number;
  rarity_tier: string;
  icon: string;
}

export interface DiscoveryResult {
  encounter_id: string;
  vehicle: VehicleDetail;
  is_new_discovery: boolean;
  encounter_sequence: number;
  xp_gained: number;
  user_current_xp: number;
  user_total_xp: number;
  user_level: number;
  leveled_up: boolean;
  unlocked_achievements: AchievementUnlockedNotice[];
  location_summary?: string | null;
  captured_at: string;
}

export interface IdentificationCandidate {
  vehicle: VehicleSimple;
  confidence: number;
  reason: string;
}

export interface IdentificationResponse {
  success: boolean;
  confidence: number;
  is_low_confidence: boolean;
  detected_make: string;
  detected_model: string;
  detected_generation?: string | null;
  detected_variant?: string | null;
  matched_vehicle: VehicleDetail;
  alternatives: IdentificationCandidate[];
  message: string;
}

export interface UserStats {
  total_vehicles_discovered: number;
  total_encounters: number;
  rarity_breakdown: {
    common: number;
    uncommon: number;
    rare: number;
    epic: number;
    legendary: number;
    mythic: number;
  };
  total_manufacturers: number;
  total_cities_explored: number;
  progression: Progression;
  achievements_unlocked: number;
  total_achievements: number;
  recent_discoveries: Array<{
    encounter_id: string;
    vehicle_id: string;
    display_name: string;
    rarity_tier: RarityTier;
    image_url: string;
    city: string;
    captured_at: string;
  }>;
}

export interface MapPin {
  encounter_id: string;
  vehicle_id: string;
  display_name: string;
  make: string;
  rarity_tier: RarityTier;
  image_url: string;
  latitude: number;
  longitude: number;
  city: string;
  country: string;
  captured_at: string;
  is_first_discovery: boolean;
}
