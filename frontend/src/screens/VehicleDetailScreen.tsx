import React, { useState, useEffect } from 'react';
import {
  ArrowLeft,
  Heart,
  ChevronDown,
  ChevronUp,
  MapPin,
  Calendar,
  Gauge,
  Zap,
  ShieldCheck,
  BookOpen,
  Trophy,
  History,
  Activity,
  Globe
} from 'lucide-react';
import { VehicleDetail } from '../types';
import { api } from '../services/api';
import { RarityBadge } from '../components/common/RarityBadge';

interface VehicleDetailScreenProps {
  vehicleId: string;
  onBack: () => void;
}

export const VehicleDetailScreen: React.FC<VehicleDetailScreenProps> = ({
  vehicleId,
  onBack,
}) => {
  const [vehicle, setVehicle] = useState<VehicleDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [expandEnthusiastSpecs, setExpandEnthusiastSpecs] = useState(false);
  const [isFavorite, setIsFavorite] = useState(false);

  useEffect(() => {
    setLoading(true);
    api
      .getVehicleDetail(vehicleId)
      .then((data) => {
        setVehicle(data);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, [vehicleId]);

  const handleToggleFavorite = async () => {
    try {
      const res = await api.toggleFavorite(vehicleId);
      setIsFavorite(res.is_favorite);
    } catch {
      // Ignore
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#090B0E] flex items-center justify-center">
        <div className="w-8 h-8 border-4 border-red-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!vehicle) {
    return (
      <div className="min-h-screen bg-[#090B0E] p-6 text-center space-y-4">
        <p className="text-slate-400">Vehicle not found in database.</p>
        <button
          onClick={onBack}
          className="px-4 py-2 bg-slate-800 text-white rounded-xl text-xs font-bold"
        >
          Go Back
        </button>
      </div>
    );
  }

  const s = vehicle.specifications;
  const r = vehicle.rarity;
  const primaryLore = vehicle.lores?.[0];

  return (
    <div className="min-h-screen bg-[#090B0E] text-slate-100 pb-20 select-none">
      {/* Sticky Top Nav */}
      <div className="sticky top-0 z-40 bg-[#090B0E]/90 backdrop-blur-md border-b border-[#1E2532] px-4 py-3 flex items-center justify-between">
        <button
          onClick={onBack}
          className="p-2 rounded-full bg-[#12161F] hover:bg-[#1A202C] text-slate-300 hover:text-white border border-[#252D3D]"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <span className="text-xs font-bold tracking-widest text-slate-400 uppercase truncate max-w-[200px]">
          {vehicle.display_name}
        </span>
        <button
          onClick={handleToggleFavorite}
          className={`p-2 rounded-full border border-[#252D3D] transition-colors ${
            isFavorite
              ? 'bg-rose-950/60 border-rose-500 text-rose-500'
              : 'bg-[#12161F] text-slate-400 hover:text-white'
          }`}
        >
          <Heart className={`w-5 h-5 ${isFavorite ? 'fill-rose-500' : ''}`} />
        </button>
      </div>

      <div className="max-w-md mx-auto px-4 py-4 space-y-5">
        {/* Hero Photo & Rarity Header */}
        <div className="relative aspect-[16/10] rounded-3xl overflow-hidden border border-[#1E2532] bg-slate-950 shadow-2xl">
          <img
            src={vehicle.primary_image_url || ''}
            alt={vehicle.display_name}
            className="w-full h-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-[#090B0E] via-transparent to-black/30" />
          <div className="absolute top-3 left-3">
            <RarityBadge rarity={vehicle.rarity_tier} size="md" showGlow />
          </div>
          {vehicle.hero_badge && (
            <div className="absolute top-3 right-3 text-[10px] font-black uppercase tracking-wider bg-black/70 backdrop-blur-md px-3 py-1 rounded-full text-slate-200 border border-white/10">
              {vehicle.hero_badge}
            </div>
          )}
          <div className="absolute bottom-3 left-3 right-3">
            <div className="text-[11px] font-bold text-red-500 uppercase tracking-widest">
              {vehicle.make}
            </div>
            <h1 className="text-2xl font-black text-white m-0 tracking-tight leading-tight">
              {vehicle.display_name}
            </h1>
            <div className="text-xs text-slate-300 font-medium">
              {vehicle.generation_name ? `${vehicle.generation_name} Generation • ` : ''}
              {vehicle.year_range}
            </div>
          </div>
        </div>

        {/* BEGINNER-FRIENDLY HEADLINE SPECS */}
        <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl space-y-3">
          <h3 className="text-xs font-black uppercase tracking-wider text-slate-400">
            Headline Specifications
          </h3>
          <div className="grid grid-cols-2 gap-2">
            <div className="bg-[#090B0E] p-3 rounded-xl border border-slate-800/80">
              <span className="text-[10px] uppercase font-bold text-slate-500 block">Power Output</span>
              <span className="text-lg font-black text-white">
                ~{s?.horsepower || '--'} <span className="text-xs font-normal text-slate-400">HP</span>
              </span>
            </div>

            <div className="bg-[#090B0E] p-3 rounded-xl border border-slate-800/80">
              <span className="text-[10px] uppercase font-bold text-slate-500 block">Acceleration (0-100)</span>
              <span className="text-lg font-black text-white">
                {s?.zero_to_hundred_kmh ? `${s.zero_to_hundred_kmh}s` : '--'}
              </span>
            </div>

            <div className="bg-[#090B0E] p-3 rounded-xl border border-slate-800/80">
              <span className="text-[10px] uppercase font-bold text-slate-500 block">Engine & Displacement</span>
              <span className="text-xs font-extrabold text-white truncate block mt-1">
                {s?.engine_type || '--'}
              </span>
            </div>

            <div className="bg-[#090B0E] p-3 rounded-xl border border-slate-800/80">
              <span className="text-[10px] uppercase font-bold text-slate-500 block">Drivetrain & Layout</span>
              <span className="text-sm font-black text-white block mt-1">
                {s?.drivetrain} • {s?.cylinder_config || 'Standard'}
              </span>
            </div>
          </div>
        </div>

        {/* EXPANDABLE ENTHUSIAST TECHNICAL DATA SHEET */}
        <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl overflow-hidden shadow-xl">
          <button
            onClick={() => setExpandEnthusiastSpecs(!expandEnthusiastSpecs)}
            className="w-full p-4 flex items-center justify-between text-left hover:bg-[#161B26] transition-colors"
          >
            <div className="flex items-center space-x-2">
              <Activity className="w-4 h-4 text-red-500" />
              <span className="text-xs font-black uppercase tracking-wider text-white">
                Full Technical Specifications
              </span>
              <span className="text-[10px] bg-red-950/60 text-red-400 px-2 py-0.5 rounded-full font-bold">
                Enthusiast
              </span>
            </div>
            {expandEnthusiastSpecs ? (
              <ChevronUp className="w-4 h-4 text-slate-400" />
            ) : (
              <ChevronDown className="w-4 h-4 text-slate-400" />
            )}
          </button>

          {expandEnthusiastSpecs && s && (
            <div className="p-4 pt-0 border-t border-[#1E2532] space-y-2 text-xs">
              <div className="grid grid-cols-2 gap-y-2.5 pt-3">
                <div className="text-slate-400">Manufacturer</div>
                <div className="text-white font-bold text-right">{vehicle.make} ({vehicle.country_of_origin || 'Global'})</div>

                <div className="text-slate-400">Generation Code</div>
                <div className="text-white font-bold text-right">{vehicle.generation_name || '--'}</div>

                <div className="text-slate-400">Variant</div>
                <div className="text-white font-bold text-right">{vehicle.variant_name || '--'}</div>

                <div className="text-slate-400">Displacement</div>
                <div className="text-white font-bold text-right">
                  {s.displacement_cc ? `${s.displacement_cc} cc (${s.displacement_liters}L)` : 'N/A (Electric)'}
                </div>

                <div className="text-slate-400">Cylinders / Induction</div>
                <div className="text-white font-bold text-right">{s.cylinders ? `${s.cylinders} Cylinders` : 'Electric'} • {s.aspiration}</div>

                <div className="text-slate-400">Peak Torque</div>
                <div className="text-white font-bold text-right">{s.torque_nm ? `${s.torque_nm} Nm` : '--'}</div>

                <div className="text-slate-400">Transmission</div>
                <div className="text-white font-bold text-right">{s.transmission}</div>

                <div className="text-slate-400">Curb Weight</div>
                <div className="text-white font-bold text-right">{s.curb_weight_kg ? `${s.curb_weight_kg} kg` : '--'}</div>

                <div className="text-slate-400">Top Speed</div>
                <div className="text-white font-bold text-right">{s.top_speed_kmh ? `${s.top_speed_kmh} km/h` : '--'}</div>

                <div className="text-slate-400">Fuel Type</div>
                <div className="text-white font-bold text-right">{s.fuel_type}</div>

                <div className="text-slate-400">Spec Verification</div>
                <div className="text-emerald-400 font-bold text-right flex items-center justify-end space-x-1">
                  <ShieldCheck className="w-3.5 h-3.5" />
                  <span>{s.is_authoritative ? 'Verified OEM Data' : 'Estimated Demo Spec'}</span>
                </div>
              </div>

              {/* Rarity calculation factors */}
              {r && (
                <div className="mt-4 pt-3 border-t border-[#1E2532] bg-[#090B0E] p-3 rounded-xl space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] uppercase font-bold text-slate-400">Rarity Score</span>
                    <span className="text-xs font-mono font-bold text-amber-400">{r.rarity_score}/100</span>
                  </div>
                  <p className="text-[11px] text-slate-400 leading-relaxed font-mono m-0">
                    {r.calculation_notes || 'Empirically computed from production volume, age, and prevalence.'}
                  </p>
                </div>
              )}
            </div>
          )}
        </div>

        {/* CAR LORE & MOTORSPORT HERITAGE */}
        {primaryLore && (
          <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-black uppercase tracking-wider text-slate-400 flex items-center space-x-1.5">
                <BookOpen className="w-3.5 h-3.5 text-amber-400" />
                <span>Car Lore & Heritage</span>
              </h3>
            </div>

            {/* Nicknames */}
            {primaryLore.nickname && (
              <div className="bg-[#090B0E] p-3 rounded-xl border border-slate-800 flex items-center justify-between">
                <div>
                  <span className="text-[10px] uppercase font-bold text-slate-500 block">
                    Recognized Nickname
                  </span>
                  <span className="text-base font-black text-amber-400 tracking-wide">
                    "{primaryLore.nickname}"
                  </span>
                </div>
                <span
                  className={`text-[9px] uppercase font-extrabold px-2 py-0.5 rounded-full border ${
                    primaryLore.nickname_type === 'DOCUMENTED'
                      ? 'bg-blue-950/60 border-blue-500 text-blue-400'
                      : 'bg-slate-800 border-slate-700 text-slate-400'
                  }`}
                >
                  {primaryLore.nickname_type}
                </span>
              </div>
            )}

            {/* History Overview */}
            {primaryLore.historical_overview && (
              <div className="space-y-1">
                <span className="text-[11px] font-bold text-slate-300 flex items-center space-x-1">
                  <History className="w-3 h-3 text-red-500" />
                  <span>Historical Overview</span>
                </span>
                <p className="text-xs text-slate-400 leading-relaxed m-0">
                  {primaryLore.historical_overview}
                </p>
              </div>
            )}

            {/* Motorsport */}
            {primaryLore.motorsport_heritage && (
              <div className="space-y-1 pt-1 border-t border-[#1E2532]">
                <span className="text-[11px] font-bold text-slate-300 flex items-center space-x-1">
                  <Trophy className="w-3 h-3 text-amber-400" />
                  <span>Motorsport Credentials</span>
                </span>
                <p className="text-xs text-slate-400 leading-relaxed m-0">
                  {primaryLore.motorsport_heritage}
                </p>
              </div>
            )}

            {/* Cultural Significance / Trivia */}
            {primaryLore.cultural_significance && (
              <div className="space-y-1 pt-1 border-t border-[#1E2532]">
                <span className="text-[11px] font-bold text-slate-300">Cultural Impact</span>
                <p className="text-xs text-slate-400 leading-relaxed m-0">
                  {primaryLore.cultural_significance}
                </p>
              </div>
            )}
          </div>
        )}

        {/* YOUR DISCOVERY RECORD */}
        <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl space-y-3">
          <h3 className="text-xs font-black uppercase tracking-wider text-slate-400">
            Your Encounter Record
          </h3>

          <div className="grid grid-cols-2 gap-2 text-center">
            <div className="bg-[#090B0E] p-3 rounded-xl border border-slate-800">
              <span className="text-[10px] text-slate-500 font-bold uppercase block">
                Total Encounters
              </span>
              <span className="text-xl font-black text-white">
                {vehicle.user_encounter_count}
              </span>
            </div>

            <div className="bg-[#090B0E] p-3 rounded-xl border border-slate-800">
              <span className="text-[10px] text-slate-500 font-bold uppercase block">
                First Location
              </span>
              <span className="text-xs font-bold text-slate-200 block truncate mt-1">
                {vehicle.first_discovered_city || 'Not Yet Discovered'}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
