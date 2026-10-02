import React, { useState, useEffect } from 'react'
import {
  IconServer,
  IconRefresh,
  IconSearch,
  IconFileCode,
  IconArrowRight,
  IconShieldCheck,
  IconAlertCircle,
  IconDeviceDesktop,
  IconTerminal2,
  IconLayersLinked,
  IconCpu,
  IconShield,
  IconChevronDown,
  IconChevronRight,
  IconAlertTriangle,
  IconCheck,
} from '@tabler/icons-react'
import { VendorChip } from './ui/VendorChip'
import { StatusBadge } from './ui/StatusBadge'
import { MetadataRow } from './ui/MetadataRow'
import { SectionHeader } from './ui/SectionHeader'
import { CodeViewer } from './ui/CodeViewer'

export interface ConfigSummary {
  id: string
  device_id: string
  hostname: string
  platform?: string
  version?: string
  model?: string
  filename: string
  sha256: string
  size_bytes: number
  vendor: string
  status: string
  redaction_count: number
  created_at: string
}

export interface ConfigDetail extends ConfigSummary {
  redacted_content: string
  audit_runs?: Array<{
    id: string
    status: string
    created_at: string
  }>
}

export interface ParsedStatement {
  line_no: number
  raw: string
  context: string[]
  tokens: string[]
  normalized_path: string
  vendor?: string
  parser_type?: string
  configuration_id?: string
}

export interface StatementsResponse {
  configuration_id: string
  vendor: string
  parser_type: string | null
  statement_count: number
  statements: ParsedStatement[]
}

export interface EvidenceItem {
  line_no: number
  raw: string
  context: string[]
}

export interface FactItem {
  field: string
  value: any
  value_type?: string | null
  state: 'PRESENT' | 'ABSENT' | 'UNKNOWN' | 'CONFLICT' | string
  category: string
  confidence: number
  evidence: EvidenceItem[]
  source?: {
    parser?: string | null
    pack?: string | null
    origin?: string
    mapping_id?: string | null
    mapping_version?: number | null
  } | null
  vendor?: string | null
  extracted_at?: string | null
}

export interface UnrecognisedItem {
  line_no: number
  raw: string
  context: string[]
  security_relevant: boolean
  suggestion_id?: string | null
}

export interface CoverageBreakdown {
  total_statements: number
  mapped_statements: number
  unrecognised_security_candidates: number
  unparsed_other: number
  coverage_percentage: number
}

export interface ConfigFactsResponse {
  configuration_id: string
  device_id: string
  hostname: string
  vendor: string
  total_statements: number
  mapped_statements: number
  unrecognised_security_candidates: number
  unparsed_other: number
  coverage_percentage: number
  coverage: CoverageBreakdown
  facts: Record<string, FactItem>
  unrecognised: UnrecognisedItem[]
}

interface ConfigurationsViewProps {
  onNavigateToUpload: () => void
  onNavigateToAudits?: () => void
}

export function ConfigurationsView({
  onNavigateToUpload,
  onNavigateToAudits,
}: ConfigurationsViewProps) {
  const [configs, setConfigs] = useState<ConfigSummary[]>([])
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [selectedDetail, setSelectedDetail] = useState<ConfigDetail | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [detailLoading, setDetailLoading] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [filterQuery, setFilterQuery] = useState<string>('')

  // Statements view state
  const [activeTab, setActiveTab] = useState<'content' | 'statements' | 'facts'>('content')
  const [statementsData, setStatementsData] = useState<StatementsResponse | null>(null)
  const [statementsLoading, setStatementsLoading] = useState<boolean>(false)
  const [statementFilter, setStatementFilter] = useState<string>('')

  // Facts view state
  const [factsData, setFactsData] = useState<ConfigFactsResponse | null>(null)
  const [factsLoading, setFactsLoading] = useState<boolean>(false)
  const [factFilter, setFactFilter] = useState<string>('')
  const [factCategoryFilter, setFactCategoryFilter] = useState<string>('ALL')
  const [expandedEvidenceField, setExpandedEvidenceField] = useState<string | null>(null)
  const [showUnrecognisedCandidates, setShowUnrecognisedCandidates] = useState<boolean>(true)

  const fetchConfigs = async () => {
    setLoading(true)
    setError(null)
    try {
      let res: Response
      try {
        res = await fetch('/configs')
      } catch {
        res = await fetch('http://127.0.0.1:8000/configs')
      }

      if (!res.ok) {
        throw new Error(`Failed to load configurations (HTTP ${res.status})`)
      }

      const data: ConfigSummary[] = await res.json()
      setConfigs(data)
      if (data.length > 0 && !selectedId) {
        setSelectedId(data[0].id)
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Error fetching fleet configurations')
    } finally {
      setLoading(false)
    }
  }

  const fetchDetail = async (id: string) => {
    setDetailLoading(true)
    try {
      let res: Response
      try {
        res = await fetch(`/configs/${id}`)
      } catch {
        res = await fetch(`http://127.0.0.1:8000/configs/${id}`)
      }

      if (!res.ok) {
        throw new Error(`Failed to load configuration detail (HTTP ${res.status})`)
      }

      const data: ConfigDetail = await res.json()
      setSelectedDetail(data)
    } catch {
      setSelectedDetail(null)
    } finally {
      setDetailLoading(false)
    }
  }

  const fetchStatements = async (id: string) => {
    setStatementsLoading(true)
    try {
      let res: Response
      try {
        res = await fetch(`/configs/${id}/statements`)
      } catch {
        res = await fetch(`http://127.0.0.1:8000/configs/${id}/statements`)
      }

      if (!res.ok) {
        throw new Error(`Failed to load statements (HTTP ${res.status})`)
      }

      const data: StatementsResponse = await res.json()
      setStatementsData(data)
    } catch {
      setStatementsData(null)
    } finally {
      setStatementsLoading(false)
    }
  }

  const fetchFacts = async (id: string) => {
    setFactsLoading(true)
    try {
      let res: Response
      try {
        res = await fetch(`/configs/${id}/facts`)
      } catch {
        res = await fetch(`http://127.0.0.1:8000/configs/${id}/facts`)
      }

      if (!res.ok) {
        throw new Error(`Failed to load security facts (HTTP ${res.status})`)
      }

      const data: ConfigFactsResponse = await res.json()
      setFactsData(data)
    } catch {
      setFactsData(null)
    } finally {
      setFactsLoading(false)
    }
  }

  useEffect(() => {
    fetchConfigs()
  }, [])

  useEffect(() => {
    if (selectedId) {
      fetchDetail(selectedId)
      fetchStatements(selectedId)
      fetchFacts(selectedId)
    } else {
      setSelectedDetail(null)
      setStatementsData(null)
      setFactsData(null)
    }
  }, [selectedId])

  const filteredConfigs = configs.filter((c) => {
    const q = filterQuery.toLowerCase()
    return (
      c.hostname.toLowerCase().includes(q) ||
      c.filename.toLowerCase().includes(q) ||
      c.vendor.toLowerCase().includes(q) ||
      c.id.toLowerCase().includes(q)
    )
  })

  const filteredStatements = (statementsData?.statements || []).filter((s) => {
    const q = statementFilter.toLowerCase()
    return (
      s.raw.toLowerCase().includes(q) ||
      s.normalized_path.toLowerCase().includes(q) ||
      s.context.some((ctx) => ctx.toLowerCase().includes(q))
    )
  })

  return (
    <div className="flex-1 flex overflow-hidden bg-[#090D12]">
      {/* Left Column: Fleet List */}
      <div className="w-1/2 flex flex-col border-r border-[#1E293B]">
        {/* Header & Filter Controls */}
        <div className="p-3 bg-[#0E141D] border-b border-[#1E293B] flex flex-col gap-2.5 shrink-0">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <IconServer size={16} className="text-[#38BDF8]" stroke={1.75} />
              <span className="text-xs font-mono font-bold uppercase text-white tracking-wider">
                Fleet Configuration Repository
              </span>
              <span className="text-[10px] font-mono px-1.5 py-0.2 rounded-xs bg-[#151D29] text-[#94A3B8] border border-[#1E293B]">
                {configs.length} RECORD{configs.length === 1 ? '' : 'S'}
              </span>
            </div>

            <button
              type="button"
              onClick={fetchConfigs}
              disabled={loading}
              className="px-2 py-1 bg-[#151D29] hover:bg-[#1E293B] text-[#94A3B8] hover:text-white rounded-xs border border-[#1E293B] text-[11px] font-mono flex items-center gap-1 transition-colors cursor-pointer disabled:opacity-50"
              title="Refresh repository"
            >
              <IconRefresh size={12} className={loading ? 'animate-spin' : ''} />
              <span>SYNC</span>
            </button>
          </div>

          <div className="relative">
            <IconSearch
              size={13}
              className="absolute left-2.5 top-1/2 -translate-y-1/2 text-[#64748B]"
            />
            <input
              type="text"
              value={filterQuery}
              onChange={(e) => setFilterQuery(e.target.value)}
              placeholder="Filter by hostname, vendor, filename, or config ID..."
              className="w-full bg-[#090D12] border border-[#1E293B] rounded-xs pl-8 pr-3 py-1.5 text-xs font-mono text-white placeholder-[#475569] focus:outline-none focus:border-[#0284C7]"
            />
          </div>
        </div>

        {/* Content Area: Table / List */}
        <div className="flex-1 overflow-y-auto">
          {loading && configs.length === 0 ? (
            <div className="h-full flex items-center justify-center text-xs font-mono text-[#64748B]">
              Querying configuration repository...
            </div>
          ) : error ? (
            <div className="p-4 m-3 bg-[#881337]/20 border border-[#881337]/50 rounded-xs text-[#FDA4AF] text-xs font-mono flex items-start gap-2">
              <IconAlertCircle size={15} className="shrink-0 mt-0.5 text-[#F43F5E]" />
              <div>
                <div className="font-bold">Error loading configurations</div>
                <div className="text-[11px] text-[#FDA4AF]/80 mt-0.5">{error}</div>
              </div>
            </div>
          ) : configs.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center p-6 text-center text-[#64748B] font-mono">
              <IconServer size={32} stroke={1.25} className="text-[#334155] mb-2" />
              <div className="text-xs text-[#94A3B8] uppercase font-bold tracking-wider">
                No Ingested Configurations
              </div>
              <p className="text-[11px] text-[#64748B] max-w-xs mt-1">
                Upload or paste a raw device configuration via the Ingestion Workbench to populate the repository.
              </p>
              <button
                type="button"
                onClick={onNavigateToUpload}
                className="mt-4 px-3 py-1.5 bg-[#0284C7] hover:bg-[#0369A1] text-white text-xs font-mono rounded-xs flex items-center gap-1.5 cursor-pointer"
              >
                <span>OPEN INGESTION WORKBENCH</span>
                <IconArrowRight size={13} />
              </button>
            </div>
          ) : filteredConfigs.length === 0 ? (
            <div className="h-full flex items-center justify-center text-xs font-mono text-[#64748B]">
              No configurations match query: "{filterQuery}"
            </div>
          ) : (
            <div className="divide-y divide-[#1E293B]">
              {filteredConfigs.map((cfg) => {
                const isSelected = cfg.id === selectedId
                const createdDate = new Date(cfg.created_at).toLocaleString()

                return (
                  <div
                    key={cfg.id}
                    onClick={() => setSelectedId(cfg.id)}
                    className={`p-3 cursor-pointer transition-colors ${
                      isSelected
                        ? 'bg-[#151D29] border-l-2 border-[#0284C7]'
                        : 'bg-[#090D12] hover:bg-[#0E141D]'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1.5">
                      <div className="flex items-center gap-2">
                        <IconDeviceDesktop
                          size={14}
                          className={isSelected ? 'text-[#38BDF8]' : 'text-[#64748B]'}
                        />
                        <span className="text-xs font-mono font-bold text-white">
                          {cfg.hostname}
                        </span>
                      </div>
                      <VendorChip vendor={cfg.vendor} />
                    </div>

                    <div className="flex items-center justify-between text-[11px] font-mono text-[#64748B]">
                      <span className="truncate max-w-[200px]" title={cfg.filename}>
                        {cfg.filename}
                      </span>
                      <span>{(cfg.size_bytes / 1024).toFixed(1)} KB</span>
                    </div>

                    <div className="flex items-center justify-between text-[10px] font-mono text-[#475569] mt-1.5 pt-1.5 border-t border-[#1E293B]/60">
                      <span className="text-[#38BDF8]/80">{cfg.id}</span>
                      <span>{createdDate}</span>
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>
      </div>

      {/* Right Column: Configuration Inspector */}
      <div className="w-1/2 flex flex-col bg-[#0E141D]">
        {selectedDetail ? (
          <div className="h-full flex flex-col">
            {/* Header */}
            <div className="p-3 border-b border-[#1E293B] bg-[#0E141D] flex items-center justify-between shrink-0">
              <div className="flex items-center gap-2">
                <IconFileCode size={16} className="text-[#38BDF8]" stroke={1.75} />
                <span className="text-xs font-mono font-bold uppercase text-white tracking-wider">
                  Inspecting: {selectedDetail.hostname}
                </span>
              </div>
              <div className="flex items-center gap-2">
                {onNavigateToAudits && (
                  <button
                    type="button"
                    onClick={onNavigateToAudits}
                    className="px-2 py-0.5 bg-[#0284C7]/20 hover:bg-[#0284C7]/30 text-[#38BDF8] border border-[#0284C7]/40 rounded-xs text-[11px] font-mono flex items-center gap-1 cursor-pointer transition-colors"
                  >
                    <IconShieldCheck size={12} />
                    <span>VIEW AUDIT</span>
                  </button>
                )}
                <StatusBadge status="READY" label={selectedDetail.status} size="sm" />
              </div>
            </div>

            {/* Metadata Summary */}
            <div className="p-3 bg-[#090D12] border-b border-[#1E293B] shrink-0">
              <div className="border border-[#1E293B] rounded-xs bg-[#0E141D] divide-y divide-[#1E293B]">
                <MetadataRow label="CONFIGURATION ID" value={selectedDetail.id} copyable />
                <MetadataRow label="DEVICE ID" value={selectedDetail.device_id} copyable />
                <MetadataRow label="HOSTNAME" value={selectedDetail.hostname} />
                <MetadataRow label="PLATFORM" value={selectedDetail.platform || "unknown"} />
                <MetadataRow label="OS VERSION" value={selectedDetail.version || "Not available"} />
                <MetadataRow label="MODEL" value={selectedDetail.model || "Not available"} />
                <MetadataRow
                  label="DETECTED VENDOR"
                  value={<VendorChip vendor={selectedDetail.vendor} />}
                />
                <MetadataRow label="FILENAME" value={selectedDetail.filename} />
                <MetadataRow
                  label="SIZE"
                  value={`${selectedDetail.size_bytes.toLocaleString()} bytes (${(selectedDetail.size_bytes / 1024).toFixed(2)} KB)`}
                />
                <MetadataRow
                  label="SECRET REDACTIONS"
                  value={
                    <span className="text-[#FBBF24]">
                      {selectedDetail.redaction_count} items sanitized in-memory
                    </span>
                  }
                />
                <MetadataRow
                  label="SHA-256 FINGERPRINT"
                  value={selectedDetail.sha256}
                  copyable
                />
              </div>
            </div>

            {/* Inspection Tabs: Sanitized Text vs Parsed Statements vs Security Facts */}
            <div className="px-3 pt-2 bg-[#0E141D] border-b border-[#1E293B] flex items-center justify-between shrink-0 font-mono text-xs">
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => setActiveTab('content')}
                  className={`px-2.5 py-1 text-xs border-b-2 font-medium cursor-pointer transition-colors ${
                    activeTab === 'content'
                      ? 'border-[#0284C7] text-[#38BDF8] font-bold'
                      : 'border-transparent text-[#64748B] hover:text-[#94A3B8]'
                  }`}
                >
                  SANITIZED CONFIG
                </button>
                <button
                  type="button"
                  onClick={() => setActiveTab('statements')}
                  className={`px-2.5 py-1 text-xs border-b-2 font-medium cursor-pointer flex items-center gap-1.5 transition-colors ${
                    activeTab === 'statements'
                      ? 'border-[#0284C7] text-[#38BDF8] font-bold'
                      : 'border-transparent text-[#64748B] hover:text-[#94A3B8]'
                  }`}
                >
                  <span>PARSED STATEMENTS</span>
                  {statementsData && (
                    <span className="px-1.5 py-0.2 rounded-xs bg-[#151D29] text-[10px] text-[#38BDF8] border border-[#1E293B]">
                      {statementsData.statement_count}
                    </span>
                  )}
                </button>
                <button
                  type="button"
                  onClick={() => setActiveTab('facts')}
                  className={`px-2.5 py-1 text-xs border-b-2 font-medium cursor-pointer flex items-center gap-1.5 transition-colors ${
                    activeTab === 'facts'
                      ? 'border-[#0284C7] text-[#38BDF8] font-bold'
                      : 'border-transparent text-[#64748B] hover:text-[#94A3B8]'
                  }`}
                >
                  <span>SECURITY FACTS</span>
                  {factsData && (
                    <span className="px-1.5 py-0.2 rounded-xs bg-[#151D29] text-[10px] text-[#38BDF8] border border-[#1E293B]">
                      {Object.keys(factsData.facts).length}
                    </span>
                  )}
                </button>
              </div>

              {activeTab === 'statements' && statementsData?.parser_type && (
                <span className="text-[10px] text-[#10B981] font-mono uppercase bg-[#10B981]/10 px-1.5 py-0.5 rounded-xs border border-[#10B981]/30">
                  PARSER: {statementsData.parser_type}
                </span>
              )}
              {activeTab === 'facts' && factsData && (
                <span className="text-[10px] text-[#38BDF8] font-mono uppercase bg-[#0284C7]/10 px-1.5 py-0.5 rounded-xs border border-[#0284C7]/30">
                  COVERAGE: {factsData.coverage_percentage.toFixed(1)}% ({factsData.mapped_statements}/{factsData.total_statements})
                </span>
              )}
            </div>

            {/* Tab 1: Sanitized Configuration Content */}
            {activeTab === 'content' && (
              <div className="flex-1 min-h-0">
                <CodeViewer
                  code={selectedDetail.redacted_content}
                  filename={selectedDetail.filename}
                />
              </div>
            )}

            {/* Tab 2: Parsed Statements Viewer */}
            {activeTab === 'statements' && (
              <div className="flex-1 flex flex-col min-h-0 bg-[#090D12]">
                {/* Statement search */}
                <div className="p-2 bg-[#0E141D] border-b border-[#1E293B] shrink-0">
                  <input
                    type="text"
                    value={statementFilter}
                    onChange={(e) => setStatementFilter(e.target.value)}
                    placeholder="Filter statements by command or path..."
                    className="w-full bg-[#090D12] border border-[#1E293B] rounded-xs px-2.5 py-1 text-xs font-mono text-white placeholder-[#475569] focus:outline-none focus:border-[#0284C7]"
                  />
                </div>

                <div className="flex-1 overflow-y-auto divide-y divide-[#1E293B]/60 p-2 font-mono text-xs">
                  {statementsLoading ? (
                    <div className="h-full flex items-center justify-center text-xs text-[#64748B]">
                      Parsing configuration statements...
                    </div>
                  ) : !statementsData?.parser_type ? (
                    <div className="p-6 text-center text-[#64748B]">
                      <IconTerminal2 size={28} className="mx-auto mb-2 text-[#475569]" />
                      <div className="text-xs text-[#94A3B8] uppercase font-bold">
                        No Parser Available
                      </div>
                      <p className="text-[11px] text-[#64748B] mt-1">
                        Vendor is classified as UNKNOWN. Awaiting Unknown Syntax Learning Gate.
                      </p>
                    </div>
                  ) : filteredStatements.length === 0 ? (
                    <div className="h-full flex items-center justify-center text-xs text-[#64748B]">
                      No statements match filter
                    </div>
                  ) : (
                    filteredStatements.map((stmt) => (
                      <div
                        key={stmt.line_no}
                        className="py-1.5 px-2 hover:bg-[#0E141D] transition-colors rounded-xs flex flex-col gap-0.5"
                      >
                        <div className="flex items-center justify-between text-[10px] text-[#64748B]">
                          <div className="flex items-center gap-1.5">
                            <span className="px-1 py-0.2 rounded-xs bg-[#151D29] text-[#38BDF8] border border-[#1E293B] font-bold">
                              L{stmt.line_no}
                            </span>
                            {stmt.context.length > 0 && (
                              <span className="text-[#94A3B8]">
                                {stmt.context.join(' > ')}
                              </span>
                            )}
                          </div>
                          <span className="text-[#475569]">{stmt.parser_type}</span>
                        </div>
                        <div className="text-[#E2E8F0] select-text font-mono text-[11px]">
                          {stmt.raw}
                        </div>
                        <div className="text-[10px] text-[#38BDF8]/70 select-text truncate">
                          path: {stmt.normalized_path}
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}

            {/* Tab 3: Security Facts & Coverage Viewer */}
            {activeTab === 'facts' && (
              <div className="flex-1 flex flex-col min-h-0 bg-[#090D12]">
                {/* Coverage Summary Cards */}
                {factsData && (
                  <div className="p-3 bg-[#0E141D] border-b border-[#1E293B] shrink-0">
                    <div className="grid grid-cols-5 gap-2 text-center font-mono">
                      <div className="p-2 bg-[#090D12] border border-[#1E293B] rounded-xs">
                        <div className="text-[10px] text-[#64748B] uppercase">Total Statements</div>
                        <div className="text-sm font-bold text-white mt-0.5">{factsData.total_statements}</div>
                      </div>
                      <div className="p-2 bg-[#090D12] border border-[#1E293B] rounded-xs">
                        <div className="text-[10px] text-[#64748B] uppercase">Mapped Facts</div>
                        <div className="text-sm font-bold text-[#38BDF8] mt-0.5">{factsData.mapped_statements}</div>
                      </div>
                      <div className="p-2 bg-[#090D12] border border-[#1E293B] rounded-xs">
                        <div className="text-[10px] text-[#64748B] uppercase">Pack Coverage</div>
                        <div className="text-sm font-bold text-[#10B981] mt-0.5">{factsData.coverage_percentage.toFixed(1)}%</div>
                      </div>
                      <div className="p-2 bg-[#090D12] border border-[#1E293B] rounded-xs">
                        <div className="text-[10px] text-[#64748B] uppercase">Security Candidates</div>
                        <div className="text-sm font-bold text-[#FBBF24] mt-0.5">{factsData.unrecognised_security_candidates}</div>
                      </div>
                      <div className="p-2 bg-[#090D12] border border-[#1E293B] rounded-xs">
                        <div className="text-[10px] text-[#64748B] uppercase">Unparsed / Other</div>
                        <div className="text-sm font-bold text-[#94A3B8] mt-0.5">{factsData.unparsed_other}</div>
                      </div>
                    </div>
                  </div>
                )}

                {/* Filter and Category Controls */}
                <div className="p-2 bg-[#0E141D] border-b border-[#1E293B] shrink-0 flex items-center gap-2">
                  <div className="relative flex-1">
                    <input
                      type="text"
                      value={factFilter}
                      onChange={(e) => setFactFilter(e.target.value)}
                      placeholder="Filter facts by field name (e.g. mgmt.ssh, snmp, auth)..."
                      className="w-full bg-[#090D12] border border-[#1E293B] rounded-xs px-2.5 py-1 text-xs font-mono text-white placeholder-[#475569] focus:outline-none focus:border-[#0284C7]"
                    />
                  </div>
                  <select
                    value={factCategoryFilter}
                    onChange={(e) => setFactCategoryFilter(e.target.value)}
                    className="bg-[#090D12] border border-[#1E293B] rounded-xs px-2 py-1 text-xs font-mono text-white focus:outline-none focus:border-[#0284C7]"
                  >
                    <option value="ALL">ALL CATEGORIES</option>
                    <option value="management">MANAGEMENT</option>
                    <option value="authentication">AUTHENTICATION</option>
                    <option value="session">SESSION</option>
                    <option value="snmp">SNMP</option>
                    <option value="logging">LOGGING</option>
                    <option value="time">TIME</option>
                    <option value="services">SERVICES</option>
                    <option value="crypto">CRYPTO</option>
                    <option value="network_policy">NETWORK POLICY</option>
                  </select>
                </div>

                {/* Facts List & Details */}
                <div className="flex-1 overflow-y-auto divide-y divide-[#1E293B]/60 p-2 font-mono text-xs">
                  {factsLoading ? (
                    <div className="h-full flex items-center justify-center text-xs text-[#64748B]">
                      Evaluating declarative vendor mapping pack...
                    </div>
                  ) : !factsData || Object.keys(factsData.facts).length === 0 ? (
                    <div className="p-6 text-center text-[#64748B]">
                      <IconShield size={28} className="mx-auto mb-2 text-[#475569]" />
                      <div className="text-xs text-[#94A3B8] uppercase font-bold">
                        No Canonical Facts Extracted
                      </div>
                      <p className="text-[11px] text-[#64748B] mt-1">
                        No mapping pack matched this configuration vendor or statements.
                      </p>
                    </div>
                  ) : (
                    (() => {
                      const allFactEntries = Object.entries(factsData.facts)
                      const filtered = allFactEntries.filter(([field, fact]) => {
                        const matchText = factFilter.toLowerCase()
                        const matchesQuery =
                          !matchText ||
                          field.toLowerCase().includes(matchText) ||
                          String(fact.value).toLowerCase().includes(matchText)
                        const matchesCategory =
                          factCategoryFilter === 'ALL' ||
                          fact.category.toLowerCase() === factCategoryFilter.toLowerCase()
                        return matchesQuery && matchesCategory
                      })

                      if (filtered.length === 0) {
                        return (
                          <div className="h-full flex items-center justify-center text-xs text-[#64748B]">
                            No security facts match filter criteria
                          </div>
                        )
                      }

                      return filtered.map(([field, fact]) => {
                        const isExpanded = expandedEvidenceField === field
                        const valueStr =
                          typeof fact.value === 'boolean'
                            ? (fact.value ? 'true' : 'false')
                            : fact.value === null
                              ? 'null'
                              : typeof fact.value === 'object'
                                ? JSON.stringify(fact.value)
                                : String(fact.value)

                        return (
                          <div
                            key={field}
                            className="py-2 px-2.5 hover:bg-[#0E141D] transition-colors rounded-xs flex flex-col gap-1.5"
                          >
                            <div className="flex items-center justify-between">
                              <div className="flex items-center gap-2">
                                <span className="text-[#38BDF8] font-bold select-text">{field}</span>
                                <span className="text-[10px] uppercase px-1 py-0.2 rounded-xs bg-[#151D29] text-[#94A3B8] border border-[#1E293B]">
                                  {fact.category}
                                </span>
                              </div>
                              <StatusBadge status={fact.state} size="sm" />
                            </div>

                            <div className="flex items-center justify-between text-[11px]">
                              <div className="flex items-center gap-2">
                                <span className="text-[#64748B]">Value:</span>
                                <span className="text-[#A7F3D0] bg-[#064E3B]/20 px-1.5 py-0.5 rounded-xs border border-[#059669]/30 select-text font-bold">
                                  {valueStr}
                                </span>
                                {fact.value_type && (
                                  <span className="text-[10px] text-[#475569]">({fact.value_type})</span>
                                )}
                              </div>
                              <div className="text-[10px] text-[#64748B]">
                                Confidence: {Math.round(fact.confidence * 100)}%
                              </div>
                            </div>

                            {/* Evidence lines toggle */}
                            {fact.evidence && fact.evidence.length > 0 && (
                              <div className="mt-1 pt-1 border-t border-[#1E293B]/40">
                                <button
                                  type="button"
                                  onClick={() =>
                                    setExpandedEvidenceField(isExpanded ? null : field)
                                  }
                                  className="text-[10px] text-[#64748B] hover:text-[#94A3B8] flex items-center gap-1 cursor-pointer"
                                >
                                  {isExpanded ? <IconChevronDown size={12} /> : <IconChevronRight size={12} />}
                                  <span>EVIDENCE ({fact.evidence.length} LINE{fact.evidence.length === 1 ? '' : 'S'}):</span>
                                  <div className="flex items-center gap-1">
                                    {fact.evidence.map((ev, idx) => (
                                      <span
                                        key={idx}
                                        className="px-1 py-0.2 bg-[#151D29] text-[#38BDF8] rounded-xs border border-[#1E293B]"
                                      >
                                        L{ev.line_no}
                                      </span>
                                    ))}
                                  </div>
                                </button>

                                {isExpanded && (
                                  <div className="mt-1.5 pl-2 border-l border-[#1E293B] space-y-1">
                                    {fact.evidence.map((ev, idx) => (
                                      <div key={idx} className="text-[10px] text-[#94A3B8] bg-[#090D12] p-1.5 rounded-xs border border-[#1E293B]">
                                        <div className="flex items-center justify-between text-[#64748B] mb-0.5">
                                          <span className="text-[#38BDF8] font-bold">Line {ev.line_no}</span>
                                          {ev.context && ev.context.length > 0 && (
                                            <span className="truncate max-w-[200px]">{ev.context.join(' > ')}</span>
                                          )}
                                        </div>
                                        <div className="text-[#E2E8F0] select-text">{ev.raw}</div>
                                      </div>
                                    ))}
                                  </div>
                                )}
                              </div>
                            )}
                          </div>
                        )
                      })
                    })()
                  )}
                </div>

                {/* Collapsible Unrecognised Security Candidates Pane */}
                {factsData && factsData.unrecognised && factsData.unrecognised.length > 0 && (
                  <div className="border-t border-[#1E293B] bg-[#0E141D] shrink-0 font-mono text-xs">
                    <button
                      type="button"
                      onClick={() => setShowUnrecognisedCandidates(!showUnrecognisedCandidates)}
                      className="w-full px-3 py-2 flex items-center justify-between text-left hover:bg-[#151D29] transition-colors cursor-pointer"
                    >
                      <div className="flex items-center gap-2">
                        <IconAlertTriangle size={14} className="text-[#FBBF24]" />
                        <span className="text-xs font-bold text-white uppercase tracking-wider">
                          Unmapped Security Candidates
                        </span>
                        <span className="px-1.5 py-0.2 rounded-xs bg-[#FBBF24]/10 text-[10px] text-[#FBBF24] border border-[#FBBF24]/30">
                          {factsData.unrecognised.length}
                        </span>
                      </div>
                      <div className="flex items-center gap-1 text-[11px] text-[#64748B]">
                        <span>{showUnrecognisedCandidates ? 'COLLAPSE' : 'EXPAND'}</span>
                        {showUnrecognisedCandidates ? <IconChevronDown size={13} /> : <IconChevronRight size={13} />}
                      </div>
                    </button>

                    {showUnrecognisedCandidates && (
                      <div className="max-h-48 overflow-y-auto p-2 bg-[#090D12] border-t border-[#1E293B] divide-y divide-[#1E293B]/50">
                        <div className="text-[10px] text-[#64748B] pb-1.5">
                          Statements flagged by triage heuristics as security-relevant but not yet claimed by declarative vendor packs.
                        </div>
                        {factsData.unrecognised.map((unrec, idx) => (
                          <div key={idx} className="py-1 px-1 flex items-start justify-between gap-2">
                            <div className="flex items-start gap-1.5 min-w-0">
                              <span className="shrink-0 px-1 py-0.2 rounded-xs bg-[#151D29] text-[#FBBF24] border border-[#1E293B] text-[10px] font-bold">
                                L{unrec.line_no}
                              </span>
                              <div className="min-w-0">
                                {unrec.context && unrec.context.length > 0 && (
                                  <div className="text-[9px] text-[#64748B] truncate">
                                    {unrec.context.join(' > ')}
                                  </div>
                                )}
                                <div className="text-[11px] text-[#CBD5E1] truncate select-text">
                                  {unrec.raw}
                                </div>
                              </div>
                            </div>
                            <span className="shrink-0 text-[9px] uppercase px-1 py-0.2 rounded-xs bg-[#FBBF24]/10 text-[#FBBF24] border border-[#FBBF24]/20">
                              TRIAGE CANDIDATE
                            </span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>
        ) : (
          <div className="h-full flex flex-col items-center justify-center p-6 text-center text-[#64748B] font-mono">
            <IconFileCode size={32} stroke={1.25} className="text-[#334155] mb-2" />
            <div className="text-xs text-[#94A3B8] uppercase font-bold tracking-wider">
              No Configuration Selected
            </div>
            <p className="text-[11px] text-[#64748B] max-w-xs mt-1">
              Select a device configuration from the fleet list on the left to inspect its redacted content and cryptographic verification metadata.
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
