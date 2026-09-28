import React, { useState, useEffect } from 'react';
import { api } from './services/api';
import {
  UserStats,
  VehicleSimple,
  IdentificationResponse,
  DiscoveryResult
} from './types';

import { Header } from './components/navigation/Header';
import { BottomNav, NavTab } from './components/navigation/BottomNav';
import { HomeScreen } from './screens/HomeScreen';
import { CameraScreen } from './screens/CameraScreen';
import { AnalysisScreen } from './screens/AnalysisScreen';
import { DiscoveryRevealScreen } from './screens/DiscoveryRevealScreen';
import { VehicleDetailScreen } from './screens/VehicleDetailScreen';
import { CollectionScreen } from './screens/CollectionScreen';
import { AchievementsScreen } from './screens/AchievementsScreen';
import { DiscoveryMapScreen } from './screens/DiscoveryMapScreen';
import { ProfileScreen } from './screens/ProfileScreen';
import { SettingsScreen } from './screens/SettingsScreen';

export function App() {
  const [currentTab, setCurrentTab] = useState<NavTab>('home');
  const [stats, setStats] = useState<UserStats | null>(null);
  const [availableVehicles, setAvailableVehicles] = useState<VehicleSimple[]>([]);

  // Overlays / Modal States
  const [isCameraOpen, setIsCameraOpen] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [identificationResult, setIdentificationResult] = useState<IdentificationResponse | null>(null);
  const [activeCapturePayload, setActiveCapturePayload] = useState<any>(null);

  const [discoveryResult, setDiscoveryResult] = useState<DiscoveryResult | null>(null);
  const [selectedVehicleId, setSelectedVehicleId] = useState<string | null>(null);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const [collectionRarityFilter, setCollectionRarityFilter] = useState<string>('ALL');

  const refreshDashboardData = () => {
    api.getStats().then(setStats).catch(() => {});
    api.getVehicles().then(setAvailableVehicles).catch(() => {});
  };

  useEffect(() => {
    refreshDashboardData();
  }, []);

  // 1. User taps shutter on Camera
  const handleShutterCapture = async (payload: {
    preferred_vehicle_id?: string;
    force_low_confidence: boolean;
    latitude?: number;
    longitude?: number;
    city?: string;
    state_region?: string;
    country?: string;
    image_url?: string;
  }) => {
    setIsCameraOpen(false);
    setIsAnalyzing(true);
    setActiveCapturePayload(payload);

    try {
      const res = await api.identifyVehicle(payload);
      setIdentificationResult(res);
    } catch {
      setIsAnalyzing(false);
      alert('Identification service unavailable. Check backend connection.');
    }
  };

  // 2. User confirms vehicle identity from analysis
  const handleConfirmVehicle = async (confirmedVehicleId: string) => {
    setIsAnalyzing(false);
    try {
      const res = await api.confirmCapture({
        vehicle_id: confirmedVehicleId,
        captured_image_url: activeCapturePayload?.image_url,
        latitude: activeCapturePayload?.latitude,
        longitude: activeCapturePayload?.longitude,
        city: activeCapturePayload?.city,
        state_region: activeCapturePayload?.state_region,
        country: activeCapturePayload?.country,
      });

      setDiscoveryResult(res);
      refreshDashboardData();
    } catch {
      alert('Failed to record encounter. Please try again.');
    }
  };

  return (
    <div className="min-h-screen bg-[#090B0E] text-slate-100 flex flex-col font-sans selection:bg-red-600 selection:text-white">
      {/* Top Header */}
      <Header
        progression={stats?.progression}
        onOpenSettings={() => setIsSettingsOpen(true)}
        onOpenProfile={() => setIsProfileOpen(true)}
      />

      {/* Main Tab Screen Content */}
      <main className="flex-1 max-w-md w-full mx-auto pb-4">
        {currentTab === 'home' && (
          <HomeScreen
            stats={stats}
            onOpenCapture={() => setIsCameraOpen(true)}
            onViewCollection={(tier) => {
              setCollectionRarityFilter(tier || 'ALL');
              setCurrentTab('collection');
            }}
            onViewVehicle={(id) => setSelectedVehicleId(id)}
            onOpenMap={() => setCurrentTab('map')}
            onOpenAchievements={() => setCurrentTab('achievements')}
          />
        )}

        {currentTab === 'collection' && (
          <CollectionScreen
            initialRarityFilter={collectionRarityFilter}
            onSelectVehicle={(id) => setSelectedVehicleId(id)}
            onOpenCapture={() => setIsCameraOpen(true)}
          />
        )}

        {currentTab === 'map' && (
          <DiscoveryMapScreen
            onSelectVehicle={(id) => setSelectedVehicleId(id)}
            onOpenCapture={() => setIsCameraOpen(true)}
          />
        )}

        {currentTab === 'achievements' && (
          <AchievementsScreen />
        )}
      </main>

      {/* Bottom Sticky Mobile Navigation */}
      <BottomNav
        currentTab={currentTab}
        onSelectTab={(tab) => {
          if (tab === 'collection') {
            setCollectionRarityFilter('ALL');
          }
          setCurrentTab(tab);
        }}
        onOpenCapture={() => setIsCameraOpen(true)}
      />

      {/* Overlay Screen: Camera Viewfinder */}
      {isCameraOpen && (
        <CameraScreen
          onCapture={handleShutterCapture}
          onClose={() => setIsCameraOpen(false)}
          availableVehicles={availableVehicles}
        />
      )}

      {/* Overlay Screen: AI Identification / Scanning Analysis */}
      {isAnalyzing && (
        <AnalysisScreen
          identification={identificationResult}
          onConfirm={handleConfirmVehicle}
          onCancel={() => {
            setIsAnalyzing(false);
            setIdentificationResult(null);
          }}
        />
      )}

      {/* Overlay Screen: Discovery Reveal */}
      {discoveryResult && (
        <DiscoveryRevealScreen
          discovery={discoveryResult}
          onViewDetails={(id) => {
            setDiscoveryResult(null);
            setSelectedVehicleId(id);
          }}
          onViewCollection={() => {
            setDiscoveryResult(null);
            setCollectionRarityFilter('ALL');
            setCurrentTab('collection');
          }}
          onCaptureAnother={() => {
            setDiscoveryResult(null);
            setIsCameraOpen(true);
          }}
        />
      )}

      {/* Modal Screen: Full Vehicle Detail Page */}
      {selectedVehicleId && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-[#090B0E]">
          <VehicleDetailScreen
            vehicleId={selectedVehicleId}
            onBack={() => setSelectedVehicleId(null)}
          />
        </div>
      )}

      {/* Modal Screen: Spotter Profile */}
      {isProfileOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-[#090B0E]">
          <ProfileScreen
            stats={stats}
            onBack={() => setIsProfileOpen(false)}
            onOpenAchievements={() => {
              setIsProfileOpen(false);
              setCurrentTab('achievements');
            }}
          />
        </div>
      )}

      {/* Modal Screen: Settings */}
      {isSettingsOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-[#090B0E]">
          <SettingsScreen
            onBack={() => setIsSettingsOpen(false)}
            onRefreshData={refreshDashboardData}
          />
        </div>
      )}
    </div>
  );
}

export default App;
