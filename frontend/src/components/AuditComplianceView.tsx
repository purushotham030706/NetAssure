import React, { useState, useEffect } from 'react'
import {
  IconShieldCheck,
  IconRefresh,
  IconSearch,
  IconAlertCircle,
  IconAlertTriangle,
  IconCheck,
  IconMinus,
  IconFileCode,
  IconTerminal2,
  IconLayersLinked,
  IconExternalLink,
  IconShield,
  IconChevronRight,
  IconPlayerPlay,
} from '@tabler/icons-react'
import { StatusBadge } from './ui/StatusBadge'
import { VendorChip } from './ui/VendorChip'

export interface FrameworkReference {
  framework: string
  control_id: string
  title?: string | null
  rationale?: string | null
}

export interface EvidenceItem {
  line_no: number
  raw: string
  context: string[]
}

export interface Finding {
  id?: string | null
  finding_id?: string | null
  audit_run_id?: string | null
  rule_id: string
  title: string
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'INFO'
  verdict: 'PASS' | 'FAIL' | 'UNKNOWN' | 'NOT_APPLICABLE'
  category: string
  description?: string | null
  field?: string | null
  actual?: any
  expected?: any
  actual_state?: string | null
  evidence: EvidenceItem[]
  framework_refs: string[]
  framework_references: FrameworkReference[]
  message?: string | null
  remediation?: string | null
  configuration_id?: string | null
  vendor?: string | null
  created_at?: string | null
}

export interface CoverageBreakdown {
  total_statements: number
  mapped_statements: number
  unrecognised_security_candidates: number
  unparsed_other: number
  coverage_percentage: number
}

export interface AuditResults {
  audit_run_id: string
  configuration_id: string
  device_id: string
  hostname: string
  vendor: string
  status: string
  pipeline_stage: string
  total_rules: number
  pass_count: number
  fail_count: number
  unknown_count: number
  not_applicable_count: number
  compliance_score: number
  semantic_coverage: CoverageBreakdown
  findings: Finding[]
  created_at: string
  completed_at?: string | null
}

export interface AuditRunSummary {
  id: string
  configuration_id: string
  device_id: string
  hostname: string
  vendor: string
  status: string
  pipeline_stage: string
  created_at: string
  completed_at?: string | null
}

interface AuditComplianceViewProps {
  onNavigateToUpload?: () => void
}

export function AuditComplianceView({ onNavigateToUpload }: AuditComplianceViewProps) {
  const [audits, setAudits] = useState<AuditRunSummary[]>([])
  const [selectedAuditId, setSelectedAuditId] = useState<string | null>(null)
  const [results, setResults] = useState<AuditResults | null>(null)
  const [selectedFindingId, setSelectedFindingId] = useState<string | null>(null)

  const [loadingAudits, setLoadingAudits] = useState<boolean>(true)
  const [loadingResults, setLoadingResults] = useState<boolean>(false)
  const [evaluating, setEvaluating] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)

  // Filters
  const [filterQuery, setFilterQuery] = useState<string>('')
  const [verdictFilter, setVerdictFilter] = useState<string>('ALL')
  const [severityFilter, setSeverityFilter] = useState<string>('ALL')

  const fetchAudits = async () => {
    setLoadingAudits(true)
    setError(null)
    try {
      let res: Response
      try {
        res = await fetch('/audits')
      } catch {
        res = await fetch('http://127.0.0.1:8000/audits')
      }
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data: AuditRunSummary[] = await res.json()
      setAudits(data)
      if (data.length > 0 && !selectedAuditId) {
        setSelectedAuditId(data[0].id)
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Error fetching audit runs')
    } finally {
      setLoadingAudits(false)
    }
  }

  const fetchResults = async (auditId: string) => {
    setLoadingResults(true)
    try {
      let res: Response
      try {
        res = await fetch(`/audits/${auditId}/results`)
      } catch {
        res = await fetch(`http://127.0.0.1:8000/audits/${auditId}/results`)
      }
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data: AuditResults = await res.json()
      setResults(data)
      if (data.findings && data.findings.length > 0) {
        setSelectedFindingId(data.findings[0].rule_id)
      }
    } catch (err: unknown) {
      setResults(null)
    } finally {
      setLoadingResults(false)
    }
  }

  const handleEvaluate = async () => {
    if (!selectedAuditId) return
    setEvaluating(true)
    try {
      let res: Response
      try {
        res = await fetch(`/audits/${selectedAuditId}/evaluate`, { method: 'POST' })
      } catch {
        res = await fetch(`http://127.0.0.1:8000/audits/${selectedAuditId}/evaluate`, { method: 'POST' })
      }
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data: AuditResults = await res.json()
      setResults(data)
      fetchAudits()
    } catch (err: unknown) {
      alert('Error triggering audit evaluation: ' + (err instanceof Error ? err.message : String(err)))
    } finally {
      setEvaluating(false)
    }
  }

  useEffect(() => {
    fetchAudits()
  }, [])

  useEffect(() => {
    if (selectedAuditId) {
      fetchResults(selectedAuditId)
    } else {
      setResults(null)
      setSelectedFindingId(null)
    }
  }, [selectedAuditId])

  const filteredFindings = (results?.findings || []).filter((f) => {
    const q = filterQuery.toLowerCase()
    const matchesSearch =
      !q ||
      f.rule_id.toLowerCase().includes(q) ||
      f.title.toLowerCase().includes(q) ||
      (f.field && f.field.toLowerCase().includes(q)) ||
      f.framework_refs.some((fr) => fr.toLowerCase().includes(q))

    const matchesVerdict = verdictFilter === 'ALL' || f.verdict === verdictFilter
    const matchesSeverity = severityFilter === 'ALL' || f.severity === severityFilter

    return matchesSearch && matchesVerdict && matchesSeverity
  })

  const selectedFinding = (results?.findings || []).find(
    (f) => f.rule_id === selectedFindingId || f.id === selectedFindingId
  )

  const getSeverityBadgeClass = (sev: string) => {
    switch (sev) {
      case 'CRITICAL':
        return 'bg-[#450A0A]/40 text-[#FDA4AF] border-[#E11D48]/50'
      case 'HIGH':
        return 'bg-[#431407]/40 text-[#FDBA74] border-[#EA580C]/50'
      case 'MEDIUM':
        return 'bg-[#422006]/40 text-[#FDE047] border-[#CA8A04]/50'
      case 'LOW':
        return 'bg-[#064E3B]/40 text-[#6EE7B7] border-[#059669]/50'
      default:
        return 'bg-[#1E293B]/40 text-[#94A3B8] border-[#334155]/50'
    }
  }

  return (
    <div className="flex-1 flex flex-col overflow-hidden bg-[#090D12]">
      {/* Top Workstation Header */}
      <div className="p-3 bg-[#0E141D] border-b border-[#1E293B] flex items-center justify-between shrink-0">
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <IconShieldCheck size={18} className="text-[#38BDF8]" stroke={1.75} />
            <span className="text-xs font-mono font-bold uppercase text-white tracking-wider">
              Deterministic Compliance Audit Console
            </span>
          </div>

          {results && (
            <div className="flex items-center gap-2 text-xs font-mono">
              <span className="text-[#64748B]">|</span>
              <span className="text-[#94A3B8] font-bold">{results.hostname}</span>
              <VendorChip vendor={results.vendor} />
              <span className="text-[11px] text-[#38BDF8] bg-[#151D29] px-1.5 py-0.5 rounded-xs border border-[#1E293B]">
                {results.audit_run_id}
              </span>
            </div>
          )}
        </div>

        <div className="flex items-center gap-2">
          {audits.length > 0 && (
            <select
              value={selectedAuditId || ''}
              onChange={(e) => setSelectedAuditId(e.target.value)}
              className="bg-[#090D12] border border-[#1E293B] rounded-xs px-2.5 py-1 text-xs font-mono text-white focus:outline-none focus:border-[#0284C7]"
            >
              {audits.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.hostname} ({a.vendor}) - {a.id.slice(0, 8)} [{a.status}]
                </option>
              ))}
            </select>
          )}

          <button
            type="button"
            onClick={handleEvaluate}
            disabled={evaluating || !selectedAuditId}
            className="px-2.5 py-1 bg-[#0284C7] hover:bg-[#0369A1] text-white rounded-xs text-xs font-mono flex items-center gap-1.5 transition-colors cursor-pointer disabled:opacity-50"
            title="Evaluate compliance rules against canonical facts"
          >
            <IconPlayerPlay size={13} className={evaluating ? 'animate-spin' : ''} />
            <span>{evaluating ? 'EVALUATING...' : 'RUN AUDIT'}</span>
          </button>

          <button
            type="button"
            onClick={fetchAudits}
            disabled={loadingAudits}
            className="px-2 py-1 bg-[#151D29] hover:bg-[#1E293B] text-[#94A3B8] hover:text-white rounded-xs border border-[#1E293B] text-xs font-mono flex items-center gap-1 cursor-pointer"
            title="Refresh audits list"
          >
            <IconRefresh size={12} className={loadingAudits ? 'animate-spin' : ''} />
          </button>
        </div>
      </div>

      {/* Coverage & Verdict Summary Strip */}
      {results && (
        <div className="p-3 bg-[#090D12] border-b border-[#1E293B] shrink-0 font-mono">
          <div className="grid grid-cols-6 gap-2">
            <div className="p-2 bg-[#0E141D] border border-[#1E293B] rounded-xs text-center">
              <div className="text-[10px] text-[#64748B] uppercase">PASS</div>
              <div className="text-base font-bold text-[#34D399] mt-0.5">{results.pass_count}</div>
            </div>
            <div className="p-2 bg-[#0E141D] border border-[#1E293B] rounded-xs text-center">
              <div className="text-[10px] text-[#64748B] uppercase">FAIL</div>
              <div className="text-base font-bold text-[#F87171] mt-0.5">{results.fail_count}</div>
            </div>
            <div className="p-2 bg-[#0E141D] border border-[#1E293B] rounded-xs text-center">
              <div className="text-[10px] text-[#64748B] uppercase">UNKNOWN</div>
              <div className="text-base font-bold text-[#FBBF24] mt-0.5">{results.unknown_count}</div>
            </div>
            <div className="p-2 bg-[#0E141D] border border-[#1E293B] rounded-xs text-center">
              <div className="text-[10px] text-[#64748B] uppercase">NOT APPLICABLE</div>
              <div className="text-base font-bold text-[#94A3B8] mt-0.5">{results.not_applicable_count}</div>
            </div>
            <div className="p-2 bg-[#0E141D] border border-[#1E293B] rounded-xs text-center">
              <div className="text-[10px] text-[#64748B] uppercase">Compliance Score</div>
              <div className="text-base font-bold text-[#38BDF8] mt-0.5">{results.compliance_score.toFixed(1)}%</div>
            </div>
            <div className="p-2 bg-[#0E141D] border border-[#1E293B] rounded-xs text-center">
              <div className="text-[10px] text-[#64748B] uppercase">Semantic Pack Coverage</div>
              <div className="text-base font-bold text-[#A7F3D0] mt-0.5">
                {results.semantic_coverage
                  ? `${((results.semantic_coverage.mapped_statements / results.semantic_coverage.total_statements) * 100).toFixed(1)}%`
                  : 'N/A'}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Main Split Screen: Left Findings List + Right Evidence Chain Inspector */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left Column: Filter Controls and Findings Table */}
        <div className="w-1/2 flex flex-col border-r border-[#1E293B]">
          {/* Filter Bar */}
          <div className="p-2.5 bg-[#0E141D] border-b border-[#1E293B] flex flex-col gap-2 shrink-0 font-mono text-xs">
            <div className="relative">
              <IconSearch size={13} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-[#64748B]" />
              <input
                type="text"
                value={filterQuery}
                onChange={(e) => setFilterQuery(e.target.value)}
                placeholder="Search findings by rule ID, title, field, control ID..."
                className="w-full bg-[#090D12] border border-[#1E293B] rounded-xs pl-8 pr-3 py-1 text-xs font-mono text-white placeholder-[#475569] focus:outline-none focus:border-[#0284C7]"
              />
            </div>

            <div className="flex items-center justify-between">
              {/* Verdict Filter Buttons */}
              <div className="flex items-center gap-1">
                {['ALL', 'FAIL', 'PASS', 'UNKNOWN', 'NOT_APPLICABLE'].map((v) => (
                  <button
                    key={v}
                    type="button"
                    onClick={() => setVerdictFilter(v)}
                    className={`px-2 py-0.5 rounded-xs text-[10px] font-mono cursor-pointer transition-colors ${
                      verdictFilter === v
                        ? 'bg-[#151D29] text-[#38BDF8] border border-[#0284C7]'
                        : 'bg-[#090D12] text-[#64748B] hover:text-[#94A3B8] border border-[#1E293B]'
                    }`}
                  >
                    {v === 'NOT_APPLICABLE' ? 'N/A' : v}
                  </button>
                ))}
              </div>

              {/* Severity Dropdown */}
              <select
                value={severityFilter}
                onChange={(e) => setSeverityFilter(e.target.value)}
                className="bg-[#090D12] border border-[#1E293B] rounded-xs px-2 py-0.5 text-[10px] font-mono text-white focus:outline-none focus:border-[#0284C7]"
              >
                <option value="ALL">ALL SEVERITIES</option>
                <option value="CRITICAL">CRITICAL</option>
                <option value="HIGH">HIGH</option>
                <option value="MEDIUM">MEDIUM</option>
                <option value="LOW">LOW</option>
              </select>
            </div>
          </div>

          {/* Findings Table List */}
          <div className="flex-1 overflow-y-auto divide-y divide-[#1E293B]/60 font-mono text-xs">
            {loadingResults ? (
              <div className="h-full flex items-center justify-center text-xs text-[#64748B]">
                Evaluating compliance rules...
              </div>
            ) : !results ? (
              <div className="h-full flex flex-col items-center justify-center p-6 text-center text-[#64748B]">
                <IconShield size={32} stroke={1.25} className="text-[#334155] mb-2" />
                <div className="text-xs text-[#94A3B8] uppercase font-bold tracking-wider">
                  No Audit Run Selected
                </div>
                <p className="text-[11px] text-[#64748B] max-w-xs mt-1">
                  Select an audit run from the top dropdown or trigger an evaluation.
                </p>
              </div>
            ) : filteredFindings.length === 0 ? (
              <div className="h-full flex items-center justify-center text-xs text-[#64748B]">
                No findings match filter criteria
              </div>
            ) : (
              filteredFindings.map((finding) => {
                const isSelected =
                  finding.rule_id === selectedFindingId || finding.id === selectedFindingId

                return (
                  <div
                    key={finding.rule_id}
                    onClick={() => setSelectedFindingId(finding.rule_id)}
                    className={`p-2.5 cursor-pointer transition-colors ${
                      isSelected
                        ? 'bg-[#151D29] border-l-2 border-[#0284C7]'
                        : 'bg-[#090D12] hover:bg-[#0E141D]'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1">
                      <div className="flex items-center gap-1.5">
                        <StatusBadge status={finding.verdict} size="sm" />
                        <span
                          className={`text-[10px] px-1 py-0.2 rounded-xs border font-bold ${getSeverityBadgeClass(
                            finding.severity
                          )}`}
                        >
                          {finding.severity}
                        </span>
                        <span className="text-xs font-bold text-[#38BDF8]">{finding.rule_id}</span>
                      </div>
                      <span className="text-[10px] text-[#64748B] uppercase">{finding.category}</span>
                    </div>

                    <div className="text-white text-xs font-medium mb-1 line-clamp-1">
                      {finding.title}
                    </div>

                    <div className="flex items-center justify-between text-[10px] text-[#64748B]">
                      <span className="truncate max-w-[200px] text-[#94A3B8]">
                        field: {finding.field || 'none'}
                      </span>
                      <div className="flex items-center gap-1">
                        {finding.framework_refs.slice(0, 2).map((fr, idx) => (
                          <span
                            key={idx}
                            className="bg-[#151D29] px-1 py-0.2 rounded-xs text-[#38BDF8] border border-[#1E293B]"
                          >
                            {fr}
                          </span>
                        ))}
                        {finding.framework_refs.length > 2 && (
                          <span className="text-[#64748B]">+{finding.framework_refs.length - 2}</span>
                        )}
                      </div>
                    </div>
                  </div>
                )
              })
            )}
          </div>
        </div>

        {/* Right Column: Complete Evidence Chain & Provenance Inspector */}
        <div className="w-1/2 flex flex-col bg-[#0E141D] overflow-y-auto font-mono text-xs">
          {selectedFinding ? (
            <div className="p-4 space-y-4">
              {/* Finding Title & Overview */}
              <div className="border border-[#1E293B] bg-[#090D12] p-3 rounded-xs space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <StatusBadge status={selectedFinding.verdict} size="md" />
                    <span
                      className={`text-xs px-1.5 py-0.5 rounded-xs border font-bold ${getSeverityBadgeClass(
                        selectedFinding.severity
                      )}`}
                    >
                      {selectedFinding.severity}
                    </span>
                    <span className="text-sm font-bold text-[#38BDF8]">{selectedFinding.rule_id}</span>
                  </div>
                  <span className="text-[10px] text-[#64748B] uppercase bg-[#151D29] px-2 py-0.5 rounded-xs border border-[#1E293B]">
                    {selectedFinding.category}
                  </span>
                </div>

                <div className="text-white font-bold text-sm">{selectedFinding.title}</div>
                {selectedFinding.description && (
                  <div className="text-xs text-[#94A3B8]">{selectedFinding.description}</div>
                )}
                {selectedFinding.message && (
                  <div className="text-[11px] text-[#CBD5E1] bg-[#151D29] p-2 rounded-xs border border-[#1E293B]">
                    <span className="text-[#38BDF8] font-bold">Evaluator Verdict: </span>
                    {selectedFinding.message}
                  </div>
                )}
              </div>

              {/* Provenance Step-by-Step Chain */}
              <div className="space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold text-white uppercase tracking-wider">
                  <IconLayersLinked size={15} className="text-[#38BDF8]" />
                  <span>Click-Through Provenance & Evidence Chain</span>
                </div>

                {/* Step 1: Raw Configuration Line Evidence */}
                <div className="border border-[#1E293B] rounded-xs bg-[#090D12] overflow-hidden">
                  <div className="p-2 bg-[#151D29] border-b border-[#1E293B] flex items-center justify-between text-[11px] text-[#38BDF8] font-bold">
                    <span>1. RAW CONFIGURATION LINE EVIDENCE</span>
                    <span className="text-[#94A3B8] font-normal">
                      {selectedFinding.evidence.length} line(s) recorded
                    </span>
                  </div>
                  <div className="p-2.5 space-y-2">
                    {selectedFinding.evidence.length === 0 ? (
                      <div className="text-[#64748B] text-[11px] italic">
                        No direct configuration statement was found; evaluated based on absence/default rule.
                      </div>
                    ) : (
                      selectedFinding.evidence.map((ev, idx) => (
                        <div
                          key={idx}
                          className="bg-[#0E141D] p-2 rounded-xs border border-[#1E293B] space-y-1"
                        >
                          <div className="flex items-center justify-between text-[10px] text-[#64748B]">
                            <span className="text-[#38BDF8] font-bold">Line {ev.line_no}</span>
                            {ev.context && ev.context.length > 0 && (
                              <span className="text-[#94A3B8]">{ev.context.join(' > ')}</span>
                            )}
                          </div>
                          <pre className="text-white text-xs select-text font-mono overflow-x-auto">
                            {ev.raw}
                          </pre>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                {/* Step 2: Canonical Security Fact */}
                <div className="border border-[#1E293B] rounded-xs bg-[#090D12] overflow-hidden">
                  <div className="p-2 bg-[#151D29] border-b border-[#1E293B] text-[11px] text-[#38BDF8] font-bold">
                    2. CANONICAL NORMALIZED SECURITY FACT
                  </div>
                  <div className="p-2.5 grid grid-cols-2 gap-2 text-[11px]">
                    <div>
                      <span className="text-[#64748B]">Target Field:</span>
                      <div className="text-white font-bold select-text">{selectedFinding.field || 'none'}</div>
                    </div>
                    <div>
                      <span className="text-[#64748B]">Actual Value:</span>
                      <div className="text-[#A7F3D0] font-bold select-text">
                        {selectedFinding.actual === null
                          ? 'null'
                          : typeof selectedFinding.actual === 'boolean'
                            ? selectedFinding.actual ? 'true' : 'false'
                            : JSON.stringify(selectedFinding.actual)}
                      </div>
                    </div>
                    {selectedFinding.actual_state && (
                      <div>
                        <span className="text-[#64748B]">Fact State:</span>
                        <div>
                          <StatusBadge status={selectedFinding.actual_state} size="sm" />
                        </div>
                      </div>
                    )}
                    <div>
                      <span className="text-[#64748B]">Expected Value:</span>
                      <div className="text-[#38BDF8] font-bold select-text">
                        {selectedFinding.expected === null
                          ? 'null'
                          : typeof selectedFinding.expected === 'boolean'
                            ? selectedFinding.expected ? 'true' : 'false'
                            : JSON.stringify(selectedFinding.expected)}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Step 3: Verified Framework References */}
                <div className="border border-[#1E293B] rounded-xs bg-[#090D12] overflow-hidden">
                  <div className="p-2 bg-[#151D29] border-b border-[#1E293B] text-[11px] text-[#38BDF8] font-bold">
                    3. VERIFIED FRAMEWORK MAPPINGS (CIS / NIST / DISA STIG)
                  </div>
                  <div className="p-2.5 space-y-2">
                    {selectedFinding.framework_references.length === 0 ? (
                      <div className="text-[#64748B] text-[11px]">
                        No verified framework mappings attached to this rule.
                      </div>
                    ) : (
                      selectedFinding.framework_references.map((fr, idx) => (
                        <div
                          key={idx}
                          className="bg-[#0E141D] p-2 rounded-xs border border-[#1E293B] space-y-1"
                        >
                          <div className="flex items-center justify-between text-[11px]">
                            <span className="text-[#38BDF8] font-bold">{fr.framework}</span>
                            <span className="bg-[#151D29] px-1.5 py-0.2 rounded-xs text-white border border-[#1E293B]">
                              Control {fr.control_id}
                            </span>
                          </div>
                          {fr.title && <div className="text-white text-xs font-medium">{fr.title}</div>}
                          {fr.rationale && (
                            <div className="text-[10px] text-[#94A3B8]">Rationale: {fr.rationale}</div>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                </div>

                {/* Step 4: Non-Executable Remediation Guidance */}
                {selectedFinding.verdict === 'FAIL' && selectedFinding.remediation && (
                  <div className="border border-[#DC2626]/40 bg-[#450A0A]/20 p-3 rounded-xs space-y-1.5">
                    <div className="flex items-center gap-1.5 text-xs font-bold text-[#FDA4AF]">
                      <IconAlertCircle size={14} className="text-[#F43F5E]" />
                      <span>NON-EXECUTABLE REMEDIATION GUIDANCE (DRY-RUN ONLY)</span>
                    </div>
                    <div className="text-xs text-[#E2E8F0] select-text">
                      {selectedFinding.remediation}
                    </div>
                    <div className="text-[10px] text-[#FDA4AF]/70 pt-1 border-t border-[#DC2626]/30">
                      NetAssure does not execute remediation commands directly on network devices. Apply changes through standard change control.
                    </div>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="h-full flex flex-col items-center justify-center p-6 text-center text-[#64748B]">
              <IconFileCode size={32} stroke={1.25} className="text-[#334155] mb-2" />
              <div className="text-xs text-[#94A3B8] uppercase font-bold tracking-wider">
                No Finding Selected
              </div>
              <p className="text-[11px] text-[#64748B] max-w-xs mt-1">
                Select a compliance finding from the list on the left to inspect its complete evidence chain and framework provenance.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
