import {
  VehicleSimple,
  VehicleDetail,
  UserCollectionItem,
  Encounter,
  Achievement,
  UserStats,
  MapPin,
  IdentificationResponse,
  DiscoveryResult,
  RarityTier
} from '../types';

const API_BASE = '/api/v1';

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || `Request failed with status ${res.status}`);
  }

  return res.json();
}

export const api = {
  // Stats & Dashboard
  getStats: () => fetchJson<UserStats>(`${API_BASE}/stats`),

  // Vehicles Catalog
  getVehicles: (params?: { make?: string; rarity?: string }) => {
    const q = new URLSearchParams();
    if (params?.make) q.set('make', params.make);
    if (params?.rarity) q.set('rarity', params.rarity);
    const query = q.toString() ? `?${q.toString()}` : '';
    return fetchJson<VehicleSimple[]>(`${API_BASE}/vehicles${query}`);
  },

  getVehicleDetail: (vehicleId: string) =>
    fetchJson<VehicleDetail>(`${API_BASE}/vehicles/${vehicleId}`),

  // User Collection
  getCollection: (params?: { rarity?: string; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.rarity && params.rarity !== 'ALL') q.set('rarity', params.rarity);
    if (params?.search) q.set('search', params.search);
    const query = q.toString() ? `?${q.toString()}` : '';
    return fetchJson<UserCollectionItem[]>(`${API_BASE}/collection${query}`);
  },

  toggleFavorite: (vehicleId: string) =>
    fetchJson<{ status: string; is_favorite: boolean }>(`${API_BASE}/collection/${vehicleId}/favorite`, {
      method: 'POST',
    }),

  // AI Identification & Core Capture Loop
  identifyVehicle: (payload: {
    image_base64?: string;
    image_url?: string;
    preferred_vehicle_id?: string;
    force_low_confidence?: boolean;
    latitude?: number;
    longitude?: number;
    city?: string;
    state_region?: string;
    country?: string;
  }) =>
    fetchJson<IdentificationResponse>(`${API_BASE}/identify`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  confirmCapture: (payload: {
    vehicle_id: string;
    captured_image_url?: string;
    latitude?: number;
    longitude?: number;
    city?: string;
    state_region?: string;
    country?: string;
    notes?: string;
  }) =>
    fetchJson<DiscoveryResult>(`${API_BASE}/capture/confirm`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  // Encounters & Map
  getEncounters: (limit = 50) =>
    fetchJson<Encounter[]>(`${API_BASE}/encounters?limit=${limit}`),

  getMapPins: () =>
    fetchJson<MapPin[]>(`${API_BASE}/encounters/map`),

  // Achievements
  getAchievements: () =>
    fetchJson<Achievement[]>(`${API_BASE}/achievements`),

  // Demo management
  resetDemoData: () =>
    fetchJson<{ status: string; message: string }>(`${API_BASE}/demo/reset`, {
      method: 'POST',
    }),

  seedStarterData: () =>
    fetchJson<{ status: string; message: string }>(`${API_BASE}/demo/seed-starter`, {
      method: 'POST',
    }),
};
