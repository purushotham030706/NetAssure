import React from 'react';
import { Home, Compass, Camera, Award, MapPin } from 'lucide-react';

export type NavTab = 'home' | 'collection' | 'camera' | 'map' | 'achievements';

interface BottomNavProps {
  currentTab: NavTab;
  onSelectTab: (tab: NavTab) => void;
  onOpenCapture: () => void;
}

export const BottomNav: React.FC<BottomNavProps> = ({
  currentTab,
  onSelectTab,
  onOpenCapture,
}) => {
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-40 bg-[#090B0E]/95 backdrop-blur-lg border-t border-[#1E2532] pb-safe">
      <div className="max-w-md mx-auto px-4 h-16 flex items-center justify-between relative">
        {/* Home */}
        <button
          onClick={() => onSelectTab('home')}
          className={`flex flex-col items-center justify-center flex-1 py-1 transition-colors ${
            currentTab === 'home' ? 'text-red-500 font-bold' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Home className="w-5 h-5 mb-0.5" />
          <span className="text-[10px] tracking-wider uppercase font-semibold">Home</span>
        </button>

        {/* Collection / Garage */}
        <button
          onClick={() => onSelectTab('collection')}
          className={`flex flex-col items-center justify-center flex-1 py-1 transition-colors ${
            currentTab === 'collection' ? 'text-red-500 font-bold' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Compass className="w-5 h-5 mb-0.5" />
          <span className="text-[10px] tracking-wider uppercase font-semibold">Garage</span>
        </button>

        {/* Central Tactical Camera Button */}
        <div className="flex-1 flex justify-center -mt-6">
          <button
            onClick={onOpenCapture}
            className="w-14 h-14 rounded-full bg-red-600 hover:bg-red-500 active:scale-95 text-white flex items-center justify-center shadow-lg shadow-red-600/50 border-4 border-[#090B0E] transition-all duration-200 group"
            title="Scan & Collect Car"
          >
            <Camera className="w-6 h-6 group-hover:scale-110 transition-transform" />
          </button>
        </div>

        {/* Map */}
        <button
          onClick={() => onSelectTab('map')}
          className={`flex flex-col items-center justify-center flex-1 py-1 transition-colors ${
            currentTab === 'map' ? 'text-red-500 font-bold' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <MapPin className="w-5 h-5 mb-0.5" />
          <span className="text-[10px] tracking-wider uppercase font-semibold">Map</span>
        </button>

        {/* Achievements */}
        <button
          onClick={() => onSelectTab('achievements')}
          className={`flex flex-col items-center justify-center flex-1 py-1 transition-colors ${
            currentTab === 'achievements' ? 'text-red-500 font-bold' : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          <Award className="w-5 h-5 mb-0.5" />
          <span className="text-[10px] tracking-wider uppercase font-semibold">Badges</span>
        </button>
      </div>
    </nav>
  );
};
