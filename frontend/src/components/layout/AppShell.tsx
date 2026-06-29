import { useState } from 'react'
import Sidebar from './Sidebar'
import TopBar from './TopBar'
import './AppShell.css'

interface AppShellProps {
  children: React.ReactNode
}

export default function AppShell({ children }: AppShellProps) {
  const [sidebarOpen, setSidebarOpen] = useState(true)

  return (
    <div className={`app-shell ${sidebarOpen ? '' : 'sidebar-collapsed'}`}>
      <Sidebar isOpen={sidebarOpen} onToggle={() => setSidebarOpen(!sidebarOpen)} />
      <div className="app-main">
        <TopBar onMenuToggle={() => setSidebarOpen(!sidebarOpen)} />
        <main className="app-content">
          {children}
        </main>
      </div>
    </div>
  )
}
