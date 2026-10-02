import React from 'react'

interface SectionHeaderProps {
  title: string
  subtitle?: string
  badge?: string | number
  count?: number
  icon?: React.ComponentType<{ size: number; stroke?: number; className?: string }>
  action?: React.ReactNode
}

export function SectionHeader({
  title,
  subtitle,
  badge,
  count,
  icon: Icon,
  action,
}: SectionHeaderProps) {
  const displayBadge = count !== undefined ? count : badge

  return (
    <div className="flex items-center justify-between pb-2 mb-3 border-b border-[#1E293B] px-3 pt-3">
      <div className="flex items-center gap-2">
        {Icon && <Icon size={14} className="text-[#38BDF8]" stroke={1.75} />}
        <h3 className="text-xs font-semibold uppercase tracking-wider text-[#E2E8F0] font-mono">
          {title}
        </h3>
        {displayBadge !== undefined && (
          <span className="px-1.5 py-0.2 rounded-xs text-[10px] font-mono bg-[#151D29] text-[#38BDF8] border border-[#263345]">
            {displayBadge}
          </span>
        )}
        {subtitle && <span className="text-xs text-[#64748B]">{subtitle}</span>}
      </div>
      {action && <div>{action}</div>}
    </div>
  )
}
