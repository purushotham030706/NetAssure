import React from 'react'
import {
  IconShieldLock,
  IconDatabase,
  IconCpu,
  IconRefresh,
} from '@tabler/icons-react'
import { StatusBadge } from '../ui/StatusBadge'

interface TopBarProps {
  apiStatus: 'ok' | 'error' | 'loading'
  version?: string
  onRefreshHealth: () => void
  isChecking?: boolean
}

export function TopBar({
  apiStatus,
  version = '0.2.0',
  onRefreshHealth,
  isChecking = false,
}: TopBarProps) {
  return (
    <header className="h-12 border-b border-[#1E293B] bg-[#0E141D] px-4 flex items-center justify-between shrink-0 select-none">
      {/* Brand & Project Identity */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-xs bg-[#0284C7]/10 border border-[#0284C7]/40 flex items-center justify-center text-[#38BDF8]">
            <IconShieldLock size={16} stroke={2} />
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-sm font-bold tracking-tight text-white font-mono">
              NETASSURE
            </span>
            <span className="text-[10px] text-[#64748B] font-mono">
              v{version}
            </span>
          </div>
        </div>

        <div className="hidden lg:flex items-center gap-2 pl-3 border-l border-[#1E293B]">
          <span className="text-[11px] font-mono text-[#94A3B8]">
            SIH 2026 PS 26155
          </span>
          <span className="text-[10px] text-[#475569]">·</span>
          <span className="text-[11px] text-[#94A3B8]">
            NTRO Compliance Auditor
          </span>
        </div>
      </div>

      {/* Real-time System Telemetry Indicators */}
      <div className="flex items-center gap-3">
        {/* Framework Reference Target Indicators */}
        <div className="hidden xl:flex items-center gap-1.5 text-[10px] font-mono text-[#64748B] pr-3 border-r border-[#1E293B]">
          <span>STANDARDS:</span>
          <span className="px-1.5 py-0.5 rounded-xs bg-[#151D29] text-[#94A3B8] border border-[#1E293B]">
            NIST SP 800-53
          </span>
          <span className="px-1.5 py-0.5 rounded-xs bg-[#151D29] text-[#94A3B8] border border-[#1E293B]">
            DISA STIG
          </span>
          <span className="px-1.5 py-0.5 rounded-xs bg-[#151D29] text-[#94A3B8] border border-[#1E293B]">
            CIS
          </span>
          <span className="px-1.5 py-0.5 rounded-xs bg-[#151D29] text-[#94A3B8] border border-[#1E293B]">
            ISO 27001
          </span>
        </div>

        {/* Database Status */}
        <div className="hidden sm:flex items-center gap-1.5 text-[11px] font-mono text-[#94A3B8] px-2 py-1 bg-[#090D12] rounded-xs border border-[#1E293B]">
          <IconDatabase size={12} className="text-[#38BDF8]" stroke={1.75} />
          <span>SQLITE</span>
        </div>

        {/* Engine API Status */}
        <div className="flex items-center gap-2">
          <StatusBadge
            status={
              apiStatus === 'ok'
                ? 'ONLINE'
                : apiStatus === 'loading'
                ? 'PENDING'
                : 'OFFLINE'
            }
            label={
              apiStatus === 'ok'
                ? 'CORE ONLINE'
                : apiStatus === 'loading'
                ? 'CONNECTING'
                : 'CORE OFFLINE'
            }
            size="sm"
          />

          <button
            type="button"
            onClick={onRefreshHealth}
            disabled={isChecking}
            title="Check Engine Status"
            className="p-1 rounded-xs text-[#94A3B8] hover:text-white hover:bg-[#151D29] transition-colors border border-transparent hover:border-[#263345] cursor-pointer"
          >
            <IconRefresh
              size={14}
              stroke={1.75}
              className={isChecking ? 'animate-spin text-[#38BDF8]' : ''}
            />
          </button>
        </div>
      </div>
    </header>
  )
}
