import React, { useState, useEffect } from 'react';
import { Search, Compass, MapPin, ChevronRight, Camera, Repeat, Heart } from 'lucide-react';
import { UserCollectionItem, RarityTier } from '../types';
import { api } from '../services/api';
import { RarityBadge } from '../components/common/RarityBadge';
import { RARITY_CONFIG } from '../services/branding';

interface CollectionScreenProps {
  initialRarityFilter?: string;
  onSelectVehicle: (vehicleId: string) => void;
  onOpenCapture: () => void;
}

const RARITY_TABS: Array<'ALL' | RarityTier> = [
  'ALL',
  'COMMON',
  'UNCOMMON',
  'RARE',
  'EPIC',
  'LEGENDARY',
];

export const CollectionScreen: React.FC<CollectionScreenProps> = ({
  initialRarityFilter = 'ALL',
  onSelectVehicle,
  onOpenCapture,
}) => {
  const [selectedRarity, setSelectedRarity] = useState<string>(initialRarityFilter);
  const [searchQuery, setSearchQuery] = useState('');
  const [items, setItems] = useState<UserCollectionItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .getCollection({
        rarity: selectedRarity,
        search: searchQuery || undefined,
      })
      .then((data) => {
        setItems(data);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, [selectedRarity, searchQuery]);

  return (
    <div className="space-y-4 pb-24 max-w-md mx-auto px-4 pt-2 select-none">
      {/* Search Header */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-black text-white tracking-tight m-0">
            Collector Garage
          </h2>
          <span className="text-xs font-mono font-bold text-slate-400">
            {items.length} {items.length === 1 ? 'VEHICLE' : 'VEHICLES'}
          </span>
        </div>

        {/* Search input */}
        <div className="relative">
          <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search make or model (e.g. BMW, GT3, Swift)..."
            className="w-full bg-[#12161F] border border-[#1E2532] rounded-xl pl-10 pr-4 py-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-red-500 transition-colors"
          />
        </div>
      </div>

      {/* Rarity Filter Tabs */}
      <div className="flex space-x-1.5 overflow-x-auto pb-1 no-scrollbar">
        {RARITY_TABS.map((tier) => {
          const isSelected = selectedRarity === tier;
          const config = tier === 'ALL' ? null : RARITY_CONFIG[tier];
          return (
            <button
              key={tier}
              onClick={() => setSelectedRarity(tier)}
              className={`px-3 py-1.5 rounded-full text-[11px] font-bold tracking-wider uppercase whitespace-nowrap transition-all border ${
                isSelected
                  ? tier === 'ALL'
                    ? 'bg-slate-200 border-white text-black shadow-md'
                    : 'bg-red-600 border-red-500 text-white shadow-md shadow-red-600/30'
                  : 'bg-[#12161F] border-[#1E2532] text-slate-400 hover:text-white'
              }`}
            >
              {tier}
            </button>
          );
        })}
      </div>

      {/* Vehicles Grid / List */}
      {loading ? (
        <div className="flex justify-center py-12">
          <div className="w-8 h-8 border-4 border-red-500 border-t-transparent rounded-full animate-spin" />
        </div>
      ) : items.length === 0 ? (
        <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-8 text-center space-y-3 my-6">
          <Compass className="w-10 h-10 text-slate-600 mx-auto" />
          <h3 className="text-sm font-bold text-slate-200">No vehicles found</h3>
          <p className="text-xs text-slate-500 max-w-xs mx-auto">
            {selectedRarity !== 'ALL'
              ? `You haven't discovered any ${selectedRarity} tier vehicles yet.`
              : 'Spot and photograph real cars on the street to add them to your garage.'}
          </p>
          <button
            onClick={onOpenCapture}
            className="mt-2 inline-flex items-center space-x-2 bg-red-600 hover:bg-red-500 text-white px-4 py-2 rounded-xl text-xs font-bold shadow-lg shadow-red-600/30 transition-colors"
          >
            <Camera className="w-4 h-4" />
            <span>Spot A Vehicle</span>
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-3">
          {items.map((item) => {
            const v = item.vehicle;
            const rConfig = RARITY_CONFIG[v.rarity_tier] || RARITY_CONFIG.COMMON;
            return (
              <div
                key={item.id}
                onClick={() => onSelectVehicle(v.id)}
                className="bg-[#12161F] hover:bg-[#161B26] border border-[#1E2532] hover:border-[#2E384D] rounded-2xl p-3 flex space-x-3.5 cursor-pointer transition-all active:scale-[0.99] group shadow-lg"
              >
                {/* Vehicle Thumbnail */}
                <div className="relative w-28 h-20 rounded-xl overflow-hidden bg-slate-950 flex-shrink-0 border border-slate-800">
                  <img
                    src={v.primary_image_url || ''}
                    alt={v.display_name}
                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                  />
                  <div className="absolute top-1 left-1">
                    <RarityBadge rarity={v.rarity_tier} size="sm" />
                  </div>
                </div>

                {/* Info */}
                <div className="flex-1 min-w-0 flex flex-col justify-between py-0.5">
                  <div>
                    <span className="text-[10px] font-bold text-red-500 uppercase tracking-widest block">
                      {v.make}
                    </span>
                    <h4 className="text-sm font-black text-white truncate m-0 group-hover:text-red-400 transition-colors">
                      {v.display_name}
                    </h4>
                    <span className="text-[11px] text-slate-400 block font-medium">
                      {v.year_range}
                    </span>
                  </div>

                  <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                    <span className="flex items-center space-x-1 truncate">
                      <MapPin className="w-3 h-3 text-red-500 flex-shrink-0" />
                      <span className="truncate">{item.first_city || 'Discovered'}</span>
                    </span>

                    {item.total_encounters > 1 && (
                      <span className="text-[10px] bg-slate-900 border border-slate-700 px-1.5 py-0.5 rounded text-amber-400 font-mono">
                        x{item.total_encounters}
                      </span>
                    )}
                  </div>
                </div>

                <div className="self-center">
                  <ChevronRight className="w-4 h-4 text-slate-600 group-hover:text-white transition-colors" />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
