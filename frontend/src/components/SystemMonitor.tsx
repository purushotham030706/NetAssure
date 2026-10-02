import React, { useState, useEffect } from 'react'
import {
  IconActivity,
  IconServer,
  IconDatabase,
  IconShieldLock,
  IconCpu,
  IconRefresh,
  IconCheck,
  IconAlertTriangle,
  IconTerminal2,
  IconListCheck,
} from '@tabler/icons-react'
import { StatusBadge } from './ui/StatusBadge'
import { MetadataRow } from './ui/MetadataRow'
import { SectionHeader } from './ui/SectionHeader'

interface HealthData {
  status: string
  app: string
  version: string
}

export function SystemMonitor() {
  const [health, setHealth] = useState<HealthData | null>(null)
  const [latency, setLatency] = useState<number | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<string | null>(null)
  const [lastCheckTime, setLastCheckTime] = useState<string>('')

  const probeBackend = async () => {
    setLoading(true)
    setError(null)
    const start = performance.now()
    try {
      let res: Response
      try {
        res = await fetch('/health')
      } catch {
        res = await fetch('http://127.0.0.1:8000/health')
      }

      const elapsed = Math.round(performance.now() - start)
      if (!res.ok) {
        throw new Error(`Service returned HTTP ${res.status}`)
      }
      const data: HealthData = await res.json()
      setHealth(data)
      setLatency(elapsed)
      setLastCheckTime(new Date().toLocaleTimeString())
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Backend unreachable')
      setHealth(null)
      setLatency(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    probeBackend()
  }, [])

  return (
    <div className="flex-1 overflow-y-auto bg-[#090D12] p-6 text-white">
      <div className="max-w-6xl mx-auto flex flex-col gap-6">
        {/* Header Bar */}
        <div className="flex items-center justify-between pb-4 border-b border-[#1E293B]">
          <div className="flex items-center gap-2.5">
            <div className="p-1.5 rounded-xs bg-[#0284C7]/10 border border-[#0284C7]/40 text-[#38BDF8]">
              <IconActivity size={18} stroke={1.75} />
            </div>
            <div>
              <h1 className="text-sm font-mono font-bold uppercase text-white tracking-wider">
                System Diagnostics & Infrastructure Telemetry
              </h1>
              <p className="text-[11px] font-mono text-[#64748B]">
                Engine readiness, local SQLite database, and ingestion pipeline parameters
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {lastCheckTime && (
              <span className="text-[10px] font-mono text-[#64748B]">
                LAST PROBED: {lastCheckTime}
              </span>
            )}
            <button
              type="button"
              onClick={probeBackend}
              disabled={loading}
              className="px-3 py-1.5 bg-[#151D29] hover:bg-[#1E293B] text-[#94A3B8] hover:text-white rounded-xs border border-[#1E293B] text-xs font-mono flex items-center gap-1.5 transition-colors cursor-pointer disabled:opacity-50"
            >
              <IconRefresh size={13} className={loading ? 'animate-spin' : ''} />
              <span>PROBE ENGINE</span>
            </button>
          </div>
        </div>

        {/* Primary Status Banner */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <div className="p-3 bg-[#0E141D] border border-[#1E293B] rounded-xs flex flex-col justify-between">
            <div className="flex items-center justify-between text-[11px] font-mono text-[#64748B] mb-2">
              <span>CORE SERVICE</span>
              <IconServer size={14} className="text-[#38BDF8]" />
            </div>
            <div className="flex items-baseline justify-between">
              <span className="text-sm font-mono font-bold text-white">
                {health?.app || 'NetAssure'}
              </span>
              <StatusBadge
                status={health?.status === 'ok' ? 'ONLINE' : error ? 'OFFLINE' : 'PENDING'}
                size="sm"
              />
            </div>
          </div>

          <div className="p-3 bg-[#0E141D] border border-[#1E293B] rounded-xs flex flex-col justify-between">
            <div className="flex items-center justify-between text-[11px] font-mono text-[#64748B] mb-2">
              <span>PROBE LATENCY</span>
              <IconActivity size={14} className="text-[#38BDF8]" />
            </div>
            <div className="flex items-baseline justify-between">
              <span className="text-sm font-mono font-bold text-white">
                {latency !== null ? `${latency} ms` : '—'}
              </span>
              <span className="text-[10px] font-mono text-[#64748B]">LOOPBACK HTTP</span>
            </div>
          </div>

          <div className="p-3 bg-[#0E141D] border border-[#1E293B] rounded-xs flex flex-col justify-between">
            <div className="flex items-center justify-between text-[11px] font-mono text-[#64748B] mb-2">
              <span>STORAGE ENGINE</span>
              <IconDatabase size={14} className="text-[#38BDF8]" />
            </div>
            <div className="flex items-baseline justify-between">
              <span className="text-sm font-mono font-bold text-white">SQLite 3 / WAL</span>
              <span className="text-[10px] font-mono text-[#38BDF8]">OPERATIONAL</span>
            </div>
          </div>

          <div className="p-3 bg-[#0E141D] border border-[#1E293B] rounded-xs flex flex-col justify-between">
            <div className="flex items-center justify-between text-[11px] font-mono text-[#64748B] mb-2">
              <span>ACTIVE PHASE</span>
              <IconShieldLock size={14} className="text-[#38BDF8]" />
            </div>
            <div className="flex items-baseline justify-between">
              <span className="text-sm font-mono font-bold text-white">Phase 2 MVP</span>
              <span className="text-[10px] font-mono text-[#38BDF8]">INGESTION READY</span>
            </div>
          </div>
        </div>

        {/* Detailed Configuration Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {/* Ingestion & Sanitization Parameters */}
          <div className="bg-[#0E141D] border border-[#1E293B] rounded-xs flex flex-col">
            <SectionHeader
              title="INGESTION & REDACTION SPECIFICATION"
              icon={IconShieldLock}
            />
            <div className="divide-y divide-[#1E293B]">
              <MetadataRow label="MAX PAYLOAD SIZE" value="2,097,152 bytes (2.0 MB strict limit)" />
              <MetadataRow label="CHARACTER ENCODING" value="UTF-8 (binary/NUL bytes rejected)" />
              <MetadataRow label="PERMITTED EXTENSIONS" value=".cfg, .conf, .txt, .set, .log" />
              <MetadataRow
                label="SECRET SANITIZATION"
                value="In-memory pre-storage redaction active"
              />
              <MetadataRow
                label="REDACTION COVERAGE"
                value="Cisco Type-5 hashes, Type-7 passwords, SNMP communities, Pre-Shared Keys, Secrets"
              />
              <MetadataRow
                label="PLAINTEXT DISK PERSISTENCE"
                value={<span className="text-[#F43F5E]">DISALLOWED (Zero plaintext saved)</span>}
              />
              <MetadataRow
                label="TAMPER FINGERPRINT"
                value="SHA-256 computed on post-redacted content"
              />
            </div>
          </div>

          {/* Parsers & Vendor Compatibility */}
          <div className="bg-[#0E141D] border border-[#1E293B] rounded-xs flex flex-col">
            <SectionHeader
              title="PARSER ARCHITECTURE & VENDOR SUPPORT"
              icon={IconTerminal2}
            />
            <div className="divide-y divide-[#1E293B]">
              <div className="p-3 flex items-center justify-between text-xs font-mono">
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-[#10B981]"></span>
                  <span className="text-white font-bold">indent_cli</span>
                  <span className="text-[#64748B]">(Cisco IOS-XE / ASA hierarchy)</span>
                </div>
                <span className="text-[10px] px-1.5 py-0.5 rounded-xs bg-[#10B981]/10 text-[#10B981] border border-[#10B981]/30">
                  ACTIVE
                </span>
              </div>
              <div className="p-3 flex items-center justify-between text-xs font-mono">
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-[#10B981]"></span>
                  <span className="text-white font-bold">fortios_block</span>
                  <span className="text-[#64748B]">(Fortinet FortiOS config blocks)</span>
                </div>
                <span className="text-[10px] px-1.5 py-0.5 rounded-xs bg-[#10B981]/10 text-[#10B981] border border-[#10B981]/30">
                  ACTIVE
                </span>
              </div>
              <div className="p-3 flex items-center justify-between text-xs font-mono">
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-[#10B981]"></span>
                  <span className="text-white font-bold">junos_set</span>
                  <span className="text-[#64748B]">(Juniper Junos 'set' commands)</span>
                </div>
                <span className="text-[10px] px-1.5 py-0.5 rounded-xs bg-[#10B981]/10 text-[#10B981] border border-[#10B981]/30">
                  ACTIVE
                </span>
              </div>
              <div className="p-3 flex items-center justify-between text-xs font-mono">
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-[#64748B]"></span>
                  <span className="text-[#94A3B8]">Ollama AI Engine</span>
                  <span className="text-[#64748B]">(Local LLM offline inference)</span>
                </div>
                <span className="text-[10px] px-1.5 py-0.5 rounded-xs bg-[#151D29] text-[#64748B] border border-[#1E293B]">
                  PHASE 6
                </span>
              </div>
              <MetadataRow
                label="PARSER LINEAGE PRESERVATION"
                value="Line numbers, raw text, and parent block paths preserved"
              />
            </div>
          </div>
        </div>

        {/* REST API Surface Directory */}
        <div className="bg-[#0E141D] border border-[#1E293B] rounded-xs flex flex-col">
          <SectionHeader
            title="ACTIVE REST API INTERFACES"
            icon={IconListCheck}
            count={6}
          />
          <div className="divide-y divide-[#1E293B] text-xs font-mono">
            <div className="p-2.5 flex items-center justify-between hover:bg-[#151D29]/40">
              <div className="flex items-center gap-3">
                <span className="px-1.5 py-0.5 rounded-xs bg-[#0284C7]/20 text-[#38BDF8] border border-[#0284C7]/40 text-[10px] font-bold">
                  GET
                </span>
                <span className="text-white">/health</span>
              </div>
              <span className="text-[11px] text-[#64748B]">Service health probe and operational status</span>
            </div>

            <div className="p-2.5 flex items-center justify-between hover:bg-[#151D29]/40">
              <div className="flex items-center gap-3">
                <span className="px-1.5 py-0.5 rounded-xs bg-[#0284C7]/20 text-[#38BDF8] border border-[#0284C7]/40 text-[10px] font-bold">
                  GET
                </span>
                <span className="text-white">/configs/{'{configuration_id}'}/statements</span>
              </div>
              <span className="text-[11px] text-[#64748B]">
                Retrieve deterministic parsed statements with line numbers and provenance
              </span>
            </div>

            <div className="p-2.5 flex items-center justify-between hover:bg-[#151D29]/40">
              <div className="flex items-center gap-3">
                <span className="px-1.5 py-0.5 rounded-xs bg-[#10B981]/20 text-[#34D399] border border-[#10B981]/40 text-[10px] font-bold">
                  POST
                </span>
                <span className="text-white">/configs</span>
              </div>
              <span className="text-[11px] text-[#64748B]">
                Multipart file upload or JSON/form text ingestion with redaction
              </span>
            </div>

            <div className="p-2.5 flex items-center justify-between hover:bg-[#151D29]/40">
              <div className="flex items-center gap-3">
                <span className="px-1.5 py-0.5 rounded-xs bg-[#0284C7]/20 text-[#38BDF8] border border-[#0284C7]/40 text-[10px] font-bold">
                  GET
                </span>
                <span className="text-white">/configs</span>
              </div>
              <span className="text-[11px] text-[#64748B]">
                List all ingested configurations with SHA-256 fingerprints
              </span>
            </div>

            <div className="p-2.5 flex items-center justify-between hover:bg-[#151D29]/40">
              <div className="flex items-center gap-3">
                <span className="px-1.5 py-0.5 rounded-xs bg-[#0284C7]/20 text-[#38BDF8] border border-[#0284C7]/40 text-[10px] font-bold">
                  GET
                </span>
                <span className="text-white">/configs/{'{configuration_id}'}</span>
              </div>
              <span className="text-[11px] text-[#64748B]">
                Retrieve sanitized configuration artifact and device metadata
              </span>
            </div>

            <div className="p-2.5 flex items-center justify-between hover:bg-[#151D29]/40">
              <div className="flex items-center gap-3">
                <span className="px-1.5 py-0.5 rounded-xs bg-[#0284C7]/20 text-[#38BDF8] border border-[#0284C7]/40 text-[10px] font-bold">
                  GET
                </span>
                <span className="text-white">/audits/{'{audit_run_id}'}</span>
              </div>
              <span className="text-[11px] text-[#64748B]">
                Retrieve audit run execution state and linked configuration
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
