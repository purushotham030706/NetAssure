import React, { useState, useEffect } from 'react'
import {
  IconBrain,
  IconCheck,
  IconX,
  IconEdit,
  IconRotateClockwise,
  IconArrowBackUp,
  IconAlertTriangle,
  IconSparkles,
  IconUserCheck,
  IconRefresh,
  IconCode,
} from '@tabler/icons-react'
import { SectionHeader } from './ui/SectionHeader'
import { StatusBadge } from './ui/StatusBadge'
import { VendorChip } from './ui/VendorChip'
import { CodeViewer } from './ui/CodeViewer'
import { MetadataRow } from './ui/MetadataRow'

interface UnrecognisedCandidate {
  id: string
  configuration_id: string
  vendor: string
  parser_type: string | null
  raw_line: string
  line_number: number
  normalized_path: string
  tokens: string[]
  context: string[]
  security_relevant: boolean
  status: 'PENDING' | 'REVIEWED' | 'APPROVED' | 'REJECTED'
  created_at: string
  updated_at: string
  proposal_count: number
}

interface MappingProposal {
  id: string
  unrecognised_statement_id: string
  proposed_fact_field: string
  proposed_value_extraction: any
  proposed_value_type: string
  proposed_state: string
  proposed_category: string
  confidence: number
  explanation: string
  provider: string
  status: 'PENDING' | 'APPROVED' | 'REJECTED' | 'EDITED'
  match_criteria: {
    exact_tokens?: string[]
    prefix_tokens?: string[]
    pattern?: string
    context_contains?: string
  }
  created_at: string
  reviewed_at?: string | null
  reviewer_notes?: string | null
}

interface CandidateDetailResponse {
  candidate: UnrecognisedCandidate
  proposals: MappingProposal[]
}

interface LearnedPackVersion {
  version: number
  filename: string
  created_at: string
  rules_count: number
  is_active: boolean
}

interface LearnedPackDetail {
  vendor: string
  pack_name: string
  active_version: number
  rules_count: number
  versions: LearnedPackVersion[]
  active_pack_yaml: string
}

interface RagStatus {
  enabled: boolean
  ollama_url: string
  ollama_model: string
  ollama_embed_model: string
  chroma_dir: string
}

export function LearningQueueView() {
  const [candidates, setCandidates] = useState<UnrecognisedCandidate[]>([])
  const [selectedCandidateId, setSelectedCandidateId] = useState<string | null>(null)
  const [candidateDetail, setCandidateDetail] = useState<CandidateDetailResponse | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [isGenerating, setIsGenerating] = useState(false)
  const [selectedVendorFilter, setSelectedVendorFilter] = useState<string>('all')
  const [packDetail, setPackDetail] = useState<LearnedPackDetail | null>(null)
  const [actionMessage, setActionMessage] = useState<{ text: string; type: 'success' | 'error' } | null>(null)
  const [ragStatus, setRagStatus] = useState<RagStatus | null>(null)

  // Edit Modal State
  const [editingProposal, setEditingProposal] = useState<MappingProposal | null>(null)
  const [editFactField, setEditFactField] = useState('')
  const [editValueExtraction, setEditValueExtraction] = useState('')
  const [editNotes, setEditNotes] = useState('')

  const fetchCandidates = async () => {
    setIsLoading(true)
    try {
      let url = '/learning/unknown?security_only=true'
      if (selectedVendorFilter !== 'all') {
        url += `&vendor=${selectedVendorFilter}`
      }
      let res = await fetch(url)
      if (!res.ok) res = await fetch(`http://127.0.0.1:8000${url}`)
      if (res.ok) {
        const data = await res.json()
        setCandidates(data)
        if (data.length > 0 && !selectedCandidateId) {
          setSelectedCandidateId(data[0].id)
        }
      }
    } catch (err) {
      console.error('Failed to fetch unknown candidates:', err)
    } finally {
      setIsLoading(false)
    }
  }

  const fetchCandidateDetail = async (id: string) => {
    try {
      let res = await fetch(`/learning/unknown/${id}`)
      if (!res.ok) res = await fetch(`http://127.0.0.1:8000/learning/unknown/${id}`)
      if (res.ok) {
        const data = await res.json()
        setCandidateDetail(data)
        // Also fetch active pack details for the vendor
        fetchPackDetails(data.candidate.vendor)
      }
    } catch (err) {
      console.error('Failed to fetch candidate detail:', err)
    }
  }

  const fetchPackDetails = async (vendor: string) => {
    try {
      let res = await fetch(`/learning/packs/${vendor}`)
      if (!res.ok) res = await fetch(`http://127.0.0.1:8000/learning/packs/${vendor}`)
      if (res.ok) {
        const data = await res.json()
        setPackDetail(data)
      }
    } catch (err) {
      console.error('Failed to fetch pack details:', err)
    }
  }

  const fetchRagStatus = async () => {
    try {
      let res = await fetch('/rag/status')
      if (!res.ok) res = await fetch('http://127.0.0.1:8000/rag/status')
      if (res.ok) {
        const data = await res.json()
        setRagStatus(data)
      }
    } catch (err) {
      console.error('Failed to fetch RAG status:', err)
    }
  }

  useEffect(() => {
    fetchCandidates()
    fetchRagStatus()
  }, [selectedVendorFilter])

  useEffect(() => {
    if (selectedCandidateId) {
      fetchCandidateDetail(selectedCandidateId)
    } else {
      setCandidateDetail(null)
    }
  }, [selectedCandidateId])

  const handleGenerateProposal = async (provider: 'heuristic' | 'ollama' = 'heuristic') => {
    if (!selectedCandidateId) return
    setIsGenerating(true)
    setActionMessage(null)
    try {
      let res = await fetch(`/learning/unknown/${selectedCandidateId}/propose`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider }),
      })
      if (!res.ok) {
        res = await fetch(`http://127.0.0.1:8000/learning/unknown/${selectedCandidateId}/propose`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ provider }),
        })
      }

      if (res.ok) {
        await fetchCandidateDetail(selectedCandidateId)
        await fetchCandidates()
        setActionMessage({
          text: `Candidate mapping generated via ${provider.toUpperCase()}`,
          type: 'success',
        })
      } else {
        const errData = await res.json()
        setActionMessage({
          text: errData.detail || 'Failed to generate proposal',
          type: 'error',
        })
      }
    } catch (err) {
      setActionMessage({ text: 'Error connecting to suggestion provider', type: 'error' })
    } finally {
      setIsGenerating(false)
    }
  }

  const handleApprove = async (proposalId: string) => {
    setActionMessage(null)
    try {
      let res = await fetch(`/learning/proposals/${proposalId}/approve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reviewer_notes: 'Approved by Administrator via Engineering Workstation' }),
      })
      if (!res.ok) {
        res = await fetch(`http://127.0.0.1:8000/learning/proposals/${proposalId}/approve`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ reviewer_notes: 'Approved by Administrator via Engineering Workstation' }),
        })
      }

      if (res.ok) {
        const data = await res.json()
        setActionMessage({
          text: `Approval persisted! Created version v${data.active_version}.0 in active YAML pack.`,
          type: 'success',
        })
        if (selectedCandidateId) await fetchCandidateDetail(selectedCandidateId)
        await fetchCandidates()
      } else {
        const err = await res.json()
        setActionMessage({ text: err.detail || 'Failed to approve proposal', type: 'error' })
      }
    } catch (err) {
      setActionMessage({ text: 'Approval failed due to network error', type: 'error' })
    }
  }

  const handleReject = async (proposalId: string) => {
    setActionMessage(null)
    try {
      let res = await fetch(`/learning/proposals/${proposalId}/reject`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reviewer_notes: 'Rejected by Administrator' }),
      })
      if (!res.ok) {
        res = await fetch(`http://127.0.0.1:8000/learning/proposals/${proposalId}/reject`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ reviewer_notes: 'Rejected by Administrator' }),
        })
      }

      if (res.ok) {
        setActionMessage({ text: 'Proposal rejected.', type: 'success' })
        if (selectedCandidateId) await fetchCandidateDetail(selectedCandidateId)
        await fetchCandidates()
      } else {
        const err = await res.json()
        setActionMessage({ text: err.detail || 'Failed to reject proposal', type: 'error' })
      }
    } catch (err) {
      setActionMessage({ text: 'Rejection failed due to network error', type: 'error' })
    }
  }

  const handleOpenEdit = (prop: MappingProposal) => {
    setEditingProposal(prop)
    setEditFactField(prop.proposed_fact_field)
    setEditValueExtraction(
      typeof prop.proposed_value_extraction === 'object'
        ? JSON.stringify(prop.proposed_value_extraction)
        : String(prop.proposed_value_extraction ?? '')
    )
    setEditNotes(prop.reviewer_notes || '')
  }

  const handleSaveEdit = async () => {
    if (!editingProposal) return
    let parsedVal: any = editValueExtraction
    try {
      if (editValueExtraction === 'true') parsedVal = true
      else if (editValueExtraction === 'false') parsedVal = false
      else if (!isNaN(Number(editValueExtraction))) parsedVal = Number(editValueExtraction)
    } catch {
      // keep raw string
    }

    try {
      let res = await fetch(`/learning/proposals/${editingProposal.id}/edit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          proposed_fact_field: editFactField,
          proposed_value_extraction: parsedVal,
          reviewer_notes: editNotes,
        }),
      })
      if (!res.ok) {
        res = await fetch(`http://127.0.0.1:8000/learning/proposals/${editingProposal.id}/edit`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            proposed_fact_field: editFactField,
            proposed_value_extraction: parsedVal,
            reviewer_notes: editNotes,
          }),
        })
      }

      if (res.ok) {
        setEditingProposal(null)
        setActionMessage({ text: 'Proposal updated successfully', type: 'success' })
        if (selectedCandidateId) await fetchCandidateDetail(selectedCandidateId)
      } else {
        const err = await res.json()
        setActionMessage({ text: err.detail || 'Edit failed', type: 'error' })
      }
    } catch (err) {
      setActionMessage({ text: 'Edit request failed', type: 'error' })
    }
  }

  const handleRollback = async (vendor: string, targetVersion: number) => {
    setActionMessage(null)
    try {
      let res = await fetch(`/learning/packs/${vendor}/rollback`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_version: targetVersion }),
      })
      if (!res.ok) {
        res = await fetch(`http://127.0.0.1:8000/learning/packs/${vendor}/rollback`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ target_version: targetVersion }),
        })
      }

      if (res.ok) {
        const data = await res.json()
        setPackDetail(data)
        setActionMessage({
          text: `Rolled back ${vendor} pack to v${targetVersion}. Active version is now v${data.active_version}.0`,
          type: 'success',
        })
      }
    } catch (err) {
      setActionMessage({ text: 'Rollback operation failed', type: 'error' })
    }
  }

  const pendingCount = candidates.filter((c) => c.status === 'PENDING').length

  return (
    <div className="flex-1 flex overflow-hidden bg-[#090D12] text-[#F1F5F9]">
      {/* Left List: Unknown Candidates Queue */}
      <div className="w-88 border-r border-[#1E293B] bg-[#0E141D] flex flex-col shrink-0">
        <div className="p-3 border-b border-[#1E293B]">
          <div className="flex flex-col gap-2 mb-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-semibold uppercase tracking-wider text-[#94A3B8]">
                Unknown Syntax Queue
              </span>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded-xs bg-[#1E293B] text-[#38BDF8]">
                {pendingCount} Pending
              </span>
            </div>
            {ragStatus && (
              <div className="flex items-center justify-between text-[10px] font-mono border-t border-[#1E293B] pt-2">
                <span className="text-[#64748B]">RAG / LLM STATUS</span>
                <span className={ragStatus.enabled ? "text-[#10B981]" : "text-[#EF4444]"}>
                  {ragStatus.enabled ? `Connected (${ragStatus.ollama_model})` : "Heuristic Fallback"}
                </span>
              </div>
            )}
          </div>

          <div className="flex items-center gap-2">
            <select
              value={selectedVendorFilter}
              onChange={(e) => setSelectedVendorFilter(e.target.value)}
              className="bg-[#151D29] border border-[#1E293B] text-[#94A3B8] text-xs rounded-xs px-2 py-1 flex-1 font-mono outline-hidden"
            >
              <option value="all">ALL VENDORS</option>
              <option value="cisco">CISCO IOS-XE</option>
              <option value="fortinet">FORTINET FORTIOS</option>
              <option value="juniper">JUNIPER JUNOS</option>
            </select>
            <button
              type="button"
              onClick={fetchCandidates}
              className="p-1.5 rounded-xs bg-[#151D29] border border-[#1E293B] text-[#94A3B8] hover:text-[#F1F5F9] cursor-pointer"
              title="Refresh queue"
            >
              <IconRefresh size={14} className={isLoading ? 'animate-spin' : ''} />
            </button>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto divide-y divide-[#1E293B]/50">
          {candidates.length === 0 ? (
            <div className="p-6 text-center text-xs text-[#64748B] font-mono">
              No unrecognised security candidates found in review queue.
            </div>
          ) : (
            candidates.map((c) => {
              const isSelected = c.id === selectedCandidateId
              return (
                <button
                  key={c.id}
                  type="button"
                  onClick={() => setSelectedCandidateId(c.id)}
                  className={`w-full p-3 text-left transition-colors cursor-pointer block ${
                    isSelected
                      ? 'bg-[#151D29] border-l-2 border-[#0284C7]'
                      : 'hover:bg-[#151D29]/50'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <VendorChip vendor={c.vendor} />
                    <span className="text-[10px] font-mono text-[#64748B]">
                      L:{c.line_number}
                    </span>
                  </div>

                  <div className="font-mono text-xs text-[#F1F5F9] truncate mb-1">
                    {c.raw_line.trim()}
                  </div>

                  <div className="flex items-center justify-between text-[10px] font-mono text-[#64748B]">
                    <span
                      className={
                        c.status === 'APPROVED'
                          ? 'text-[#4ADE80]'
                          : c.status === 'REVIEWED'
                          ? 'text-[#F59E0B]'
                          : c.status === 'REJECTED'
                          ? 'text-[#EF4444]'
                          : 'text-[#94A3B8]'
                      }
                    >
                      {c.status}
                    </span>
                    <span>
                      {c.proposal_count} Proposal{c.proposal_count !== 1 ? 's' : ''}
                    </span>
                  </div>
                </button>
              )
            })
          )}
        </div>
      </div>

      {/* Main Review Center */}
      <div className="flex-1 flex flex-col overflow-y-auto">
        {candidateDetail ? (
          <div className="p-6 flex flex-col gap-6 max-w-5xl">
            {/* Header / Candidate Overview */}
            <div className="bg-[#0E141D] border border-[#1E293B] rounded-xs p-4 flex flex-col gap-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-xs bg-[#1E293B] text-[#38BDF8]">
                    <IconBrain size={20} />
                  </div>
                  <div>
                    <h2 className="text-sm font-semibold text-[#F1F5F9]">
                      Unrecognised Security Statement Review
                    </h2>
                    <span className="text-xs font-mono text-[#64748B]">
                      Candidate ID: {candidateDetail.candidate.id}
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <StatusBadge
                    status={
                      candidateDetail.candidate.status === 'APPROVED'
                        ? 'PASS'
                        : candidateDetail.candidate.status === 'REJECTED'
                        ? 'FAIL'
                        : 'UNKNOWN'
                    }
                    size="sm"
                  />
                </div>
              </div>

              {/* Status Banner */}
              {actionMessage && (
                <div
                  className={`p-2.5 rounded-xs text-xs font-mono flex items-center gap-2 ${
                    actionMessage.type === 'success'
                      ? 'bg-[#064E3B]/40 border border-[#059669] text-[#34D399]'
                      : 'bg-[#7F1D1D]/40 border border-[#DC2626] text-[#F87171]'
                  }`}
                >
                  <IconAlertTriangle size={15} />
                  <span>{actionMessage.text}</span>
                </div>
              )}

              {/* Raw Statement Code Display */}
              <div className="flex flex-col gap-1.5">
                <span className="text-[10px] font-mono uppercase tracking-wider text-[#64748B]">
                  Raw Redacted Statement (Line {candidateDetail.candidate.line_number})
                </span>
                <div className="font-mono text-xs bg-[#090D12] border border-[#1E293B] p-2.5 rounded-xs text-[#38BDF8]">
                  {candidateDetail.candidate.raw_line}
                </div>
              </div>

              {/* Statement Metadata */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-2 pt-2 border-t border-[#1E293B]/60 text-xs font-mono">
                <div>
                  <span className="text-[#64748B] block text-[10px]">VENDOR</span>
                  <span className="text-[#F1F5F9] uppercase">{candidateDetail.candidate.vendor}</span>
                </div>
                <div>
                  <span className="text-[#64748B] block text-[10px]">PARSER</span>
                  <span className="text-[#F1F5F9]">{candidateDetail.candidate.parser_type || 'STANDARD'}</span>
                </div>
                <div>
                  <span className="text-[#64748B] block text-[10px]">NORMALIZED PATH</span>
                  <span className="text-[#F1F5F9] truncate block">
                    {candidateDetail.candidate.normalized_path || 'root'}
                  </span>
                </div>
                <div>
                  <span className="text-[#64748B] block text-[10px]">SECURITY RELEVANCE</span>
                  <span className="text-[#4ADE80]">CONFIRMED CANDIDATE</span>
                </div>
              </div>
            </div>

            {/* Action Bar: Suggestion Generation Controls */}
            <div className="flex items-center justify-between bg-[#0E141D] border border-[#1E293B] p-3 rounded-xs">
              <div className="flex items-center gap-2 text-xs font-mono text-[#94A3B8]">
                <IconSparkles size={16} className="text-[#38BDF8]" />
                <span>Candidate Mapping Provider:</span>
              </div>

              <div className="flex items-center gap-2">
                <button
                  type="button"
                  disabled={isGenerating}
                  onClick={() => handleGenerateProposal('heuristic')}
                  className="px-3 py-1.5 rounded-xs bg-[#151D29] border border-[#1E293B] hover:border-[#38BDF8] text-xs font-mono text-[#F1F5F9] flex items-center gap-2 cursor-pointer transition-colors"
                >
                  <IconCode size={14} className="text-[#38BDF8]" />
                  <span>Generate Heuristic Proposal</span>
                </button>

                <button
                  type="button"
                  disabled={isGenerating}
                  onClick={() => handleGenerateProposal('ollama')}
                  className="px-3 py-1.5 rounded-xs bg-[#151D29] border border-[#1E293B] hover:border-[#F59E0B] text-xs font-mono text-[#F1F5F9] flex items-center gap-2 cursor-pointer transition-colors"
                  title="Query local Ollama instance (fallback to Heuristic if offline)"
                >
                  <IconSparkles size={14} className="text-[#F59E0B]" />
                  <span>Generate AI (Ollama) Proposal</span>
                </button>
              </div>
            </div>

            {/* Proposals Section */}
            <div className="flex flex-col gap-3">
              <SectionHeader
                title={`Candidate Proposals (${candidateDetail.proposals.length})`}
                badge="HUMAN APPROVAL GATE"
              />

              {candidateDetail.proposals.length === 0 ? (
                <div className="bg-[#0E141D] border border-[#1E293B] p-6 text-center text-xs font-mono text-[#64748B] rounded-xs">
                  No mapping proposals generated yet. Click "Generate Heuristic Proposal" or "Generate AI Proposal" above.
                </div>
              ) : (
                <div className="flex flex-col gap-3">
                  {candidateDetail.proposals.map((prop) => {
                    const isPending = prop.status === 'PENDING' || prop.status === 'EDITED'
                    return (
                      <div
                        key={prop.id}
                        className={`bg-[#0E141D] border rounded-xs p-4 flex flex-col gap-3 ${
                          prop.status === 'APPROVED'
                            ? 'border-[#059669]/60 bg-[#064E3B]/10'
                            : prop.status === 'REJECTED'
                            ? 'border-[#DC2626]/40 bg-[#7F1D1D]/10'
                            : 'border-[#1E293B]'
                        }`}
                      >
                        {/* Proposal Card Header */}
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <span className="text-[10px] font-mono px-2 py-0.5 rounded-xs bg-[#1E293B] text-[#38BDF8] uppercase">
                              PROVIDER: {prop.provider}
                            </span>
                            <span className="text-[10px] font-mono text-[#64748B]">
                              CONFIDENCE: {(prop.confidence * 100).toFixed(0)}%
                            </span>
                            <span
                              className={`text-[10px] font-mono px-1.5 py-0.5 rounded-xs ${
                                prop.status === 'APPROVED'
                                  ? 'bg-[#064E3B] text-[#34D399]'
                                  : prop.status === 'REJECTED'
                                  ? 'bg-[#7F1D1D] text-[#F87171]'
                                  : 'bg-[#1E293B] text-[#F59E0B]'
                              }`}
                            >
                              {prop.status}
                            </span>
                          </div>

                          <span className="text-[10px] font-mono text-[#64748B]">
                            {new Date(prop.created_at).toLocaleTimeString()}
                          </span>
                        </div>

                        {/* Proposed Canonical Fact Mapping */}
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-2 bg-[#090D12] p-3 rounded-xs border border-[#1E293B]/70 font-mono text-xs">
                          <div>
                            <span className="text-[#64748B] block text-[10px]">
                              PROPOSED CANONICAL FACT
                            </span>
                            <span className="text-[#38BDF8] font-semibold">
                              {prop.proposed_fact_field}
                            </span>
                          </div>
                          <div>
                            <span className="text-[#64748B] block text-[10px]">
                              EXTRACTED VALUE
                            </span>
                            <span className="text-[#4ADE80]">
                              {JSON.stringify(prop.proposed_value_extraction)} ({prop.proposed_value_type})
                            </span>
                          </div>
                          <div>
                            <span className="text-[#64748B] block text-[10px]">
                              SECURITY CATEGORY
                            </span>
                            <span className="text-[#F1F5F9] uppercase">
                              {prop.proposed_category}
                            </span>
                          </div>
                        </div>

                        {/* Explanation */}
                        <div className="text-xs text-[#94A3B8] font-mono">
                          <span className="text-[#64748B]">EXPLANATION: </span>
                          {prop.explanation.split('\n\n<RETRIEVED_KNOWLEDGE>')[0]}
                        </div>
                        
                        {prop.explanation.includes('<RETRIEVED_KNOWLEDGE>') && (
                          <div className="text-xs text-[#94A3B8] font-mono bg-[#0A0F16] border border-[#1E293B] p-3 rounded-xs">
                            <span className="text-[#38BDF8] font-bold block mb-2">RETRIEVED KNOWLEDGE SOURCES:</span>
                            <pre className="whitespace-pre-wrap text-[10px] text-[#64748B]">
                              {prop.explanation.split('\n\n<RETRIEVED_KNOWLEDGE>')[1].replace('</RETRIEVED_KNOWLEDGE>', '')}
                            </pre>
                          </div>
                        )}

                        {prop.reviewer_notes && (
                          <div className="text-xs text-[#F59E0B] font-mono bg-[#1E293B]/30 p-2 rounded-xs border border-[#1E293B]">
                            <span className="text-[#64748B]">REVIEWER AUDIT NOTE: </span>
                            {prop.reviewer_notes}
                          </div>
                        )}

                        {/* Human Decision Gate Actions */}
                        <div className="flex items-center justify-between pt-2 border-t border-[#1E293B]/50">
                          <div className="text-[10px] font-mono text-[#64748B] flex items-center gap-1.5">
                            <IconUserCheck size={14} className="text-[#38BDF8]" />
                            <span>Mandatory Administrator Verification</span>
                          </div>

                          <div className="flex items-center gap-2">
                            <button
                              type="button"
                              onClick={() => handleOpenEdit(prop)}
                              className="px-2.5 py-1 rounded-xs bg-[#151D29] border border-[#1E293B] hover:border-[#94A3B8] text-xs font-mono text-[#94A3B8] hover:text-[#F1F5F9] flex items-center gap-1.5 cursor-pointer"
                            >
                              <IconEdit size={13} />
                              <span>Edit</span>
                            </button>

                            {isPending && (
                              <>
                                <button
                                  type="button"
                                  onClick={() => handleReject(prop.id)}
                                  className="px-2.5 py-1 rounded-xs bg-[#7F1D1D]/30 border border-[#DC2626]/50 hover:bg-[#7F1D1D]/60 text-xs font-mono text-[#F87171] flex items-center gap-1.5 cursor-pointer"
                                >
                                  <IconX size={13} />
                                  <span>Reject</span>
                                </button>

                                <button
                                  type="button"
                                  onClick={() => handleApprove(prop.id)}
                                  className="px-3 py-1 rounded-xs bg-[#064E3B] border border-[#059669] hover:bg-[#059669] text-xs font-mono text-[#F1F5F9] flex items-center gap-1.5 cursor-pointer shadow-xs"
                                >
                                  <IconCheck size={13} />
                                  <span>Approve & Persist Pack</span>
                                </button>
                              </>
                            )}
                          </div>
                        </div>
                      </div>
                    )
                  })}
                </div>
              )}
            </div>

            {/* Versioned Learned Mapping Pack Section */}
            {packDetail && (
              <div className="flex flex-col gap-3">
                <SectionHeader
                  title={`Versioned YAML Pack: ${packDetail.pack_name} (v${packDetail.active_version}.0)`}
                  badge={`${packDetail.rules_count} ACTIVE RULES`}
                />

                <div className="bg-[#0E141D] border border-[#1E293B] rounded-xs p-4 flex flex-col gap-4">
                  {/* Version Timeline */}
                  <div>
                    <span className="text-[10px] font-mono uppercase tracking-wider text-[#64748B] block mb-2">
                      Version Archive & Rollback History
                    </span>

                    {packDetail.versions.length === 0 ? (
                      <div className="text-xs font-mono text-[#64748B]">
                        No learned versions published yet. Approved proposals will create v1.0.
                      </div>
                    ) : (
                      <div className="flex items-center gap-2 overflow-x-auto pb-1">
                        {packDetail.versions.map((ver) => (
                          <div
                            key={ver.version}
                            className={`p-2.5 rounded-xs border text-xs font-mono min-w-40 flex flex-col gap-1 ${
                              ver.is_active
                                ? 'bg-[#151D29] border-[#0284C7] text-[#38BDF8]'
                                : 'bg-[#090D12] border-[#1E293B] text-[#94A3B8]'
                            }`}
                          >
                            <div className="flex items-center justify-between">
                              <span className="font-semibold">v{ver.version}.0</span>
                              {ver.is_active && (
                                <span className="text-[9px] px-1 py-0.2 rounded-xs bg-[#0284C7] text-white">
                                  ACTIVE
                                </span>
                              )}
                            </div>
                            <span className="text-[10px] text-[#64748B]">
                              {ver.rules_count} Rules
                            </span>
                            {!ver.is_active && (
                              <button
                                type="button"
                                onClick={() => handleRollback(packDetail.vendor, ver.version)}
                                className="mt-1 px-2 py-0.5 rounded-xs bg-[#1E293B] hover:bg-[#334155] text-[10px] text-[#F1F5F9] cursor-pointer flex items-center justify-center gap-1"
                              >
                                <IconRotateClockwise size={11} />
                                <span>Rollback</span>
                              </button>
                            )}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Active Pack YAML Viewer */}
                  {packDetail.active_pack_yaml && (
                    <div className="flex flex-col gap-1.5">
                      <span className="text-[10px] font-mono uppercase tracking-wider text-[#64748B]">
                        Active Persisted YAML Source (backend/app/packs/learned/{packDetail.vendor}/pack.yaml)
                      </span>
                      <CodeViewer code={packDetail.active_pack_yaml} filename="pack.yaml" maxHeight="240px" />
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="flex-1 flex items-center justify-center text-xs font-mono text-[#64748B]">
            Select an unrecognised security statement from the queue to review or generate mapping proposals.
          </div>
        )}
      </div>

      {/* Edit Proposal Modal */}
      {editingProposal && (
        <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4">
          <div className="bg-[#0E141D] border border-[#1E293B] rounded-xs max-w-lg w-full p-5 flex flex-col gap-4 font-mono shadow-2xl">
            <div className="flex items-center justify-between border-b border-[#1E293B] pb-3">
              <span className="text-xs font-semibold text-[#F1F5F9] uppercase">
                Edit Candidate Mapping Proposal
              </span>
              <button
                type="button"
                onClick={() => setEditingProposal(null)}
                className="text-[#64748B] hover:text-[#F1F5F9] cursor-pointer"
              >
                <IconX size={16} />
              </button>
            </div>

            <div className="flex flex-col gap-3 text-xs">
              <div>
                <label className="block text-[10px] text-[#64748B] uppercase mb-1">
                  Canonical Fact Field
                </label>
                <input
                  type="text"
                  value={editFactField}
                  onChange={(e) => setEditFactField(e.target.value)}
                  className="w-full bg-[#090D12] border border-[#1E293B] px-2.5 py-1.5 rounded-xs text-[#38BDF8] outline-hidden"
                />
              </div>

              <div>
                <label className="block text-[10px] text-[#64748B] uppercase mb-1">
                  Extracted Value (Boolean or Number)
                </label>
                <input
                  type="text"
                  value={editValueExtraction}
                  onChange={(e) => setEditValueExtraction(e.target.value)}
                  className="w-full bg-[#090D12] border border-[#1E293B] px-2.5 py-1.5 rounded-xs text-[#4ADE80] outline-hidden"
                />
              </div>

              <div>
                <label className="block text-[10px] text-[#64748B] uppercase mb-1">
                  Reviewer Notes / Rationale
                </label>
                <textarea
                  value={editNotes}
                  onChange={(e) => setEditNotes(e.target.value)}
                  rows={3}
                  className="w-full bg-[#090D12] border border-[#1E293B] px-2.5 py-1.5 rounded-xs text-[#F1F5F9] outline-hidden"
                  placeholder="Explain why this mapping was adjusted..."
                />
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-2 border-t border-[#1E293B]">
              <button
                type="button"
                onClick={() => setEditingProposal(null)}
                className="px-3 py-1.5 rounded-xs bg-[#151D29] text-xs text-[#94A3B8] hover:text-[#F1F5F9] cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleSaveEdit}
                className="px-3 py-1.5 rounded-xs bg-[#0284C7] hover:bg-[#0369A1] text-xs text-white cursor-pointer"
              >
                Save Changes
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
