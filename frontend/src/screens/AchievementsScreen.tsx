import React, { useState, useEffect } from 'react';
import {
  Trophy,
  Lock,
  CheckCircle,
  Zap,
  Camera,
  Crown,
  Flame,
  Sparkles,
  MapPin,
  ShieldCheck,
  Compass,
  Award
} from 'lucide-react';
import { Achievement } from '../types';
import { api } from '../services/api';
import { ProgressBar } from '../components/common/ProgressBar';

export const AchievementsScreen: React.FC = () => {
  const [achievements, setAchievements] = useState<Achievement[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');

  useEffect(() => {
    setLoading(true);
    api
      .getAchievements()
      .then((data) => {
        setAchievements(data);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, []);

  const categories = ['ALL', 'COLLECTION', 'RARITY', 'BRAND', 'REGIONAL', 'EXPLORATION'];

  const filteredAchievements = achievements.filter((ach) => {
    if (selectedCategory === 'ALL') return true;
    return ach.category.toUpperCase() === selectedCategory;
  });

  const unlockedCount = achievements.filter((a) => a.is_unlocked).length;

  const getIcon = (iconName: string) => {
    switch (iconName) {
      case 'Camera':
        return <Camera className="w-5 h-5" />;
      case 'Crown':
        return <Crown className="w-5 h-5" />;
      case 'Flame':
        return <Flame className="w-5 h-5" />;
      case 'Sparkles':
        return <Sparkles className="w-5 h-5" />;
      case 'MapPin':
        return <MapPin className="w-5 h-5" />;
      case 'ShieldCheck':
        return <ShieldCheck className="w-5 h-5" />;
      case 'Compass':
        return <Compass className="w-5 h-5" />;
      case 'Award':
        return <Award className="w-5 h-5" />;
      default:
        return <Trophy className="w-5 h-5" />;
    }
  };

  return (
    <div className="space-y-4 pb-24 max-w-md mx-auto px-4 pt-2 select-none">
      {/* Header */}
      <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl">
        <div className="flex items-center justify-between">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">
              Spotter Milestones
            </span>
            <h2 className="text-xl font-black text-white tracking-tight m-0">
              Achievements
            </h2>
          </div>
          <div className="text-right">
            <span className="text-base font-black text-amber-400">
              {unlockedCount} <span className="text-xs text-slate-400">/ {achievements.length}</span>
            </span>
            <p className="text-[10px] text-slate-500 m-0">Badges Claimed</p>
          </div>
        </div>

        <ProgressBar
          progress={achievements.length > 0 ? (unlockedCount / achievements.length) * 100 : 0}
          color="#F59E0B"
          height="h-2"
          className="mt-3"
        />
      </div>

      {/* Category Pills */}
      <div className="flex space-x-1.5 overflow-x-auto pb-1 no-scrollbar">
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setSelectedCategory(cat)}
            className={`px-3 py-1.5 rounded-full text-[11px] font-bold tracking-wider uppercase whitespace-nowrap transition-all border ${
              selectedCategory === cat
                ? 'bg-amber-500 border-amber-400 text-black font-extrabold shadow-md shadow-amber-500/20'
                : 'bg-[#12161F] border-[#1E2532] text-slate-400 hover:text-white'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Achievements List */}
      {loading ? (
        <div className="flex justify-center py-12">
          <div className="w-8 h-8 border-4 border-amber-500 border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <div className="space-y-2.5">
          {filteredAchievements.map((ach) => {
            const isUnlocked = ach.is_unlocked;
            const progressPct = Math.min(100, Math.round((ach.progress / ach.required_count) * 100));

            return (
              <div
                key={ach.id}
                className={`border rounded-2xl p-3.5 transition-all flex items-start space-x-3.5 ${
                  isUnlocked
                    ? 'bg-[#12161F] border-amber-500/40 shadow-lg shadow-amber-500/5'
                    : 'bg-[#0E1118] border-[#1B202B] opacity-80'
                }`}
              >
                {/* Icon Badge */}
                <div
                  className={`w-11 h-11 rounded-xl flex items-center justify-center flex-shrink-0 border ${
                    isUnlocked
                      ? 'bg-amber-500/20 border-amber-400 text-amber-400 shadow-md shadow-amber-500/30'
                      : 'bg-slate-900 border-slate-800 text-slate-600'
                  }`}
                >
                  {isUnlocked ? getIcon(ach.icon) : <Lock className="w-5 h-5" />}
                </div>

                {/* Details */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between">
                    <h4 className={`text-xs font-black tracking-wide truncate m-0 ${isUnlocked ? 'text-white' : 'text-slate-400'}`}>
                      {ach.title}
                    </h4>
                    <span className="text-[10px] font-mono font-bold text-amber-400 flex items-center space-x-1">
                      <Zap className="w-3 h-3 fill-amber-400" />
                      <span>+{ach.xp_reward} XP</span>
                    </span>
                  </div>

                  <p className="text-[11px] text-slate-400 mt-0.5 leading-relaxed">
                    {ach.description}
                  </p>

                  {/* Progress bar or Unlocked Tag */}
                  <div className="mt-2 flex items-center space-x-2">
                    {isUnlocked ? (
                      <span className="text-[10px] text-emerald-400 font-bold flex items-center space-x-1">
                        <CheckCircle className="w-3.5 h-3.5" />
                        <span>Completed</span>
                      </span>
                    ) : (
                      <div className="flex-1 flex items-center space-x-2">
                        <ProgressBar
                          progress={progressPct}
                          color="#F59E0B"
                          height="h-1.5"
                          className="flex-1"
                        />
                        <span className="text-[10px] font-mono text-slate-500 whitespace-nowrap">
                          {ach.progress}/{ach.required_count}
                        </span>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
