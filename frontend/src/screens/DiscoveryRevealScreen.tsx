import React, { useEffect } from 'react';
import confetti from 'canvas-confetti';
import { MapPin, Zap, Trophy, ChevronRight, CheckCircle2, Repeat, Sparkles, Share2 } from 'lucide-react';
import { DiscoveryResult } from '../types';
import { RarityBadge } from '../components/common/RarityBadge';
import { RARITY_CONFIG } from '../services/branding';

interface DiscoveryRevealScreenProps {
  discovery: DiscoveryResult;
  onViewDetails: (vehicleId: string) => void;
  onViewCollection: () => void;
  onCaptureAnother: () => void;
}

export const DiscoveryRevealScreen: React.FC<DiscoveryRevealScreenProps> = ({
  discovery,
  onViewDetails,
  onViewCollection,
  onCaptureAnother,
}) => {
  const {
    vehicle,
    is_new_discovery,
    encounter_sequence,
    xp_gained,
    user_level,
    leveled_up,
    unlocked_achievements,
    location_summary,
    captured_at,
  } = discovery;

  const rarityTier = vehicle.rarity?.rarity_tier || 'COMMON';
  const rarityStyle = RARITY_CONFIG[rarityTier] || RARITY_CONFIG.COMMON;

  // Trigger high-impact celebratory confetti on discovery
  useEffect(() => {
    if (is_new_discovery) {
      try {
        confetti({
          particleCount: rarityTier === 'LEGENDARY' ? 120 : 70,
          spread: 80,
          origin: { y: 0.6 },
          colors: [rarityStyle.color, '#FFFFFF', '#E50914'],
        });
      } catch {
        // Safe fallback if canvas is not ready
      }
    }
  }, [is_new_discovery, rarityTier, rarityStyle.color]);

  const formattedDate = new Date(captured_at).toLocaleDateString('en-GB', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  });

  return (
    <div className="fixed inset-0 z-50 bg-[#090B0E] flex flex-col justify-between overflow-y-auto p-4 select-none">
      {/* Top Banner: New Discovery vs Already Discovered */}
      <div className="w-full max-w-md mx-auto pt-3 text-center space-y-1">
        {is_new_discovery ? (
          <div className="inline-flex items-center space-x-1.5 bg-red-950/80 border border-red-500/70 px-4 py-1 rounded-full text-xs font-black tracking-widest text-red-400 uppercase shadow-lg shadow-red-900/40 animate-bounce">
            <Sparkles className="w-3.5 h-3.5" />
            <span>NEW DISCOVERY</span>
          </div>
        ) : (
          <div className="inline-flex items-center space-x-1.5 bg-slate-900/90 border border-slate-700 px-4 py-1 rounded-full text-xs font-black tracking-widest text-slate-300 uppercase shadow-md">
            <Repeat className="w-3.5 h-3.5 text-amber-400" />
            <span>ALREADY DISCOVERED • ENCOUNTER #{encounter_sequence}</span>
          </div>
        )}
      </div>

      {/* Main Collectible Card */}
      <div className="w-full max-w-md mx-auto my-3 bg-[#12161F] border border-[#252D3D] rounded-3xl overflow-hidden shadow-2xl relative">
        {/* Glow border matching vehicle rarity */}
        <div
          className="absolute inset-0 rounded-3xl pointer-events-none border-2"
          style={{ borderColor: `${rarityStyle.color}60` }}
        />

        {/* Hero Car Image with Rarity Flare */}
        <div className="relative aspect-[16/10] bg-slate-950 overflow-hidden">
          <img
            src={vehicle.primary_image_url || ''}
            alt={vehicle.display_name}
            className="w-full h-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-[#12161F] via-transparent to-black/30" />

          {/* Rarity & Badge tags */}
          <div className="absolute top-3 left-3 right-3 flex items-center justify-between">
            <RarityBadge rarity={rarityTier} size="md" showGlow />
            {vehicle.hero_badge && (
              <span className="text-[10px] font-black uppercase tracking-wider bg-black/60 backdrop-blur-md px-2.5 py-1 rounded-full text-slate-300 border border-white/10">
                {vehicle.hero_badge}
              </span>
            )}
          </div>
        </div>

        {/* Card Content Details */}
        <div className="p-5 space-y-4">
          {/* Headline Name & Generation */}
          <div>
            <div className="text-[11px] font-bold text-red-500 uppercase tracking-widest">
              {vehicle.make}
            </div>
            <h2 className="text-xl font-black text-white tracking-tight m-0">
              {vehicle.display_name}
            </h2>
            <div className="text-xs text-slate-400 font-medium mt-0.5">
              {vehicle.generation_name ? `${vehicle.generation_name} Generation • ` : ''}
              {vehicle.year_range}
            </div>
          </div>

          {/* Headline Specs Strip */}
          {vehicle.specifications && (
            <div className="grid grid-cols-3 gap-2 bg-[#090B0E] border border-[#1E2532] rounded-2xl p-3 text-center">
              <div>
                <span className="text-[10px] text-slate-400 font-medium block">Power</span>
                <span className="text-sm font-extrabold text-white">
                  ~{vehicle.specifications.horsepower} <span className="text-[10px] font-normal text-slate-400">HP</span>
                </span>
              </div>
              <div className="border-x border-slate-800">
                <span className="text-[10px] text-slate-400 font-medium block">Engine</span>
                <span className="text-xs font-bold text-slate-200 truncate block">
                  {vehicle.specifications.displacement_liters ? `${vehicle.specifications.displacement_liters}L ` : ''}
                  {vehicle.specifications.cylinder_config || 'Motor'}
                </span>
              </div>
              <div>
                <span className="text-[10px] text-slate-400 font-medium block">Drivetrain</span>
                <span className="text-sm font-extrabold text-white">
                  {vehicle.specifications.drivetrain}
                </span>
              </div>
            </div>
          )}

          {/* Location & Timestamp */}
          <div className="flex items-center justify-between text-xs text-slate-400 pt-1">
            <span className="flex items-center space-x-1.5 truncate">
              <MapPin className="w-3.5 h-3.5 text-red-500 flex-shrink-0" />
              <span className="truncate">{location_summary || 'Mysuru, Karnataka'}</span>
            </span>
            <span className="text-[11px] text-slate-500 font-mono flex-shrink-0">
              {formattedDate}
            </span>
          </div>

          {/* XP & Progression Gain Pill */}
          <div className="bg-gradient-to-r from-amber-950/40 via-[#12161F] to-[#12161F] border border-amber-500/40 rounded-xl p-3 flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <div className="w-8 h-8 rounded-lg bg-amber-500/20 text-amber-400 flex items-center justify-center font-black">
                <Zap className="w-4 h-4 fill-amber-400" />
              </div>
              <div>
                <span className="text-xs font-black text-amber-400 block">
                  +{xp_gained} XP AWARDED
                </span>
                <span className="text-[10px] text-slate-400">
                  {is_new_discovery ? 'First Discovery Bonus' : 'Encounter Repeat Bonus'}
                </span>
              </div>
            </div>

            {leveled_up && (
              <span className="text-[10px] font-black uppercase tracking-wider bg-red-600 text-white px-2 py-0.5 rounded-full animate-pulse">
                LEVEL UP! (LVL {user_level})
              </span>
            )}
          </div>

          {/* Unlocked Achievements Alert (if any) */}
          {unlocked_achievements.length > 0 && (
            <div className="space-y-1.5">
              {unlocked_achievements.map((ach) => (
                <div
                  key={ach.code}
                  className="bg-purple-950/40 border border-purple-500/50 rounded-xl p-2.5 flex items-center space-x-2.5"
                >
                  <Trophy className="w-5 h-5 text-purple-400 flex-shrink-0" />
                  <div className="flex-1 min-w-0">
                    <span className="text-[10px] uppercase font-bold text-purple-400 block">
                      Achievement Unlocked! (+{ach.xp_reward} XP)
                    </span>
                    <span className="text-xs font-bold text-white block truncate">
                      {ach.title}: {ach.description}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Action Buttons */}
      <div className="w-full max-w-md mx-auto space-y-2 pb-2">
        <button
          onClick={() => onViewDetails(vehicle.id)}
          className="w-full bg-red-600 hover:bg-red-500 text-white font-black text-sm py-3.5 rounded-2xl shadow-xl shadow-red-600/30 flex items-center justify-center space-x-2 active:scale-[0.99] transition-all"
        >
          <span>VIEW FULL SPECIFICATIONS & LORE</span>
          <ChevronRight className="w-4 h-4" />
        </button>

        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={onViewCollection}
            className="w-full bg-[#12161F] hover:bg-[#1A202C] border border-[#252D3D] text-slate-300 font-bold text-xs py-3 rounded-xl transition-colors"
          >
            VIEW IN GARAGE
          </button>
          <button
            onClick={onCaptureAnother}
            className="w-full bg-[#12161F] hover:bg-[#1A202C] border border-[#252D3D] text-white font-bold text-xs py-3 rounded-xl transition-colors"
          >
            CAPTURE ANOTHER
          </button>
        </div>
      </div>
    </div>
  );
};
