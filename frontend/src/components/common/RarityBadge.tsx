import React from 'react';
import { RarityTier } from '../../types';
import { RARITY_CONFIG } from '../../services/branding';

interface RarityBadgeProps {
  rarity: RarityTier | string;
  size?: 'sm' | 'md' | 'lg';
  showGlow?: boolean;
  className?: string;
}

export const RarityBadge: React.FC<RarityBadgeProps> = ({
  rarity,
  size = 'md',
  showGlow = false,
  className = '',
}) => {
  const tierKey = (rarity?.toUpperCase() || 'COMMON') as RarityTier;
  const config = RARITY_CONFIG[tierKey] || RARITY_CONFIG.COMMON;

  const sizeClasses = {
    sm: 'text-[10px] px-2 py-0.5 tracking-wider font-bold',
    md: 'text-xs px-2.5 py-1 tracking-widest font-extrabold',
    lg: 'text-sm px-4 py-1.5 tracking-widest font-black',
  }[size];

  const glowStyle = showGlow
    ? {
        boxShadow: `0 0 16px ${config.color}50`,
      }
    : {};

  return (
    <span
      className={`inline-flex items-center uppercase rounded-full border border-opacity-70 backdrop-blur-md transition-all duration-300 ${config.badgeBg} ${config.badgeBorder} ${config.textColor} ${sizeClasses} ${className}`}
      style={glowStyle}
    >
      <span
        className="w-1.5 h-1.5 rounded-full mr-1.5 animate-pulse"
        style={{ backgroundColor: config.color }}
      />
      {config.name}
    </span>
  );
};
