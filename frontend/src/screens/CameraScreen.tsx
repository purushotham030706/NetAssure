import React, { useState, useRef, useEffect } from 'react';
import { Camera, X, RefreshCw, Upload, Crosshair, MapPin, AlertTriangle, Sparkles, CheckCircle2 } from 'lucide-react';
import { VehicleSimple } from '../types';

interface CameraScreenProps {
  onCapture: (payload: {
    preferred_vehicle_id?: string;
    force_low_confidence: boolean;
    latitude?: number;
    longitude?: number;
    city?: string;
    state_region?: string;
    country?: string;
    image_url?: string;
  }) => void;
  onClose: () => void;
  availableVehicles: VehicleSimple[];
}

export const CameraScreen: React.FC<CameraScreenProps> = ({
  onCapture,
  onClose,
  availableVehicles,
}) => {
  const [useLiveCamera, setUseLiveCamera] = useState(false);
  const [selectedPresetId, setSelectedPresetId] = useState<string>(
    availableVehicles.find(v => v.display_name.includes('GT3'))?.id || availableVehicles[0]?.id || ''
  );
  const [forceLowConfidence, setForceLowConfidence] = useState(false);
  const [locationCity, setLocationCity] = useState('Mysuru');
  const [locationCoords, setLocationCoords] = useState<{ lat: number; lng: number } | null>({
    lat: 12.2958,
    lng: 76.6394,
  });
  const [locationGranted, setLocationGranted] = useState(true);
  const [customImage, setCustomImage] = useState<string | null>(null);

  const videoRef = useRef<HTMLVideoElement>(null);

  // Try initiating camera stream if enabled
  useEffect(() => {
    let stream: MediaStream | null = null;
    if (useLiveCamera && navigator.mediaDevices?.getUserMedia) {
      navigator.mediaDevices
        .getUserMedia({ video: { facingMode: 'environment' } })
        .then((s) => {
          stream = s;
          if (videoRef.current) {
            videoRef.current.srcObject = s;
          }
        })
        .catch(() => {
          setUseLiveCamera(false);
        });
    }

    return () => {
      if (stream) {
        stream.getTracks().forEach((track) => track.stop());
      }
    };
  }, [useLiveCamera]);

  // Request actual browser geolocation if user clicks locate
  const handleRequestLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          setLocationCoords({
            lat: pos.coords.latitude,
            lng: pos.coords.longitude,
          });
          setLocationCity('Current Location');
          setLocationGranted(true);
        },
        () => {
          // Graceful denial fallback
          setLocationGranted(false);
          setLocationCity('Mysuru (Default)');
        }
      );
    }
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (ev) => {
        setCustomImage(ev.target?.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleShutter = () => {
    onCapture({
      preferred_vehicle_id: selectedPresetId,
      force_low_confidence: forceLowConfidence,
      latitude: locationCoords?.lat,
      longitude: locationCoords?.lng,
      city: locationCity,
      state_region: 'Karnataka',
      country: 'India',
      image_url: customImage || undefined,
    });
  };

  const currentPreset = availableVehicles.find((v) => v.id === selectedPresetId);

  return (
    <div className="fixed inset-0 z-50 bg-black flex flex-col justify-between select-none">
      {/* Top HUD Controls */}
      <div className="p-4 flex items-center justify-between z-20 bg-gradient-to-b from-black/80 to-transparent">
        <button
          onClick={onClose}
          className="w-10 h-10 rounded-full bg-black/60 border border-slate-700/80 text-white flex items-center justify-center backdrop-blur-md active:scale-95 transition-transform"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Telemetry Indicator */}
        <div className="flex items-center space-x-2 bg-black/60 border border-slate-700/80 px-3 py-1.5 rounded-full text-xs font-mono text-slate-300 backdrop-blur-md">
          <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
          <span>ROVE OPTIC AI 2.0</span>
        </div>

        {/* Location toggle */}
        <button
          onClick={handleRequestLocation}
          className="flex items-center space-x-1.5 bg-black/60 border border-slate-700/80 px-3 py-1.5 rounded-full text-xs font-mono text-slate-300 backdrop-blur-md hover:text-white"
          title="Location Permission"
        >
          <MapPin className="w-3.5 h-3.5 text-red-500" />
          <span>{locationCity}</span>
        </button>
      </div>

      {/* Main Viewfinder with Targeting Reticle */}
      <div className="relative flex-1 flex items-center justify-center overflow-hidden mx-4 my-2 rounded-3xl border border-slate-800 bg-[#07090C]">
        {/* Background Stream or Preset Image */}
        {useLiveCamera ? (
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className="absolute inset-0 w-full h-full object-cover"
          />
        ) : customImage ? (
          <img
            src={customImage}
            alt="Uploaded vehicle"
            className="absolute inset-0 w-full h-full object-cover opacity-85"
          />
        ) : currentPreset ? (
          <img
            src={currentPreset.primary_image_url || ''}
            alt={currentPreset.display_name}
            className="absolute inset-0 w-full h-full object-cover opacity-80"
          />
        ) : (
          <div className="text-slate-600 text-xs font-mono">OPTICAL SENSOR READY</div>
        )}

        {/* Viewfinder Overlays & Reticles */}
        <div className="absolute inset-0 border-2 border-white/10 pointer-events-none rounded-3xl" />
        <div className="absolute inset-x-8 top-12 bottom-12 border border-red-500/30 rounded-2xl pointer-events-none flex flex-col justify-between p-4">
          <div className="flex justify-between text-[10px] font-mono text-red-500/70">
            <span>[ TARGET: CAR SILHOUETTE ]</span>
            <span>FRAME: 60 FPS</span>
          </div>
          <div className="self-center flex flex-col items-center">
            <Crosshair className="w-12 h-12 text-red-500/80 stroke-1 animate-pulse" />
            <span className="text-[10px] font-mono text-slate-300 mt-2 bg-black/60 px-2 py-0.5 rounded backdrop-blur-sm">
              ALIGN VEHICLE PROFILE
            </span>
          </div>
          <div className="flex justify-between text-[10px] font-mono text-red-500/70">
            <span>ISO 200 • F/1.8</span>
            <span>AI CONFIDENCE OPTIMIZED</span>
          </div>
        </div>
      </div>

      {/* Bottom Controls Panel */}
      <div className="p-4 z-20 bg-gradient-to-t from-black via-black/95 to-transparent space-y-3">
        {/* Vehicle Preset Selector & Testing Controls */}
        <div className="space-y-2">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span className="font-bold uppercase tracking-wider text-[10px] text-slate-300">
              Demo Preset Scanner
            </span>
            <label className="flex items-center space-x-1.5 cursor-pointer text-[11px] text-amber-400 hover:text-amber-300">
              <input
                type="checkbox"
                checked={forceLowConfidence}
                onChange={(e) => setForceLowConfidence(e.target.checked)}
                className="rounded border-slate-700 bg-slate-900 text-amber-500 focus:ring-0 w-3.5 h-3.5"
              />
              <span>Simulate Low Confidence</span>
            </label>
          </div>

          {/* Quick preset pills carousel */}
          <div className="flex space-x-2 overflow-x-auto pb-1 no-scrollbar">
            {availableVehicles.map((veh) => {
              const isSelected = selectedPresetId === veh.id && !customImage;
              return (
                <button
                  key={veh.id}
                  onClick={() => {
                    setSelectedPresetId(veh.id);
                    setCustomImage(null);
                  }}
                  className={`px-3 py-1.5 rounded-full text-xs font-semibold whitespace-nowrap transition-all flex items-center space-x-1.5 border ${
                    isSelected
                      ? 'bg-red-600 border-red-500 text-white shadow-md shadow-red-600/30'
                      : 'bg-slate-900/80 border-slate-800 text-slate-400 hover:text-white'
                  }`}
                >
                  <span>{veh.display_name}</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Shutter Bar with Upload & Camera options */}
        <div className="flex items-center justify-around pt-2">
          {/* File Upload Button */}
          <label className="w-12 h-12 rounded-full bg-slate-900 border border-slate-700 text-slate-300 hover:text-white flex items-center justify-center cursor-pointer active:scale-95 transition-transform" title="Upload Photo">
            <input
              type="file"
              accept="image/*"
              className="hidden"
              onChange={handleFileUpload}
            />
            <Upload className="w-5 h-5" />
          </label>

          {/* Master Shutter Button */}
          <button
            onClick={handleShutter}
            className="w-20 h-20 rounded-full border-4 border-white flex items-center justify-center p-1 group active:scale-90 transition-transform shadow-2xl shadow-red-600/50"
            title="Scan & Reveal"
          >
            <div className="w-full h-full rounded-full bg-red-600 group-hover:bg-red-500 flex items-center justify-center transition-colors">
              <Camera className="w-8 h-8 text-white" />
            </div>
          </button>

          {/* Toggle Live Stream vs Presets */}
          <button
            onClick={() => setUseLiveCamera(!useLiveCamera)}
            className={`w-12 h-12 rounded-full border flex items-center justify-center active:scale-95 transition-transform ${
              useLiveCamera
                ? 'bg-green-600 border-green-500 text-white'
                : 'bg-slate-900 border-slate-700 text-slate-300 hover:text-white'
            }`}
            title="Toggle Live WebCam"
          >
            <RefreshCw className="w-5 h-5" />
          </button>
        </div>
      </div>
    </div>
  );
};
