import React, { useState, useEffect } from 'react'
import {
  IconCheck,
  IconCopy,
  IconAlertTriangle,
  IconTerminal2,
  IconLayersLinked,
} from '@tabler/icons-react'
import { StatusBadge } from './ui/StatusBadge'

export function EvidenceInspector({ auditId, findingId }: { auditId: string, findingId: string }) {
  const [evidence, setEvidence] = useState<any | null>(null)
  const [loading, setLoading] = useState(false)
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    if (!auditId || !findingId) return
    const fetchEv = async () => {
      setLoading(true)
      try {
        const url = `/audits/${auditId}/findings/${findingId}/evidence`
        let res = await fetch(url)
        if (!res.ok) {
           res = await fetch(`http://127.0.0.1:8000${url}`)
        }
        const data = await res.json()
        setEvidence(data)
      } catch (err) {
        console.error(err)
        setEvidence(null)
      } finally {
        setLoading(false)
      }
    }
    fetchEv()
  }, [auditId, findingId])

  const copyRemediation = (commands: string[]) => {
    navigator.clipboard.writeText(commands.join('\n'))
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  if (loading) return <div className="p-4 text-xs text-[#64748B]">Loading evidence chain...</div>
  if (!evidence) return <div className="p-4 text-xs text-[#64748B]">Failed to load evidence chain.</div>

  const rems = evidence.remediations || []
  
  return (
    <div className="space-y-4">
      {/* Learned Pack Marker */}
      {evidence.canonical_facts?.some((f: any) => f.source?.origin === 'learned') && (
        <div className="bg-[#151D29] border border-[#38BDF8] p-2 rounded-xs flex items-center gap-2">
          <IconLayersLinked size={14} className="text-[#38BDF8]" />
          <span className="text-[#38BDF8] text-[10px] font-bold uppercase tracking-wider">
            Canonical Fact Originated From Learned/Approved Pack
          </span>
        </div>
      )}

      {/* Raw Config */}
      <div className="border border-[#1E293B] rounded-xs bg-[#090D12] overflow-hidden">
        <div className="p-2 bg-[#151D29] border-b border-[#1E293B] flex justify-between items-center text-[11px] text-[#38BDF8] font-bold uppercase tracking-wider">
          <span>1. Raw Configuration Evidence</span>
          <span className="text-[#94A3B8] font-normal">{evidence.parsed_statements?.length || 0} line(s)</span>
        </div>
        <div className="p-2.5 space-y-2">
          {evidence.parsed_statements?.length > 0 ? evidence.parsed_statements.map((s: any, idx: number) => (
             <div key={idx} className="bg-[#0E141D] p-2 rounded-xs border border-[#1E293B] space-y-1">
                <div className="flex items-center justify-between text-[10px] text-[#64748B]">
                  <span className="text-[#38BDF8] font-bold">Line {s.line_no}</span>
                  {s.context?.length > 0 && <span>{s.context.join(' > ')}</span>}
                </div>
                <pre className="text-white text-xs select-text font-mono overflow-x-auto">{s.raw}</pre>
             </div>
          )) : <div className="text-[11px] text-[#64748B] italic">No direct raw statement found.</div>}
        </div>
      </div>

      {/* Canonical Fact */}
      <div className="border border-[#1E293B] rounded-xs bg-[#090D12] overflow-hidden">
        <div className="p-2 bg-[#151D29] border-b border-[#1E293B] text-[11px] text-[#38BDF8] font-bold uppercase tracking-wider">
          2. Canonical Security Fact
        </div>
        <div className="p-2.5 space-y-2">
          {evidence.canonical_facts?.length > 0 ? evidence.canonical_facts.map((f: any, idx: number) => (
            <div key={idx} className="text-[11px] bg-[#0E141D] border border-[#1E293B] p-2 rounded-xs grid grid-cols-2 gap-2">
              <div>
                <span className="text-[#64748B]">Field:</span>
                <div className="text-white font-bold select-text">{f.field}</div>
              </div>
              <div>
                <span className="text-[#64748B]">State:</span>
                <div><StatusBadge status={f.state} size="sm" /></div>
              </div>
              <div className="col-span-2">
                <span className="text-[#64748B]">Value:</span>
                <div className="text-[#A7F3D0] font-bold font-mono bg-[#090D12] p-1 mt-1 border border-[#1E293B] inline-block rounded-xs">
                  {JSON.stringify(f.value)}
                </div>
              </div>
            </div>
          )) : <div className="text-[11px] text-[#64748B]">No canonical fact resolved.</div>}
        </div>
      </div>
      
      {/* Condition Evaluation */}
      <div className="border border-[#1E293B] rounded-xs bg-[#090D12] overflow-hidden">
        <div className="p-2 bg-[#151D29] border-b border-[#1E293B] text-[11px] text-[#38BDF8] font-bold uppercase tracking-wider">
          3. Condition Evaluation
        </div>
        <div className="p-2.5 space-y-2 text-[11px]">
          {evidence.condition_evaluations?.map((ce: any, idx: number) => (
            <div key={idx} className="bg-[#0E141D] border border-[#1E293B] p-2 rounded-xs">
              <div className="mb-1"><span className="text-[#64748B]">Condition:</span> <span className="text-white font-mono">{ce.condition}</span></div>
              <div className="mb-1"><span className="text-[#64748B]">Expected:</span> <span className="text-[#38BDF8] font-mono">{JSON.stringify(ce.expected)}</span></div>
              <div className="mb-1"><span className="text-[#64748B]">Actual:</span> <span className="text-[#A7F3D0] font-mono">{JSON.stringify(ce.actual)}</span></div>
              <div className="mt-2 text-[#94A3B8] italic">{ce.message}</div>
            </div>
          ))}
        </div>
      </div>
      
      {/* Deterministic Remediation Engine */}
      {rems.length > 0 && evidence.verdict === 'FAIL' && (
        <div className="border border-[#DC2626]/40 bg-[#450A0A]/20 p-3 rounded-xs space-y-3 mt-4">
          <div className="flex items-center justify-between text-xs font-bold text-[#FDA4AF]">
            <div className="flex items-center gap-1.5">
              <IconTerminal2 size={14} className="text-[#F43F5E]" />
              <span>4. DETERMINISTIC REMEDIATION TEMPLATE</span>
            </div>
            {rems[0].action_type !== 'manual' && (
              <button
                onClick={() => copyRemediation(rems[0].commands)}
                className="flex items-center gap-1 bg-[#DC2626]/20 hover:bg-[#DC2626]/40 border border-[#DC2626]/40 px-2 py-1 rounded-xs transition-colors cursor-pointer"
              >
                {copied ? <IconCheck size={12} className="text-[#A7F3D0]" /> : <IconCopy size={12} />}
                <span className="text-[10px]">{copied ? 'COPIED' : 'COPY COMMANDS'}</span>
              </button>
            )}
          </div>
          
          {rems.map((rem: any, idx: number) => (
            <div key={idx} className="space-y-3">
              <div className="text-xs text-[#E2E8F0]">
                {rem.description}
              </div>
              
              {rem.warnings?.length > 0 && (
                <div className="bg-[#431407]/40 border-l-2 border-[#EA580C] p-2 space-y-1">
                  {rem.warnings.map((w: string, i: number) => (
                    <div key={i} className="flex items-start gap-1.5 text-[10px] text-[#FDBA74]">
                      <IconAlertTriangle size={12} className="mt-0.5 shrink-0" />
                      <span>{w}</span>
                    </div>
                  ))}
                </div>
              )}
              
              {rem.commands?.length > 0 ? (
                <div className="bg-black/50 border border-[#1E293B] p-2 rounded-xs">
                  <pre className="text-[#A7F3D0] text-xs font-mono select-text whitespace-pre-wrap">
                    {rem.commands.join('\n')}
                  </pre>
                </div>
              ) : (
                <div className="bg-black/50 border border-[#1E293B] p-2 rounded-xs text-[#94A3B8] text-[10px] italic">
                  Manual remediation required. No automated commands available.
                </div>
              )}
            </div>
          ))}
          
        </div>
      )}
    </div>
  )
}
