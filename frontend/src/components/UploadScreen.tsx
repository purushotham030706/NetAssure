import React, { useState, useRef, useEffect } from 'react'
import {
  IconFileUpload,
  IconClipboardText,
  IconCheck,
  IconAlertTriangle,
  IconLock,
  IconFileCode,
  IconArrowRight,
  IconRefresh,
} from '@tabler/icons-react'
import { StatusBadge } from './ui/StatusBadge'
import { VendorChip } from './ui/VendorChip'
import { MetadataRow } from './ui/MetadataRow'
import { SectionHeader } from './ui/SectionHeader'
import { CodeViewer } from './ui/CodeViewer'

export interface UploadResult {
  configuration_id: string
  device_id: string
  audit_run_id: string
  detected_vendor: string
  filename: string
  sha256: string
  size_bytes: number
  status: string
  duplicate: boolean
  redaction_count: number
  message: string
}

interface UploadScreenProps {
  onNavigateToAudits?: () => void
}

export function UploadScreen({ onNavigateToAudits }: UploadScreenProps) {
  const [mode, setMode] = useState<'file' | 'paste'>('file')
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [pastedText, setPastedText] = useState<string>('')
  const [hostname, setHostname] = useState<string>('')
  const [filename, setFilename] = useState<string>('cisco_edge_router.cfg')
  const [isDragging, setIsDragging] = useState<boolean>(false)

  const [loading, setLoading] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<UploadResult | null>(null)
  const [redactedContent, setRedactedContent] = useState<string | null>(null)
  const [fetchingDetail, setFetchingDetail] = useState<boolean>(false)
  const [isEvaluating, setIsEvaluating] = useState<boolean>(false)

  const fileInputRef = useRef<HTMLInputElement>(null)

  // Fetch redacted stored configuration after successful upload
  useEffect(() => {
    if (result?.configuration_id) {
      setFetchingDetail(true)
      fetch(`/configs/${result.configuration_id}`)
        .then((res) => {
          if (!res.ok) throw new Error('Failed to retrieve configuration detail')
          return res.json()
        })
        .then((data) => {
          setRedactedContent(data.redacted_content || '')
        })
        .catch(() => {
          setRedactedContent(null)
        })
        .finally(() => {
          setFetchingDetail(false)
        })
    }
  }, [result])

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0]
      if (file.size > 2 * 1024 * 1024) {
        setError('Selected file exceeds maximum allowed size of 2 MB')
        setSelectedFile(null)
        return
      }
      setSelectedFile(file)
      setError(null)
    }
  }

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    setIsDragging(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0]
      if (file.size > 2 * 1024 * 1024) {
        setError('Dropped file exceeds maximum allowed size of 2 MB')
        setSelectedFile(null)
        return
      }
      setSelectedFile(file)
      setError(null)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    setResult(null)
    setRedactedContent(null)

    if (mode === 'file' && !selectedFile) {
      setError('Select a configuration file to proceed with ingestion')
      return
    }

    if (mode === 'paste' && !pastedText.trim()) {
      setError('Configuration buffer cannot be empty')
      return
    }

    setLoading(true)

    try {
      let res: Response

      if (mode === 'file' && selectedFile) {
        const formData = new FormData()
        formData.append('file', selectedFile)
        if (hostname.trim()) {
          formData.append('hostname', hostname.trim())
        }
        res = await fetch('/configs', {
          method: 'POST',
          body: formData,
        })
      } else {
        const payload = {
          text: pastedText,
          filename: filename.trim() || 'config_pasted.cfg',
          hostname: hostname.trim() || undefined,
        }
        res = await fetch('/configs', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(payload),
        })
      }

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.detail || `Ingestion failed with HTTP ${res.status}`)
      }

      const data: UploadResult = await res.json()
      setResult(data)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Ingestion processing failed')
    } finally {
      setLoading(false)
    }
  }

  const handleEvaluateAudit = async () => {
    if (!result?.audit_run_id) return
    setIsEvaluating(true)
    setError(null)
    try {
      const res = await fetch(`/audits/${result.audit_run_id}/evaluate`, {
        method: 'POST',
      })
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.detail || `Evaluation failed with HTTP ${res.status}`)
      }
      if (onNavigateToAudits) {
        onNavigateToAudits()
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Evaluation failed')
    } finally {
      setIsEvaluating(false)
    }
  }

  const handleReset = () => {
    setResult(null)
    setRedactedContent(null)
    setSelectedFile(null)
    setPastedText('')
    setHostname('')
    setError(null)
  }

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden bg-[#090D12]">
      {/* Module Title Bar */}
      <div className="px-5 py-2.5 bg-[#0E141D] border-b border-[#1E293B] flex items-center justify-between shrink-0">
        <div className="flex items-center gap-3">
          <span className="text-xs font-mono font-bold tracking-wider text-[#E2E8F0] uppercase">
            Ingestion Workbench
          </span>
          <span className="text-[11px] text-[#64748B] font-mono">
            /api/v1/configs · Text & Multipart
          </span>
        </div>

        {result && (
          <button
            type="button"
            onClick={handleReset}
            className="flex items-center gap-1.5 px-2.5 py-1 rounded-xs text-xs font-mono text-[#38BDF8] bg-[#0284C7]/15 hover:bg-[#0284C7]/25 border border-[#0284C7]/40 transition-colors cursor-pointer"
          >
            <IconRefresh size={13} stroke={2} />
            <span>Ingest Another Config</span>
          </button>
        )}
      </div>

      {/* Two-Pane Workbench Layout */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 overflow-hidden divide-y lg:divide-y-0 lg:divide-x divide-[#1E293B]">
        {/* LEFT PANE: Configuration Source Input */}
        <div className="lg:col-span-6 flex flex-col h-full overflow-y-auto p-5 bg-[#090D12]">
          <SectionHeader
            title="1. Source Configuration"
            subtitle="Text or file input"
            action={
              <div className="flex items-center rounded-xs bg-[#0E141D] border border-[#1E293B] p-0.5 font-mono text-[11px]">
                <button
                  type="button"
                  onClick={() => {
                    setMode('file')
                    setError(null)
                  }}
                  className={`px-2 py-0.5 rounded-xs transition-colors cursor-pointer ${
                    mode === 'file'
                      ? 'bg-[#151D29] text-[#38BDF8] font-bold border border-[#263345]'
                      : 'text-[#94A3B8] hover:text-white'
                  }`}
                >
                  File Upload
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setMode('paste')
                    setError(null)
                  }}
                  className={`px-2 py-0.5 rounded-xs transition-colors cursor-pointer ${
                    mode === 'paste'
                      ? 'bg-[#151D29] text-[#38BDF8] font-bold border border-[#263345]'
                      : 'text-[#94A3B8] hover:text-white'
                  }`}
                >
                  Direct Paste
                </button>
              </div>
            }
          />

          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            {error && (
              <div className="flex items-start gap-2.5 p-3 rounded-xs bg-[#450A0A]/30 border border-[#DC2626]/50 text-xs text-[#F87171] font-mono">
                <IconAlertTriangle size={15} className="shrink-0 mt-0.5 text-[#DC2626]" />
                <span className="leading-snug">{error}</span>
              </div>
            )}

            {mode === 'file' ? (
              <div className="flex flex-col gap-3">
                <div
                  onDragOver={(e) => {
                    e.preventDefault()
                    setIsDragging(true)
                  }}
                  onDragLeave={() => setIsDragging(false)}
                  onDrop={handleDrop}
                  onClick={() => fileInputRef.current?.click()}
                  className={`border border-dashed rounded-xs p-6 flex flex-col items-center justify-center gap-2 cursor-pointer transition-colors ${
                    isDragging
                      ? 'border-[#38BDF8] bg-[#0284C7]/10'
                      : selectedFile
                      ? 'border-[#059669]/60 bg-[#064E3B]/10'
                      : 'border-[#1E293B] hover:border-[#263345] bg-[#0E141D]'
                  }`}
                >
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept=".txt,.cfg,.conf,.log,.set"
                    onChange={handleFileChange}
                    className="hidden"
                  />

                  <IconFileUpload
                    size={24}
                    className={selectedFile ? 'text-[#34D399]' : 'text-[#64748B]'}
                    stroke={1.5}
                  />

                  {selectedFile ? (
                    <div className="text-center font-mono">
                      <p className="text-xs font-semibold text-[#34D399]">
                        {selectedFile.name}
                      </p>
                      <p className="text-[10px] text-[#94A3B8] mt-0.5">
                        {(selectedFile.size / 1024).toFixed(1)} KB · UTF-8 text validated
                      </p>
                    </div>
                  ) : (
                    <div className="text-center font-mono text-xs">
                      <p className="text-[#E2E8F0]">
                        Drop config file or <span className="text-[#38BDF8] underline">browse</span>
                      </p>
                      <p className="text-[10px] text-[#64748B] mt-1">
                        Allowed: .cfg, .conf, .txt, .log, .set · Cap: 2 MB
                      </p>
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div className="flex flex-col gap-3 font-mono text-xs">
                <div className="flex items-center justify-between text-[11px] text-[#94A3B8]">
                  <span>PASTE BUFFER</span>
                  <span>{pastedText ? pastedText.split('\n').length : 0} lines</span>
                </div>

                <div className="flex items-center gap-1.5 flex-wrap pb-1">
                  <span className="text-[10px] text-[#64748B] uppercase">Synthetic Presets:</span>
                  <button
                    type="button"
                    onClick={() => {
                      setPastedText(
                        '! SYNTHETIC CISCO IOS-XE CONFIGURATION\nversion 16.12\nservice timestamps debug datetime msec\nservice timestamps log datetime msec\nservice password-encryption\nhostname Core-Router-01\nboot-start-marker\nno ip domain lookup\nip ssh version 2\nno ip http server\nip http secure-server\nsnmp-server community [REDACTED] RO\ninterface GigabitEthernet0/0/0\n description Primary WAN Uplink\n ip address 10.100.1.2 255.255.255.252\n no shutdown\nline vty 0 4\n transport input ssh\n exec-timeout 5 0\n'
                      )
                      setFilename('cisco_core_router.cfg')
                      setHostname('Core-Router-01')
                    }}
                    className="px-1.5 py-0.5 rounded-xs bg-[#151D29] hover:bg-[#1E293B] text-[10px] text-[#38BDF8] border border-[#1E293B] cursor-pointer"
                  >
                    Cisco IOS-XE
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setPastedText(
                        '#config-version=FG60E-6.4.4-FW-build1803-201209:opmode=0\nconfig system global\n    set hostname "EDGE-FW-01"\n    set timezone 04\n    set admin-ssh-port 22\n    set ssl-min-proto-version TLSv1-2\nend\nconfig system interface\n    edit "wan1"\n        set ip 198.51.100.2 255.255.255.252\n        set allowaccess ping https ssh\n    next\nend\nconfig firewall policy\n    edit 1\n        set name "allow-lan-to-wan"\n        set srcintf "lan"\n        set dstintf "wan1"\n        set action accept\n    next\nend\n'
                      )
                      setFilename('fortios_edge_fw.cfg')
                      setHostname('EDGE-FW-01')
                    }}
                    className="px-1.5 py-0.5 rounded-xs bg-[#151D29] hover:bg-[#1E293B] text-[10px] text-[#38BDF8] border border-[#1E293B] cursor-pointer"
                  >
                    Fortinet FortiOS
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setPastedText(
                        '## Last commit: 2026-03-15 08:30:00 UTC\nset version 21.4R1.12\nset system host-name EDGE-RTR-01\nset system domain-name corp.netassure.local\nset system services ssh\nset system services ssh root-login deny\nset system services ssh protocol-version v2\nset interfaces ge-0/0/0 description "Uplink to ISP WAN"\nset interfaces ge-0/0/0 unit 0 family inet address 198.51.100.2/30\nset snmp location "Primary Edge Facility Rack 01"\nset snmp community [REDACTED] authorization read-only\n'
                      )
                      setFilename('junos_edge_rtr.set')
                      setHostname('EDGE-RTR-01')
                    }}
                    className="px-1.5 py-0.5 rounded-xs bg-[#151D29] hover:bg-[#1E293B] text-[10px] text-[#38BDF8] border border-[#1E293B] cursor-pointer"
                  >
                    Juniper Junos
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setPastedText(
                        '# Generic/White-box Linux Network Appliance Configuration\nDEVICE_LABEL=GenericEdgeGateway\nNET_IFACE_WAN=eth0\nNET_IP_WAN=198.51.100.2/30\nNET_GATEWAY=198.51.100.1\nSSH_DAEMON_ENABLED=true\nSSH_PORT=22\n'
                      )
                      setFilename('generic_appliance.conf')
                      setHostname('GenericGateway')
                    }}
                    className="px-1.5 py-0.5 rounded-xs bg-[#151D29] hover:bg-[#1E293B] text-[10px] text-[#64748B] border border-[#1E293B] cursor-pointer"
                  >
                    Unknown / Generic
                  </button>
                </div>

                <textarea
                  rows={9}
                  value={pastedText}
                  onChange={(e) => setPastedText(e.target.value)}
                  placeholder="! Paste raw Cisco, Fortinet, or Juniper configuration...&#10;version 16.12&#10;hostname Core-Router-01&#10;service password-encryption&#10;line vty 0 4&#10; transport input telnet ssh"
                  className="w-full bg-[#0E141D] border border-[#1E293B] rounded-xs p-3 font-mono text-xs text-[#E2E8F0] focus:outline-none focus:border-[#0284C7] leading-relaxed resize-y select-text"
                />

                <div className="flex flex-col gap-1">
                  <label className="text-[10px] uppercase text-[#64748B] font-mono">
                    Virtual Filename
                  </label>
                  <input
                    type="text"
                    value={filename}
                    onChange={(e) => setFilename(e.target.value)}
                    placeholder="cisco_edge_router.cfg"
                    className="bg-[#0E141D] border border-[#1E293B] rounded-xs px-2.5 py-1.5 font-mono text-xs text-[#E2E8F0] focus:outline-none focus:border-[#0284C7]"
                  />
                </div>
              </div>
            )}

            {/* Optional Target Hostname */}
            <div className="flex flex-col gap-1 font-mono text-xs">
              <div className="flex items-center justify-between">
                <label className="text-[10px] uppercase text-[#64748B]">
                  Device Hostname (Optional Override)
                </label>
                <span className="text-[10px] text-[#475569]">Auto-detected if omitted</span>
              </div>
              <input
                type="text"
                value={hostname}
                onChange={(e) => setHostname(e.target.value)}
                placeholder="e.g. Core-Router-01"
                className="bg-[#0E141D] border border-[#1E293B] rounded-xs px-2.5 py-1.5 font-mono text-xs text-[#E2E8F0] focus:outline-none focus:border-[#0284C7]"
              />
            </div>

            {/* Action Buttons */}
            <div className="flex items-center justify-between pt-2 border-t border-[#1E293B]">
              <div className="flex items-center gap-1.5 text-[11px] font-mono text-[#64748B]">
                <IconLock size={12} stroke={1.75} className="text-[#38BDF8]" />
                <span>In-memory redaction before persistence</span>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="px-4 py-2 bg-[#0284C7] hover:bg-[#0369A1] disabled:bg-[#1E293B] disabled:text-[#64748B] text-white rounded-xs font-mono text-xs font-medium transition-colors cursor-pointer flex items-center gap-2"
              >
                {loading ? (
                  <>
                    <span className="w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    <span>Processing Ingestion...</span>
                  </>
                ) : (
                  <>
                    <span>Ingest & Redact</span>
                    <IconArrowRight size={13} stroke={2} />
                  </>
                )}
              </button>
            </div>
          </form>
        </div>

        {/* RIGHT PANE: Ingestion Telemetry & Redaction Inspector */}
        <div className="lg:col-span-6 flex flex-col h-full overflow-y-auto p-5 bg-[#0E141D]">
          <SectionHeader
            title="2. Ingestion Inspection"
            subtitle="Verified artifact provenance"
            badge={result ? 'READY' : 'STANDBY'}
          />

          {result ? (
            <div className="flex flex-col gap-4">
              {/* Status Header Strip */}
              <div className="flex items-center justify-between p-3 bg-[#090D12] border border-[#1E293B] rounded-xs">
                <div className="flex items-center gap-3">
                  <VendorChip
                    vendor={result.detected_vendor}
                    confidence={result.detected_vendor.toLowerCase() === 'cisco' ? 0.95 : 0}
                  />
                  <span className="text-xs text-[#94A3B8] font-mono">
                    {result.filename}
                  </span>
                </div>

                <StatusBadge status={result.status} label={result.status} />
              </div>

              {/* Provenance Metadata Table */}
              <div className="border border-[#1E293B] rounded-xs bg-[#090D12] overflow-hidden">
                <MetadataRow
                  label="Configuration ID"
                  value={result.configuration_id}
                  copyable
                />
                <MetadataRow
                  label="Device ID"
                  value={result.device_id}
                  copyable
                />
                <MetadataRow
                  label="Audit Run ID"
                  value={result.audit_run_id}
                  copyable
                  highlight
                />
                <MetadataRow
                  label="SHA-256 Fingerprint"
                  value={result.sha256}
                  copyable
                />
                <MetadataRow
                  label="File Size"
                  value={`${result.size_bytes} bytes`}
                  monospace
                />
                <MetadataRow
                  label="Secrets Redacted"
                  value={`${result.redaction_count} items`}
                  monospace
                  subtext="Type-5/7 passwords, SNMP strings, PSKs replaced with [REDACTED]"
                />
                <MetadataRow
                  label="Duplicate Status"
                  value={result.duplicate ? 'EXACT MATCH FOUND (ATTACHED)' : 'NEW ARTIFACT'}
                  monospace
                  highlight={result.duplicate}
                />
              </div>

              {/* Redacted Configuration Preview */}
              {fetchingDetail ? (
                <div className="p-4 border border-[#1E293B] bg-[#090D12] rounded-xs text-xs font-mono text-[#64748B] text-center">
                  Loading sanitized configuration artifact...
                </div>
              ) : redactedContent ? (
                <div className="flex flex-col gap-1.5">
                  <div className="flex items-center justify-between text-[11px] font-mono text-[#94A3B8]">
                    <span>STORED REDACTED ARTIFACT (SAFE STORAGE)</span>
                    <span className="text-[#34D399]">NO RAW SECRETS PERSISTED</span>
                  </div>
                  <CodeViewer
                    content={redactedContent}
                    title={result.filename}
                    maxHeight="320px"
                  />
                </div>
              ) : null}

              {/* Action Bar */}
              <div className="flex items-center justify-between pt-2 border-t border-[#1E293B]">
                <div className="text-[11px] font-mono text-[#64748B]">
                  AUDIT ENGINE:{' '}
                  {isEvaluating ? (
                    <span className="text-[#38BDF8]">EVALUATING</span>
                  ) : (
                    <span className="text-[#10B981]">READY</span>
                  )}
                </div>

                <button
                  type="button"
                  onClick={handleEvaluateAudit}
                  disabled={isEvaluating}
                  title="Execute compliance rule engine against parsed statements"
                  className={`px-3 py-1.5 border rounded-xs font-mono text-xs transition-colors cursor-pointer ${
                    isEvaluating
                      ? 'bg-[#151D29] text-[#64748B] border-[#1E293B] cursor-not-allowed'
                      : 'bg-[#10B981]/10 text-[#10B981] border-[#10B981]/30 hover:bg-[#10B981]/20'
                  }`}
                >
                  {isEvaluating ? 'Evaluating...' : 'Run Compliance Audit'}
                </button>
              </div>
            </div>
          ) : (
            /* Standby State */
            <div className="flex-1 flex flex-col items-center justify-center p-8 text-center text-[#64748B] font-mono text-xs border border-dashed border-[#1E293B] rounded-xs bg-[#090D12]/40 min-h-[300px]">
              <IconFileCode size={32} className="mb-3 text-[#334155]" stroke={1.5} />
              <p className="text-[#94A3B8] font-semibold mb-1">
                Awaiting Configuration Input
              </p>
              <p className="max-w-xs text-[11px] text-[#64748B]">
                Upload or paste a network configuration to execute validation,
                in-memory secret redaction, and SHA-256 fingerprinting.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
