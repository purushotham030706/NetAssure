import React, { useState, useEffect } from 'react';
import { Crosshair, AlertCircle, CheckCircle, ChevronRight, Zap } from 'lucide-react';
import { IdentificationResponse, VehicleDetail } from '../types';
import { RarityBadge } from '../components/common/RarityBadge';

interface AnalysisScreenProps {
  identification: IdentificationResponse | null;
  onConfirm: (confirmedVehicleId: string) => void;
  onCancel: () => void;
}

const ANALYSIS_STAGES = [
  "Detecting aerodynamic profile & silhouette...",
  "Analyzing headlight & taillight signatures...",
  "Classifying make, model & generation hierarchy...",
  "Querying automotive spec registry & verified lore...",
  "Calculating empirical rarity & encounter XP...",
];

export const AnalysisScreen: React.FC<AnalysisScreenProps> = ({
  identification,
  onConfirm,
  onCancel,
}) => {
  const [currentStageIndex, setCurrentStageIndex] = useState(0);
  const [isScanningComplete, setIsScanningComplete] = useState(false);
  const [selectedAlternativeId, setSelectedAlternativeId] = useState<string | null>(null);

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStageIndex((prev) => {
        if (prev < ANALYSIS_STAGES.length - 1) {
          return prev + 1;
        } else {
          clearInterval(interval);
          setIsScanningComplete(true);
          return prev;
        }
      });
    }, 450);

    return () => clearInterval(interval);
  }, []);

  // When high confidence and scanning completes, auto confirm or show instant accept
  useEffect(() => {
    if (isScanningComplete && identification && !identification.is_low_confidence) {
      const timer = setTimeout(() => {
        onConfirm(identification.matched_vehicle.id);
      }, 700);
      return () => clearTimeout(timer);
    }
  }, [isScanningComplete, identification, onConfirm]);

  const matchedCar = identification?.matched_vehicle;

  return (
    <div className="fixed inset-0 z-50 bg-[#090B0E] flex flex-col items-center justify-between p-6 select-none">
      {/* Top Status */}
      <div className="w-full max-w-md flex items-center justify-between text-xs font-mono text-slate-400">
        <span className="flex items-center space-x-1.5">
          <span className="w-2 h-2 rounded-full bg-red-500 animate-ping" />
          <span>VISION PIPELINE RUNNING</span>
        </span>
        <button
          onClick={onCancel}
          className="text-slate-500 hover:text-slate-300 uppercase tracking-widest text-[10px]"
        >
          Abort
        </button>
      </div>

      {/* Center Image Scanner Box */}
      <div className="w-full max-w-md relative my-auto">
        <div className="relative aspect-video rounded-3xl overflow-hidden border border-red-500/40 bg-black shadow-2xl shadow-red-950/30">
          {matchedCar && (
            <img
              src={matchedCar.primary_image_url || ''}
              alt="Analyzing vehicle"
              className="w-full h-full object-cover opacity-70 filter contrast-125"
            />
          )}

          {/* Laser Scanline Effect */}
          <div className="absolute inset-0 pointer-events-none">
            <div className="w-full h-1 bg-gradient-to-r from-transparent via-red-500 to-transparent shadow-[0_0_15px_#E50914] animate-scanline" />
            <div className="absolute inset-0 bg-red-500/5 mix-blend-screen" />
          </div>

          {/* HUD Overlay Reticles */}
          <div className="absolute inset-4 border border-red-500/20 rounded-2xl pointer-events-none flex flex-col justify-between p-3">
            <div className="flex justify-between text-[9px] font-mono text-red-400">
              <span>MAKE_MATCH: {identification?.detected_make || 'SCANNING'}</span>
              <span>CONF: {identification ? `${Math.round(identification.confidence * 100)}%` : '--'}</span>
            </div>
            <div className="self-center">
              <Crosshair className="w-10 h-10 text-red-500/60 animate-spin" style={{ animationDuration: '6s' }} />
            </div>
            <div className="flex justify-between text-[9px] font-mono text-slate-400">
              <span>FPS: 60.0</span>
              <span>NEURAL_PASS: COMPLETE</span>
            </div>
          </div>
        </div>

        {/* Phase progress text */}
        <div className="mt-5 text-center space-y-2">
          <p className="text-sm font-mono text-white tracking-wide animate-pulse">
            {ANALYSIS_STAGES[currentStageIndex]}
          </p>
          <div className="flex justify-center space-x-1">
            {ANALYSIS_STAGES.map((_, i) => (
              <span
                key={i}
                className={`h-1 rounded-full transition-all duration-300 ${
                  i <= currentStageIndex ? 'w-6 bg-red-500' : 'w-2 bg-slate-800'
                }`}
              />
            ))}
          </div>
        </div>

        {/* Low Confidence Confirmation Modal */}
        {isScanningComplete && identification?.is_low_confidence && matchedCar && (
          <div className="mt-6 bg-[#12161F] border border-amber-500/50 rounded-2xl p-4 shadow-2xl animate-fade-in space-y-3">
            <div className="flex items-center space-x-2 text-amber-400">
              <AlertCircle className="w-5 h-5 flex-shrink-0" />
              <h4 className="text-xs font-black uppercase tracking-wider">
                Uncertain Silhouette Match
              </h4>
            </div>

            <p className="text-xs text-slate-300 leading-relaxed">
              We think this is a <strong className="text-white">{matchedCar.display_name}</strong> ({Math.round(identification.confidence * 100)}% confidence). Please confirm:
            </p>

            {/* Quick candidate alternatives */}
            {identification.alternatives.length > 0 && (
              <div className="space-y-1.5 pt-1">
                <span className="text-[10px] uppercase font-bold text-slate-400">
                  Or did you spot one of these?
                </span>
                <div className="space-y-1 max-h-36 overflow-y-auto pr-1">
                  {identification.alternatives.map((alt) => (
                    <button
                      key={alt.vehicle.id}
                      onClick={() => setSelectedAlternativeId(alt.vehicle.id)}
                      className={`w-full text-left p-2 rounded-xl border text-xs flex items-center justify-between transition-colors ${
                        selectedAlternativeId === alt.vehicle.id
                          ? 'bg-red-950/40 border-red-500 text-white'
                          : 'bg-[#090B0E] border-[#1E2532] text-slate-300 hover:border-slate-600'
                      }`}
                    >
                      <div className="truncate">
                        <span className="font-bold block truncate">{alt.vehicle.display_name}</span>
                        <span className="text-[10px] text-slate-400">{alt.reason}</span>
                      </div>
                      <RarityBadge rarity={alt.vehicle.rarity_tier} size="sm" />
                    </button>
                  ))}
                </div>
              </div>
            )}

            <div className="grid grid-cols-2 gap-2 pt-2">
              <button
                onClick={onCancel}
                className="py-2.5 px-3 rounded-xl border border-slate-700 bg-slate-900 text-slate-300 text-xs font-bold hover:bg-slate-800"
              >
                No, Retake
              </button>
              <button
                onClick={() => onConfirm(selectedAlternativeId || matchedCar.id)}
                className="py-2.5 px-3 rounded-xl bg-red-600 hover:bg-red-500 text-white text-xs font-bold shadow-lg shadow-red-600/30 flex items-center justify-center space-x-1"
              >
                <CheckCircle className="w-3.5 h-3.5" />
                <span>Yes, Confirm</span>
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Footer Branding */}
      <div className="text-[10px] font-mono text-slate-600 tracking-widest uppercase">
        ROVE AUTOMOTIVE COMPUTER VISION ENGINE
      </div>
    </div>
  );
};
