import React from 'react'
import {
  IconCircleCheck,
  IconAlertCircle,
  IconAlertTriangle,
  IconMinus,
  IconClock,
  IconCheck,
} from '@tabler/icons-react'

export type StatusType =
  | 'PASS'
  | 'FAIL'
  | 'UNKNOWN'
  | 'NOT_APPLICABLE'
  | 'READY_FOR_AUDIT'
  | 'INGESTED'
  | 'STORED'
  | 'PENDING'
  | 'ONLINE'
  | 'OFFLINE'
  | 'PRESENT'
  | 'ABSENT'
  | 'CONFLICT'

interface StatusBadgeProps {
  status: StatusType | string
  label?: string
  size?: 'sm' | 'md'
}

export function StatusBadge({ status, label, size = 'sm' }: StatusBadgeProps) {
  const norm = (status || '').toUpperCase()
  const displayLabel = label || norm.replace(/_/g, ' ')

  let bg = 'bg-[#1E293B]'
  let text = 'text-[#94A3B8]'
  let border = 'border-[#334155]'
  let Icon = IconMinus

  switch (norm) {
    case 'PASS':
    case 'ONLINE':
    case 'PRESENT':
      bg = 'bg-[#064E3B]/40'
      text = 'text-[#34D399]'
      border = 'border-[#059669]/60'
      Icon = IconCircleCheck
      break
    case 'FAIL':
    case 'OFFLINE':
    case 'CONFLICT':
      bg = 'bg-[#450A0A]/40'
      text = 'text-[#F87171]'
      border = 'border-[#DC2626]/60'
      Icon = IconAlertCircle
      break
    case 'UNKNOWN':
      bg = 'bg-[#451A03]/40'
      text = 'text-[#FBBF24]'
      border = 'border-[#D97706]/60'
      Icon = IconAlertTriangle
      break
    case 'ABSENT':
      bg = 'bg-[#1E293B]/60'
      text = 'text-[#94A3B8]'
      border = 'border-[#334155]'
      Icon = IconMinus
      break
    case 'READY_FOR_AUDIT':
    case 'INGESTED':
    case 'STORED':
      bg = 'bg-[#0c4a6e]/30'
      text = 'text-[#38BDF8]'
      border = 'border-[#0284C7]/50'
      Icon = IconCheck
      break
    case 'PENDING':
      bg = 'bg-[#1e1b4b]/40'
      text = 'text-[#A5B4FC]'
      border = 'border-[#4F46E5]/40'
      Icon = IconClock
      break
    case 'NOT_APPLICABLE':
    default:
      bg = 'bg-[#1E293B]/60'
      text = 'text-[#94A3B8]'
      border = 'border-[#334155]'
      Icon = IconMinus
      break
  }

  const sizeClass =
    size === 'sm'
      ? 'px-2 py-0.5 text-[11px] gap-1.5'
      : 'px-2.5 py-1 text-xs gap-2'

  return (
    <span
      className={`inline-flex items-center font-mono font-medium rounded-xs border tracking-tight ${sizeClass} ${bg} ${text} ${border}`}
    >
      <Icon size={size === 'sm' ? 12 : 14} stroke={1.75} />
      <span>{displayLabel}</span>
    </span>
  )
}
