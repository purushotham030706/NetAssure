import { RarityTier } from '../types';

export const APP_NAME = "ROVE";
export const APP_TAGLINE = "Automotive Discovery & Collection";

export const RARITY_CONFIG: Record<RarityTier, {
  name: string;
  color: string;
  badgeBg: string;
  badgeBorder: string;
  glowClass: string;
  textColor: string;
}> = {
  COMMON: {
    name: 'Common',
    color: '#94A3B8',
    badgeBg: 'bg-slate-800/80',
    badgeBorder: 'border-slate-600',
    glowClass: 'shadow-slate-500/20',
    textColor: 'text-slate-300',
  },
  UNCOMMON: {
    name: 'Uncommon',
    color: '#22C55E',
    badgeBg: 'bg-emerald-950/80',
    badgeBorder: 'border-emerald-500',
    glowClass: 'shadow-emerald-500/25',
    textColor: 'text-emerald-400',
  },
  RARE: {
    name: 'Rare',
    color: '#3B82F6',
    badgeBg: 'bg-blue-950/80',
    badgeBorder: 'border-blue-500',
    glowClass: 'shadow-blue-500/30',
    textColor: 'text-blue-400',
  },
  EPIC: {
    name: 'Epic',
    color: '#A855F7',
    badgeBg: 'bg-purple-950/80',
    badgeBorder: 'border-purple-500',
    glowClass: 'shadow-purple-500/35',
    textColor: 'text-purple-400',
  },
  LEGENDARY: {
    name: 'Legendary',
    color: '#F59E0B',
    badgeBg: 'bg-amber-950/80',
    badgeBorder: 'border-amber-400',
    glowClass: 'shadow-amber-500/40',
    textColor: 'text-amber-300',
  },
  MYTHIC: {
    name: 'Mythic',
    color: '#EC4899',
    badgeBg: 'bg-pink-950/80',
    badgeBorder: 'border-pink-500',
    glowClass: 'shadow-pink-500/45',
    textColor: 'text-pink-300',
  },
};
