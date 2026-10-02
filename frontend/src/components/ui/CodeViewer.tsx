import React, { useState } from 'react'
import { IconCopy, IconCheck, IconFileCode } from '@tabler/icons-react'

interface CodeViewerProps {
  content?: string
  code?: string
  title?: string
  filename?: string
  highlightLines?: number[]
  maxHeight?: string
  showLineNumbers?: boolean
}

export function CodeViewer({
  content,
  code,
  title,
  filename,
  highlightLines = [],
  maxHeight = '100%',
  showLineNumbers = true,
}: CodeViewerProps) {
  const [copied, setCopied] = useState(false)
  const textContent = code ?? content ?? ''
  const displayTitle = filename ?? title ?? 'Configuration Artifact'
  const lines = textContent.split('\n')

  const handleCopy = () => {
    navigator.clipboard.writeText(textContent)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }

  return (
    <div className="h-full flex flex-col border border-[#1E293B] rounded-xs bg-[#090D12] overflow-hidden text-xs font-mono">
      {/* Viewer Header */}
      <div className="flex items-center justify-between px-3 py-1.5 bg-[#0E141D] border-b border-[#1E293B] shrink-0">
        <div className="flex items-center gap-2 text-[#94A3B8]">
          <IconFileCode size={13} stroke={1.75} />
          <span className="font-semibold text-xs text-[#E2E8F0] tracking-tight">{displayTitle}</span>
          <span className="text-[10px] text-[#64748B]">({lines.length} lines)</span>
        </div>

        <button
          type="button"
          onClick={handleCopy}
          className="flex items-center gap-1 px-2 py-0.5 rounded-xs text-[11px] text-[#94A3B8] hover:text-[#E2E8F0] hover:bg-[#151D29] transition-colors cursor-pointer border border-transparent hover:border-[#263345]"
        >
          {copied ? (
            <>
              <IconCheck size={12} className="text-[#34D399]" />
              <span className="text-[#34D399]">Copied</span>
            </>
          ) : (
            <>
              <IconCopy size={12} />
              <span>Copy</span>
            </>
          )}
        </button>
      </div>

      {/* Code Text Body with Line Numbers */}
      <div
        className="flex-1 overflow-auto p-2 font-mono text-[11.5px] leading-5 text-[#E2E8F0] select-text"
        style={{ maxHeight }}
      >
        {lines.map((line, idx) => {
          const lineNo = idx + 1
          const isHighlighted = highlightLines.includes(lineNo)
          const containsRedaction = line.includes('[REDACTED]')

          return (
            <div
              key={lineNo}
              className={`flex items-start ${
                isHighlighted
                  ? 'bg-[#0284C7]/15 text-[#38BDF8]'
                  : containsRedaction
                  ? 'bg-[#D97706]/10'
                  : 'hover:bg-[#0E141D]/60'
              }`}
            >
              {showLineNumbers && (
                <span className="w-10 text-right pr-3 select-none text-[#475569] font-mono text-[10px] shrink-0 leading-5">
                  {lineNo}
                </span>
              )}

              <span className="flex-1 whitespace-pre break-all leading-5">
                {containsRedaction ? (
                  line.split(/(\[REDACTED\])/).map((part, pIdx) =>
                    part === '[REDACTED]' ? (
                      <span
                        key={pIdx}
                        className="bg-[#D97706]/20 text-[#FBBF24] px-1 py-0.2 rounded-xs border border-[#D97706]/40 font-bold"
                      >
                        [REDACTED]
                      </span>
                    ) : (
                      part
                    )
                  )
                ) : (
                  line || '\u00A0'
                )}
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
