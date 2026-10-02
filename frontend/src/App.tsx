import React, { useState, useEffect } from 'react'
import { TopBar } from './components/navigation/TopBar'
import { Sidebar, NavView } from './components/navigation/Sidebar'
import { UploadScreen } from './components/UploadScreen'
import { ConfigurationsView } from './components/ConfigurationsView'
import { AuditComplianceView } from './components/AuditComplianceView'
import { LearningQueueView } from './components/LearningQueueView'
import { SystemMonitor } from './components/SystemMonitor'

export default function App() {
  const [currentView, setCurrentView] = useState<NavView>('upload')
  const [apiStatus, setApiStatus] = useState<'ok' | 'error' | 'loading'>('loading')
  const [version, setVersion] = useState<string>('0.2.0')
  const [isChecking, setIsChecking] = useState<boolean>(false)

  const checkHealth = async () => {
    setIsChecking(true)
    try {
      let res: Response
      try {
        res = await fetch('/health')
      } catch {
        res = await fetch('http://127.0.0.1:8000/health')
      }

      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`)
      }
      const data = await res.json()
      if (data.status === 'ok') {
        setApiStatus('ok')
        if (data.version) setVersion(data.version)
      } else {
        setApiStatus('error')
      }
    } catch {
      setApiStatus('error')
    } finally {
      setIsChecking(false)
    }
  }

  useEffect(() => {
    checkHealth()
  }, [])

  return (
    <div className="w-screen h-screen overflow-hidden flex flex-col bg-[#090D12] text-[#F1F5F9] font-sans">
      {/* Top Engineering Workstation Header */}
      <TopBar
        apiStatus={apiStatus}
        version={version}
        onRefreshHealth={checkHealth}
        isChecking={isChecking}
      />

      {/* Main Workstation Body: Left Sidebar + Center Workspace */}
      <div className="flex-1 flex overflow-hidden">
        {/* Navigation Rail */}
        <Sidebar currentView={currentView} onSelectView={setCurrentView} />

        {/* Dynamic Workspace Container */}
        <main className="flex-1 flex flex-col overflow-hidden bg-[#090D12]">
          {currentView === 'upload' && <UploadScreen onNavigateToAudits={() => setCurrentView('audits')} />}
          {currentView === 'configs' && (
            <ConfigurationsView
              onNavigateToUpload={() => setCurrentView('upload')}
              onNavigateToAudits={() => setCurrentView('audits')}
            />
          )}
          {currentView === 'audits' && (
            <AuditComplianceView onNavigateToUpload={() => setCurrentView('upload')} />
          )}
          {currentView === 'training' && <LearningQueueView />}
          {currentView === 'diagnostics' && <SystemMonitor />}
        </main>
      </div>
    </div>
  )
}

