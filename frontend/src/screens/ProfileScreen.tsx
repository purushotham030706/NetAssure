import React from 'react';
import { ArrowLeft, Shield, Zap, Globe, Trophy, Award, Car, CheckCircle } from 'lucide-react';
import { UserStats } from '../types';
import { ProgressBar } from '../components/common/ProgressBar';
import { RARITY_CONFIG } from '../services/branding';

interface ProfileScreenProps {
  stats: UserStats | null;
  onBack: () => void;
  onOpenAchievements: () => void;
}

export const ProfileScreen: React.FC<ProfileScreenProps> = ({
  stats,
  onBack,
  onOpenAchievements,
}) => {
  if (!stats) return null;

  const { progression, rarity_breakdown } = stats;

  return (
    <div className="min-h-screen bg-[#090B0E] text-slate-100 pb-20 select-none">
      {/* Top Nav */}
      <div className="sticky top-0 z-40 bg-[#090B0E]/90 backdrop-blur-md border-b border-[#1E2532] px-4 py-3 flex items-center justify-between">
        <button
          onClick={onBack}
          className="p-2 rounded-full bg-[#12161F] hover:bg-[#1A202C] text-slate-300 hover:text-white border border-[#252D3D]"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <span className="text-xs font-bold tracking-widest text-slate-400 uppercase">
          Spotter Profile
        </span>
        <div className="w-9" />
      </div>

      <div className="max-w-md mx-auto px-4 py-4 space-y-5">
        {/* Pilot ID Card */}
        <div className="bg-[#12161F] border border-[#1E2532] rounded-3xl p-5 shadow-2xl relative overflow-hidden">
          <div className="absolute top-0 right-0 w-32 h-32 bg-red-600/10 rounded-full blur-3xl pointer-events-none" />

          <div className="flex items-center space-x-3.5 mb-4">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-red-600 to-rose-700 flex items-center justify-center font-black text-2xl text-white shadow-xl shadow-red-600/30">
              R
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h2 className="text-lg font-black text-white m-0 tracking-tight">
                  rove_spotter
                </h2>
                <span className="text-[10px] bg-red-950 text-red-400 border border-red-800 px-2 py-0.5 rounded-full font-bold">
                  VERIFIED PILOT
                </span>
              </div>
              <span className="text-xs text-amber-400 font-bold block mt-0.5">
                {progression.title}
              </span>
            </div>
          </div>

          {/* Level Progress */}
          <div className="space-y-2 bg-[#090B0E] p-3.5 rounded-2xl border border-slate-800">
            <div className="flex items-center justify-between text-xs">
              <span className="font-extrabold text-white flex items-center space-x-1">
                <Zap className="w-3.5 h-3.5 text-amber-400 fill-amber-400" />
                <span>Level {progression.current_level}</span>
              </span>
              <span className="font-mono text-slate-400">
                {progression.total_xp} Total XP
              </span>
            </div>
            <ProgressBar
              progress={progression.level_progress_percentage}
              color="#E50914"
              height="h-2"
            />
            <div className="flex justify-between text-[10px] text-slate-500">
              <span>Current Level Progress</span>
              <span>{progression.xp_to_next_level} XP to Level {progression.current_level + 1}</span>
            </div>
          </div>
        </div>

        {/* Global Statistics Grid */}
        <div className="space-y-2">
          <h3 className="text-xs font-black uppercase tracking-wider text-slate-400">
            Career Metrics
          </h3>
          <div className="grid grid-cols-2 gap-2.5">
            <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-3.5">
              <span className="text-[10px] uppercase font-bold text-slate-500 flex items-center space-x-1">
                <Car className="w-3 h-3 text-red-500" />
                <span>Unique Species</span>
              </span>
              <span className="text-2xl font-black text-white block mt-1">
                {stats.total_vehicles_discovered}
              </span>
            </div>

            <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-3.5">
              <span className="text-[10px] uppercase font-bold text-slate-500 flex items-center space-x-1">
                <Shield className="w-3 h-3 text-blue-500" />
                <span>Total Encounters</span>
              </span>
              <span className="text-2xl font-black text-white block mt-1">
                {stats.total_encounters}
              </span>
            </div>

            <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-3.5">
              <span className="text-[10px] uppercase font-bold text-slate-500 flex items-center space-x-1">
                <Globe className="w-3 h-3 text-emerald-500" />
                <span>Cities Explored</span>
              </span>
              <span className="text-2xl font-black text-white block mt-1">
                {stats.total_cities_explored}
              </span>
            </div>

            <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-3.5 cursor-pointer hover:border-slate-700 transition-colors" onClick={onOpenAchievements}>
              <span className="text-[10px] uppercase font-bold text-slate-500 flex items-center space-x-1">
                <Trophy className="w-3 h-3 text-amber-500" />
                <span>Badges Unlocked</span>
              </span>
              <span className="text-2xl font-black text-white block mt-1">
                {stats.achievements_unlocked} / {stats.total_achievements}
              </span>
            </div>
          </div>
        </div>

        {/* Garage Rarity Distribution */}
        <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl space-y-3">
          <h3 className="text-xs font-black uppercase tracking-wider text-slate-400">
            Rarity Distribution
          </h3>
          <div className="space-y-2 pt-1">
            {(['COMMON', 'UNCOMMON', 'RARE', 'EPIC', 'LEGENDARY'] as const).map((tier) => {
              const count = rarity_breakdown[tier.toLowerCase() as keyof typeof rarity_breakdown] || 0;
              const config = RARITY_CONFIG[tier];
              const pct = stats.total_vehicles_discovered > 0
                ? Math.round((count / stats.total_vehicles_discovered) * 100)
                : 0;

              return (
                <div key={tier} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold flex items-center space-x-1.5" style={{ color: config.color }}>
                      <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: config.color }} />
                      <span>{config.name}</span>
                    </span>
                    <span className="font-mono text-slate-400">
                      {count} <span className="text-[10px] text-slate-500">({pct}%)</span>
                    </span>
                  </div>
                  <ProgressBar progress={pct} color={config.color} height="h-1.5" />
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
