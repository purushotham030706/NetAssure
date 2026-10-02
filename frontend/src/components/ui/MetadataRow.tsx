import React, { useState } from 'react'
import { IconCopy, IconCheck } from '@tabler/icons-react'

interface MetadataRowProps {
  label: string
  value: React.ReactNode
  copyValue?: string
  copyable?: boolean
  monospace?: boolean
  highlight?: boolean
  subtext?: string
}

export function MetadataRow({
  label,
  value,
  copyValue,
  copyable = false,
  monospace = true,
  highlight = false,
  subtext,
}: MetadataRowProps) {
  const [copied, setCopied] = useState(false)

  const handleCopy = () => {
    const textToCopy = copyValue ?? (typeof value === 'string' || typeof value === 'number' ? String(value) : '')
    if (textToCopy) {
      navigator.clipboard.writeText(textToCopy)
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    }
  }

  const titleStr = typeof value === 'string' || typeof value === 'number' ? String(value) : undefined

  return (
    <div className="flex items-center justify-between py-1.5 px-2.5 text-xs border-b border-[#1E293B]/60 hover:bg-[#151D29]/50 transition-colors">
      <div className="flex flex-col">
        <span className="text-[#94A3B8] font-medium tracking-tight text-[11px] uppercase">
          {label}
        </span>
        {subtext && <span className="text-[10px] text-[#64748B]">{subtext}</span>}
      </div>

      <div className="flex items-center gap-2 max-w-[70%]">
        <span
          className={`truncate select-all ${
            monospace ? 'font-mono text-[11px]' : 'font-sans'
          } ${highlight ? 'text-[#38BDF8] font-semibold' : 'text-[#E2E8F0]'}`}
          title={titleStr}
        >
          {value}
        </span>

        {copyable && (
          <button
            type="button"
            onClick={handleCopy}
            className="p-1 rounded-xs text-[#64748B] hover:text-[#E2E8F0] hover:bg-[#1E293B] transition-colors shrink-0 cursor-pointer"
            title="Copy to clipboard"
          >
            {copied ? (
              <IconCheck size={12} className="text-[#34D399]" stroke={2} />
            ) : (
              <IconCopy size={12} stroke={1.75} />
            )}
          </button>
        )}
      </div>
    </div>
  )
}
