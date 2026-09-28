import React, { useState, useEffect, useRef } from 'react';
import L from 'leaflet';
import { MapPin as MapPinIcon, Navigation, ChevronRight, Car, Compass } from 'lucide-react';
import { MapPin } from '../types';
import { api } from '../services/api';
import { RARITY_CONFIG } from '../services/branding';
import { RarityBadge } from '../components/common/RarityBadge';

interface DiscoveryMapScreenProps {
  onSelectVehicle: (vehicleId: string) => void;
  onOpenCapture: () => void;
}

export const DiscoveryMapScreen: React.FC<DiscoveryMapScreenProps> = ({
  onSelectVehicle,
  onOpenCapture,
}) => {
  const [pins, setPins] = useState<MapPin[]>([]);
  const [loading, setLoading] = useState(true);
  const [mapError, setMapError] = useState(false);
  const [activePin, setActivePin] = useState<MapPin | null>(null);

  const mapContainerRef = useRef<HTMLDivElement>(null);
  const leafletMapRef = useRef<L.Map | null>(null);

  useEffect(() => {
    setLoading(true);
    api
      .getMapPins()
      .then((data) => {
        setPins(data);
        if (data.length > 0) {
          setActivePin(data[0]);
        }
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, []);

  // Initialize Leaflet map
  useEffect(() => {
    if (!mapContainerRef.current || loading || mapError) return;

    try {
      // Default center: Mysuru / Bengaluru if pins exist, else coordinate
      const centerLat = pins.length > 0 ? pins[0].latitude : 12.2958;
      const centerLng = pins.length > 0 ? pins[0].longitude : 76.6394;

      if (!leafletMapRef.current) {
        const map = L.map(mapContainerRef.current, {
          center: [centerLat, centerLng],
          zoom: 12,
          zoomControl: false,
        });

        // Dark Matter map tiles (CartoDB dark matter) with no API key requirement
        L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
          attribution: '&copy; OpenStreetMap &copy; CARTO',
          maxZoom: 19,
        }).addTo(map);

        leafletMapRef.current = map;
      }

      const map = leafletMapRef.current;

      // Add pins
      pins.forEach((pin) => {
        const rColor = RARITY_CONFIG[pin.rarity_tier]?.color || '#E50914';

        const customIcon = L.divIcon({
          className: 'custom-car-pin',
          html: `
            <div style="
              width: 32px;
              height: 32px;
              border-radius: 50%;
              background: #090B0E;
              border: 2px solid ${rColor};
              box-shadow: 0 0 12px ${rColor}80;
              display: flex;
              align-items: center;
              justify-content: center;
              color: white;
              font-size: 14px;
            ">
              🏎️
            </div>
          `,
          iconSize: [32, 32],
          iconAnchor: [16, 16],
        });

        const marker = L.marker([pin.latitude, pin.longitude], { icon: customIcon }).addTo(map);
        marker.on('click', () => {
          setActivePin(pin);
        });
      });

      if (pins.length > 1) {
        const group = L.featureGroup(
          pins.map((p) => L.marker([p.latitude, p.longitude]))
        );
        map.fitBounds(group.getBounds().pad(0.3));
      }
    } catch {
      setMapError(true);
    }

    return () => {
      if (leafletMapRef.current) {
        leafletMapRef.current.remove();
        leafletMapRef.current = null;
      }
    };
  }, [loading, pins, mapError]);

  return (
    <div className="flex flex-col h-[calc(100vh-120px)] max-w-md mx-auto select-none relative">
      {/* Top Floating Header */}
      <div className="absolute top-3 left-4 right-4 z-20 bg-[#12161F]/90 backdrop-blur-md border border-[#1E2532] rounded-2xl p-3 shadow-xl flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Navigation className="w-4 h-4 text-red-500" />
          <span className="text-xs font-black uppercase tracking-wider text-white">
            Discovery Radar
          </span>
        </div>
        <span className="text-[10px] font-mono bg-black/60 px-2 py-0.5 rounded text-slate-300">
          {pins.length} Encounters
        </span>
      </div>

      {/* Map Area */}
      <div className="flex-1 w-full relative bg-[#0B0E14] overflow-hidden">
        {loading ? (
          <div className="h-full flex items-center justify-center">
            <div className="w-8 h-8 border-4 border-red-500 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : mapError || pins.length === 0 ? (
          /* Graceful Fallback List */
          <div className="h-full flex flex-col items-center justify-center p-6 text-center space-y-3">
            <Compass className="w-12 h-12 text-slate-600" />
            <h3 className="text-sm font-bold text-white">No Map Encounters Yet</h3>
            <p className="text-xs text-slate-400 max-w-xs">
              When you capture vehicles with location enabled, their approximate discovery pins will appear on your radar.
            </p>
            <button
              onClick={onOpenCapture}
              className="px-4 py-2 bg-red-600 hover:bg-red-500 text-white rounded-xl text-xs font-bold shadow-lg shadow-red-600/30"
            >
              Spot A Vehicle Now
            </button>
          </div>
        ) : (
          <div ref={mapContainerRef} className="w-full h-full" />
        )}
      </div>

      {/* Active Pin Card Drawer */}
      {activePin && (
        <div className="absolute bottom-3 left-4 right-4 z-20 bg-[#12161F]/95 backdrop-blur-md border border-[#252D3D] rounded-2xl p-3 shadow-2xl space-y-2">
          <div className="flex items-center space-x-3">
            <img
              src={activePin.image_url}
              alt={activePin.display_name}
              className="w-16 h-12 object-cover rounded-xl border border-slate-700 bg-slate-900"
            />
            <div className="flex-1 min-w-0">
              <div className="flex items-center space-x-1.5 mb-0.5">
                <RarityBadge rarity={activePin.rarity_tier} size="sm" />
                <span className="text-[10px] text-slate-400 flex items-center space-x-1 truncate">
                  <MapPinIcon className="w-3 h-3 text-red-500" />
                  <span className="truncate">{activePin.city}, {activePin.country}</span>
                </span>
              </div>
              <h4 className="text-xs font-black text-white truncate m-0">
                {activePin.display_name}
              </h4>
            </div>
            <button
              onClick={() => onSelectVehicle(activePin.vehicle_id)}
              className="p-2 bg-red-600 hover:bg-red-500 rounded-xl text-white shadow-md shadow-red-600/30"
              title="View Car Details"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
