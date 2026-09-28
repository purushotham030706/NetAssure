import React from 'react';
import { Camera, ChevronRight, MapPin, Sparkles, Trophy, Globe, Flame } from 'lucide-react';
import { UserStats, VehicleSimple } from '../types';
import { RarityBadge } from '../components/common/RarityBadge';
import { ProgressBar } from '../components/common/ProgressBar';
import { RARITY_CONFIG } from '../services/branding';

interface HomeScreenProps {
  stats: UserStats | null;
  onOpenCapture: () => void;
  onViewCollection: (rarityFilter?: string) => void;
  onViewVehicle: (vehicleId: string) => void;
  onOpenMap: () => void;
  onOpenAchievements: () => void;
}

export const HomeScreen: React.FC<HomeScreenProps> = ({
  stats,
  onOpenCapture,
  onViewCollection,
  onViewVehicle,
  onOpenMap,
  onOpenAchievements,
}) => {
  if (!stats) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center space-y-3">
          <div className="w-10 h-10 border-4 border-red-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-xs text-slate-400 font-mono tracking-widest uppercase">
            Loading Automotive Intelligence...
          </p>
        </div>
      </div>
    );
  }

  const { progression, rarity_breakdown } = stats;

  return (
    <div className="space-y-6 pb-24 max-w-md mx-auto px-4 pt-2">
      {/* Pilot Progression Card */}
      <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl">
        <div className="flex items-center justify-between mb-2">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider text-red-500 block">
              Spotter Level {progression.current_level}
            </span>
            <h2 className="text-base font-black text-white m-0 tracking-wide">
              {progression.title}
            </h2>
          </div>
          <div className="text-right">
            <span className="text-xs font-mono font-bold text-amber-400">
              {progression.total_xp} <span className="text-[10px] text-slate-400">XP</span>
            </span>
            <p className="text-[10px] text-slate-400 m-0">
              {progression.xp_to_next_level} XP to next level
            </p>
          </div>
        </div>

        <ProgressBar
          progress={progression.level_progress_percentage}
          color="#E50914"
          height="h-2"
        />

        <div className="mt-3 pt-3 border-t border-[#1E2532] flex items-center justify-between text-xs text-slate-400">
          <div className="flex items-center space-x-1.5">
            <Globe className="w-3.5 h-3.5 text-slate-400" />
            <span>{stats.total_cities_explored} Cities Explored</span>
          </div>
          <button
            onClick={onOpenAchievements}
            className="flex items-center space-x-1 text-slate-300 hover:text-white transition-colors"
          >
            <Trophy className="w-3.5 h-3.5 text-amber-400" />
            <span>{stats.achievements_unlocked}/{stats.total_achievements} Badges</span>
            <ChevronRight className="w-3 h-3 text-slate-500" />
          </button>
        </div>
      </div>

      {/* Primary Action Button (Camera) */}
      <button
        onClick={onOpenCapture}
        className="w-full bg-gradient-to-r from-red-600 to-rose-700 hover:from-red-500 hover:to-rose-600 text-white rounded-2xl p-4 flex items-center justify-between shadow-xl shadow-red-900/25 active:scale-[0.99] transition-all group"
      >
        <div className="flex items-center space-x-3.5">
          <div className="w-12 h-12 rounded-xl bg-white/10 backdrop-blur-md flex items-center justify-center group-hover:scale-105 transition-transform">
            <Camera className="w-6 h-6 text-white" />
          </div>
          <div className="text-left">
            <h3 className="text-sm font-black tracking-wider uppercase m-0">
              Spot A Vehicle
            </h3>
            <p className="text-xs text-red-100/80 m-0">
              Point camera at any car to identify & collect
            </p>
          </div>
        </div>
        <div className="w-8 h-8 rounded-full bg-white/20 flex items-center justify-center">
          <ChevronRight className="w-4 h-4 text-white" />
        </div>
      </button>

      {/* Collection Breakdown Summary */}
      <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl">
        <div className="flex items-center justify-between mb-3">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">
              Personal Collection
            </span>
            <h3 className="text-lg font-black text-white m-0 tracking-tight">
              {stats.total_vehicles_discovered} <span className="text-sm font-semibold text-slate-400">Discovered</span>
            </h3>
          </div>
          <button
            onClick={() => onViewCollection()}
            className="text-xs text-red-500 hover:text-red-400 font-bold flex items-center space-x-1"
          >
            <span>View All</span>
            <ChevronRight className="w-3.5 h-3.5" />
          </button>
        </div>

        {/* Tiers Grid */}
        <div className="grid grid-cols-5 gap-1.5 pt-1">
          {(['COMMON', 'UNCOMMON', 'RARE', 'EPIC', 'LEGENDARY'] as const).map((tier) => {
            const count = rarity_breakdown[tier.toLowerCase() as keyof typeof rarity_breakdown] || 0;
            const config = RARITY_CONFIG[tier];
            return (
              <button
                key={tier}
                onClick={() => onViewCollection(tier)}
                className="bg-[#090B0E] hover:bg-[#161B26] border border-[#1E2532] hover:border-slate-600 rounded-xl p-2 text-center transition-all group flex flex-col items-center justify-between"
              >
                <span
                  className="text-[9px] uppercase font-bold tracking-wider"
                  style={{ color: config.color }}
                >
                  {config.name.slice(0, 3)}
                </span>
                <span className="text-base font-black text-white my-1 group-hover:scale-110 transition-transform">
                  {count}
                </span>
                <span
                  className="w-full h-1 rounded-full"
                  style={{ backgroundColor: `${config.color}40` }}
                >
                  <span
                    className="block h-full rounded-full"
                    style={{
                      width: count > 0 ? '100%' : '0%',
                      backgroundColor: config.color,
                    }}
                  />
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Recent Discoveries Feed */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-xs font-black uppercase tracking-wider text-slate-400">
            Recent Discoveries
          </h3>
          <span className="text-[10px] text-slate-500">Live Encounter Log</span>
        </div>

        {stats.recent_discoveries.length === 0 ? (
          <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-6 text-center space-y-2">
            <Camera className="w-8 h-8 text-slate-600 mx-auto" />
            <p className="text-sm font-bold text-slate-300">Your garage is waiting</p>
            <p className="text-xs text-slate-500">
              Tap the camera button to spot your first vehicle in the wild!
            </p>
          </div>
        ) : (
          <div className="space-y-2.5">
            {stats.recent_discoveries.map((disc) => (
              <div
                key={disc.encounter_id}
                onClick={() => onViewVehicle(disc.vehicle_id)}
                className="bg-[#12161F] hover:bg-[#161B26] border border-[#1E2532] hover:border-[#2E384D] rounded-xl p-2.5 flex items-center space-x-3 cursor-pointer transition-all active:scale-[0.99]"
              >
                <img
                  src={disc.image_url}
                  alt={disc.display_name}
                  className="w-16 h-12 object-cover rounded-lg bg-slate-900 border border-slate-800"
                />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2 mb-0.5">
                    <RarityBadge rarity={disc.rarity_tier} size="sm" />
                    <span className="text-[10px] text-slate-400 flex items-center space-x-1 truncate">
                      <MapPin className="w-2.5 h-2.5" />
                      <span>{disc.city}</span>
                    </span>
                  </div>
                  <h4 className="text-xs font-bold text-white truncate m-0">
                    {disc.display_name}
                  </h4>
                </div>
                <ChevronRight className="w-4 h-4 text-slate-600" />
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
