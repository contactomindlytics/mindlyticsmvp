import React from 'react'
import Navbar from '../components/Navbar'
import Sidebar from '../components/layout/Sidebar'
import { useUIStore } from '../store/ui'

type Props = { children: React.ReactNode }

export default function AppShell({ children }: Props) {
  const collapsed = useUIStore((s) => s.sidebarCollapsed)
  const setCollapsed = useUIStore((s) => s.setSidebarCollapsed)
  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      {/* Overlay + panel deslizante en móvil */}
      <div className="md:hidden">
        <div
          className={`${collapsed ? 'pointer-events-none opacity-0' : 'opacity-100'} fixed inset-0 bg-black/30 backdrop-blur-sm transition-opacity duration-200`}
          onClick={() => setCollapsed(true)}
          aria-hidden={collapsed}
        />
        <aside
          className={`fixed z-40 top-0 left-0 h-full w-72 bg-white border-r shadow-lg transition-transform duration-300 ${collapsed ? '-translate-x-full' : 'translate-x-0'}`}
          role="dialog"
          aria-modal="true"
          aria-label="Barra lateral"
        >
          <Sidebar />
        </aside>
      </div>

      {/* Layout de escritorio */}
      <div className="mx-auto max-w-7xl px-4 py-6 grid grid-cols-12 gap-6">
        <aside className={`${collapsed ? 'hidden' : 'hidden md:block md:col-span-3'}`} aria-label="Barra lateral" aria-expanded={!collapsed}>
          <Sidebar />
        </aside>
        <main className={collapsed ? 'col-span-12' : 'col-span-12 md:col-span-9'}>
          {children}
        </main>
      </div>
    </div>
  )
}