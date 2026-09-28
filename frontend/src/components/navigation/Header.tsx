import React from 'react';
import { Settings as SettingsIcon, Zap } from 'lucide-react';
import { APP_NAME } from '../../services/branding';
import { Progression } from '../../types';

interface HeaderProps {
  progression?: Progression | null;
  onOpenSettings: () => void;
  onOpenProfile: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  progression,
  onOpenSettings,
  onOpenProfile,
}) => {
  return (
    <header className="sticky top-0 z-40 bg-[#090B0E]/90 backdrop-blur-md border-b border-[#1E2532] px-4 py-3">
      <div className="max-w-md mx-auto flex items-center justify-between">
        {/* Brand */}
        <div className="flex items-center space-x-2">
          <div className="w-8 h-8 rounded-lg bg-red-600 flex items-center justify-center font-black text-white text-lg tracking-tighter shadow-lg shadow-red-600/30">
            R
          </div>
          <div>
            <h1 className="text-lg font-black tracking-widest text-white m-0 p-0 leading-none">
              {APP_NAME}
            </h1>
            <span className="text-[10px] uppercase tracking-widest text-red-500 font-bold block leading-tight">
              Automotive ID
            </span>
          </div>
        </div>

        {/* User Level Badge & Settings */}
        <div className="flex items-center space-x-2">
          {progression && (
            <button
              onClick={onOpenProfile}
              className="flex items-center space-x-1.5 bg-[#12161F] hover:bg-[#1A202C] border border-[#252D3D] rounded-full px-2.5 py-1 transition-colors"
            >
              <Zap className="w-3.5 h-3.5 text-amber-400 fill-amber-400" />
              <span className="text-xs font-bold text-white">
                LVL {progression.current_level}
              </span>
              <span className="text-[10px] text-slate-400 hidden sm:inline">
                • {progression.total_xp} XP
              </span>
            </button>
          )}

          <button
            onClick={onOpenSettings}
            className="p-2 text-slate-400 hover:text-white bg-[#12161F] hover:bg-[#1A202C] border border-[#252D3D] rounded-full transition-colors"
            title="Settings"
          >
            <SettingsIcon className="w-4 h-4" />
          </button>
        </div>
      </div>
    </header>
  );
};
