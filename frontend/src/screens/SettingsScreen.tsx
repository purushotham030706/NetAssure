import React, { useState } from 'react';
import {
  ArrowLeft,
  Shield,
  Eye,
  Database,
  RefreshCw,
  Cpu,
  Info,
  CheckCircle,
  AlertTriangle
} from 'lucide-react';
import { APP_NAME, APP_TAGLINE } from '../services/branding';
import { api } from '../services/api';

interface SettingsScreenProps {
  onBack: () => void;
  onRefreshData: () => void;
}

export const SettingsScreen: React.FC<SettingsScreenProps> = ({
  onBack,
  onRefreshData,
}) => {
  const [approximateLocation, setApproximateLocation] = useState(true);
  const [demoMode, setDemoMode] = useState(true);
  const [selectedAiProvider, setSelectedAiProvider] = useState<'mock' | 'gemini'>('mock');
  const [apiKeyInput, setApiKeyInput] = useState('');
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const handleResetDemoData = async () => {
    if (window.confirm("Reset garage encounters? This lets you test the first-time capture loop again.")) {
      try {
        const res = await api.resetDemoData();
        setStatusMessage(res.message);
        onRefreshData();
      } catch (err: any) {
        setStatusMessage(err.message);
      }
    }
  };

  const handleSeedStarterData = async () => {
    try {
      const res = await api.seedStarterData();
      setStatusMessage(res.message);
      onRefreshData();
    } catch (err: any) {
      setStatusMessage(err.message);
    }
  };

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
          Application Settings
        </span>
        <div className="w-9" />
      </div>

      <div className="max-w-md mx-auto px-4 py-4 space-y-5">
        {/* Status notice */}
        {statusMessage && (
          <div className="bg-emerald-950/60 border border-emerald-500/50 rounded-2xl p-3.5 flex items-center space-x-2.5 text-xs text-emerald-300">
            <CheckCircle className="w-4 h-4 flex-shrink-0" />
            <span>{statusMessage}</span>
          </div>
        )}

        {/* Brand System */}
        <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl space-y-2">
          <div className="flex items-center space-x-2 text-slate-400 text-xs font-bold uppercase">
            <Info className="w-4 h-4 text-red-500" />
            <span>System Branding</span>
          </div>
          <div className="flex items-center justify-between pt-1">
            <div>
              <h3 className="text-lg font-black text-white m-0">{APP_NAME}</h3>
              <p className="text-xs text-slate-400 m-0">{APP_TAGLINE}</p>
            </div>
            <span className="text-[10px] font-mono bg-red-950/80 text-red-400 border border-red-800 px-2 py-0.5 rounded-full font-bold">
              v0.1.0-MVP
            </span>
          </div>
          <p className="text-[11px] text-slate-500 pt-1 leading-relaxed">
            Name and visual tokens are fully centralized in core config for instantaneous white-labeling or rebranding.
          </p>
        </div>

        {/* Location Privacy */}
        <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl space-y-3">
          <div className="flex items-center space-x-2 text-slate-400 text-xs font-bold uppercase">
            <Shield className="w-4 h-4 text-emerald-400" />
            <span>Location & Privacy Guard</span>
          </div>
          <p className="text-xs text-slate-300 leading-relaxed m-0">
            Encounter coordinates are protected by default. Exact latitude/longitude is never made public.
          </p>
          <div className="flex items-center justify-between pt-1 border-t border-[#1E2532]">
            <div>
              <span className="text-xs font-bold text-white block">Approximate Coordinates</span>
              <span className="text-[10px] text-slate-400">Rounds to ~1.1km city/neighborhood resolution</span>
            </div>
            <input
              type="checkbox"
              checked={approximateLocation}
              onChange={(e) => setApproximateLocation(e.target.checked)}
              className="rounded border-slate-700 bg-slate-900 text-emerald-500 focus:ring-0 w-4 h-4"
            />
          </div>
        </div>

        {/* AI Vision Pipeline Configuration */}
        <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl space-y-3">
          <div className="flex items-center space-x-2 text-slate-400 text-xs font-bold uppercase">
            <Cpu className="w-4 h-4 text-purple-400" />
            <span>Computer Vision Provider</span>
          </div>

          <div className="grid grid-cols-2 gap-2">
            <button
              onClick={() => setSelectedAiProvider('mock')}
              className={`p-3 rounded-xl border text-xs text-left transition-colors ${
                selectedAiProvider === 'mock'
                  ? 'bg-purple-950/60 border-purple-500 text-white'
                  : 'bg-[#090B0E] border-[#1E2532] text-slate-400 hover:text-white'
              }`}
            >
              <span className="font-bold block">Mock Vision (Zero Key)</span>
              <span className="text-[10px] text-slate-400 block mt-0.5">Instant local demo mode</span>
            </button>

            <button
              onClick={() => setSelectedAiProvider('gemini')}
              className={`p-3 rounded-xl border text-xs text-left transition-colors ${
                selectedAiProvider === 'gemini'
                  ? 'bg-purple-950/60 border-purple-500 text-white'
                  : 'bg-[#090B0E] border-[#1E2532] text-slate-400 hover:text-white'
              }`}
            >
              <span className="font-bold block">Gemini 1.5/2.0 Flash</span>
              <span className="text-[10px] text-slate-400 block mt-0.5">Real Multimodal API</span>
            </button>
          </div>

          {selectedAiProvider === 'gemini' && (
            <div className="space-y-1.5 pt-2">
              <label className="text-[10px] font-bold text-slate-400 uppercase">
                Google Gemini API Key
              </label>
              <input
                type="password"
                value={apiKeyInput}
                onChange={(e) => setApiKeyInput(e.target.value)}
                placeholder="AIzaSy..."
                className="w-full bg-[#090B0E] border border-slate-700 rounded-xl px-3 py-2 text-xs text-white focus:outline-none focus:border-purple-500 font-mono"
              />
            </div>
          )}
        </div>

        {/* Database & Demo Management Utilities */}
        <div className="bg-[#12161F] border border-[#1E2532] rounded-2xl p-4 shadow-xl space-y-3">
          <div className="flex items-center space-x-2 text-slate-400 text-xs font-bold uppercase">
            <Database className="w-4 h-4 text-amber-400" />
            <span>Development & Demo Utilities</span>
          </div>

          <div className="space-y-2 pt-1">
            <button
              onClick={handleSeedStarterData}
              className="w-full bg-[#090B0E] hover:bg-[#161B26] border border-[#1E2532] text-slate-300 hover:text-white p-3 rounded-xl text-xs font-bold flex items-center justify-between transition-colors"
            >
              <div className="text-left">
                <span className="block">Populate Starter Garage</span>
                <span className="text-[10px] text-slate-500 font-normal">
                  Adds Swift (Mysuru) & Thar (Bengaluru) to collection
                </span>
              </div>
              <RefreshCw className="w-4 h-4 text-amber-400" />
            </button>

            <button
              onClick={handleResetDemoData}
              className="w-full bg-red-950/20 hover:bg-red-950/40 border border-red-900/50 text-red-400 hover:text-red-300 p-3 rounded-xl text-xs font-bold flex items-center justify-between transition-colors"
            >
              <div className="text-left">
                <span className="block">Reset Garage to Zero</span>
                <span className="text-[10px] text-red-400/60 font-normal">
                  Clears all encounters so you can test the capture loop fresh
                </span>
              </div>
              <AlertTriangle className="w-4 h-4 text-red-500" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
