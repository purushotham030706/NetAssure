import React from 'react'
import {
  IconFileUpload,
  IconServer,
  IconShieldCheck,
  IconBrain,
  IconFileSpreadsheet,
  IconReceipt2,
  IconActivity,
} from '@tabler/icons-react'

export type NavView = 'upload' | 'configs' | 'audits' | 'diagnostics'

interface NavItem {
  id: string
  label: string
  icon: React.ComponentType<{ size: number; stroke?: number; className?: string }>
  activeView?: NavView
  disabled?: boolean
  stageBadge?: string
}

const NAV_ITEMS: NavItem[] = [
  {
    id: 'upload',
    label: 'Ingestion Workbench',
    icon: IconFileUpload,
    activeView: 'upload',
  },
  {
    id: 'configs',
    label: 'Configurations & Fleet',
    icon: IconServer,
    activeView: 'configs',
  },
  {
    id: 'audits',
    label: 'Compliance Audits',
    icon: IconShieldCheck,
    activeView: 'audits',
    disabled: false,
  },
  {
    id: 'training',
    label: 'Unknown Syntax Gate',
    icon: IconBrain,
    disabled: true,
    stageBadge: 'Phase 6',
  },
  {
    id: 'reports',
    label: 'Audit Reports',
    icon: IconFileSpreadsheet,
    disabled: true,
    stageBadge: 'Phase 8',
  },
  {
    id: 'ledger',
    label: 'Hash-Chain Ledger',
    icon: IconReceipt2,
    disabled: true,
    stageBadge: 'Phase 8',
  },
  {
    id: 'diagnostics',
    label: 'System Diagnostics',
    icon: IconActivity,
    activeView: 'diagnostics',
  },
]

interface SidebarProps {
  currentView: NavView
  onSelectView: (view: NavView) => void
}

export function Sidebar({ currentView, onSelectView }: SidebarProps) {
  return (
    <aside className="w-60 border-r border-[#1E293B] bg-[#0E141D] flex flex-col justify-between shrink-0 select-none">
      {/* Navigation Sections */}
      <div className="flex flex-col py-3">
        <div className="px-3 pb-2 text-[10px] font-mono uppercase tracking-wider text-[#64748B]">
          Workspace Modules
        </div>

        <nav className="flex flex-col gap-0.5 px-2">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon
            const isActive = item.activeView === currentView

            if (item.disabled) {
              return (
                <div
                  key={item.id}
                  className="flex items-center justify-between px-2.5 py-1.5 rounded-xs text-xs text-[#475569] font-medium cursor-not-allowed group"
                  title={`${item.label} (Scheduled for ${item.stageBadge})`}
                >
                  <div className="flex items-center gap-2.5">
                    <Icon size={15} stroke={1.5} className="text-[#334155]" />
                    <span>{item.label}</span>
                  </div>
                  {item.stageBadge && (
                    <span className="text-[9px] font-mono px-1 py-0.2 rounded-xs bg-[#151D29] text-[#64748B] border border-[#1E293B]">
                      {item.stageBadge}
                    </span>
                  )}
                </div>
              )
            }

            return (
              <button
                key={item.id}
                type="button"
                onClick={() => item.activeView && onSelectView(item.activeView)}
                className={`flex items-center justify-between px-2.5 py-1.5 rounded-xs text-xs font-medium transition-colors cursor-pointer text-left ${
                  isActive
                    ? 'bg-[#151D29] text-[#38BDF8] border-l-2 border-[#0284C7]'
                    : 'text-[#94A3B8] hover:text-[#E2E8F0] hover:bg-[#151D29]/60'
                }`}
              >
                <div className="flex items-center gap-2.5">
                  <Icon
                    size={15}
                    stroke={isActive ? 2 : 1.75}
                    className={isActive ? 'text-[#38BDF8]' : 'text-[#64748B]'}
                  />
                  <span>{item.label}</span>
                </div>
              </button>
            )
          })}
        </nav>
      </div>

      {/* Workstation Footer Context */}
      <div className="p-3 border-t border-[#1E293B] text-[10px] font-mono text-[#64748B] flex flex-col gap-1">
        <div className="flex items-center justify-between">
          <span>PIPELINE:</span>
          <span className="text-[#94A3B8]">INGESTION READY</span>
        </div>
        <div className="flex items-center justify-between">
          <span>PARSERS:</span>
          <span className="text-[#38BDF8]">INDENT_CLI</span>
        </div>
      </div>
    </aside>
  )
}
