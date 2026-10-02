import React from 'react'
import { IconServer, IconRouter, IconShieldLock, IconHelpCircle } from '@tabler/icons-react'

interface VendorChipProps {
  vendor: string
  deviceType?: string
  confidence?: number
}

export function VendorChip({ vendor, deviceType, confidence }: VendorChipProps) {
  const norm = (vendor || 'UNKNOWN').toLowerCase()

  let Icon = IconServer
  let label = vendor.toUpperCase()
  let badgeStyle = 'bg-[#151D29] text-[#E2E8F0] border-[#263345]'

  if (norm === 'cisco') {
    Icon = IconRouter
    label = 'CISCO IOS-XE'
    badgeStyle = 'bg-[#0369A1]/15 text-[#38BDF8] border-[#0284C7]/50'
  } else if (norm === 'fortinet') {
    Icon = IconShieldLock
    label = 'FORTINET FORTIOS'
    badgeStyle = 'bg-[#DC2626]/15 text-[#F87171] border-[#DC2626]/40'
  } else if (norm === 'juniper') {
    Icon = IconServer
    label = 'JUNIPER JUNOS'
    badgeStyle = 'bg-[#4F46E5]/15 text-[#A5B4FC] border-[#4F46E5]/40'
  } else {
    Icon = IconHelpCircle
    label = 'UNKNOWN VENDOR'
    badgeStyle = 'bg-[#D97706]/15 text-[#FBBF24] border-[#D97706]/40'
  }

  return (
    <div
      className={`inline-flex items-center gap-2 px-2.5 py-1 rounded-xs border text-xs font-mono font-medium ${badgeStyle}`}
    >
      <Icon size={14} stroke={1.75} />
      <span>{label}</span>
      {deviceType && deviceType !== 'other' && (
        <span className="text-[10px] text-[#94A3B8] uppercase px-1 py-0.2 bg-[#090D12] rounded-xs border border-[#1E293B]">
          {deviceType}
        </span>
      )}
      {confidence !== undefined && confidence > 0 && (
        <span className="text-[10px] text-[#38BDF8] font-bold">
          {Math.round(confidence * 100)}%
        </span>
      )}
    </div>
  )
}
