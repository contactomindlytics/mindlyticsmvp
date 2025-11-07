import React from 'react'
import { NavLink } from 'react-router-dom'
import { useUIStore } from '../../store/ui'

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `block rounded px-3 py-2 text-sm ${isActive ? 'bg-blue-100 text-blue-700' : 'hover:bg-gray-100 text-gray-700'}`

export default function Sidebar() {
  const setCollapsed = useUIStore((s) => s.setSidebarCollapsed)
  return (
    <nav aria-label="Secciones" className="bg-white rounded-lg border p-3">
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium text-gray-900">Navegación</span>
        <button
          className="px-2 py-1 rounded border text-xs hover:bg-gray-50"
          onClick={() => setCollapsed(true)}
          aria-label="Cerrar barra lateral"
        >Cerrar</button>
      </div>
      <div className="mb-3">
        <p className="text-xs uppercase text-gray-500 mb-1">Principal</p>
        <NavLink to="/dashboard" className={linkClass}>Dashboard</NavLink>
        <NavLink to="/chat" className={linkClass}>Chat</NavLink>
      </div>
      <div className="mb-3">
        <p className="text-xs uppercase text-gray-500 mb-1">Signals</p>
        <NavLink to="/signals/calendar" className={linkClass}>Calendar</NavLink>
        <NavLink to="/signals/drive" className={linkClass}>Drive</NavLink>
        <NavLink to="/signals/gmail" className={linkClass}>Gmail</NavLink>
      </div>
      <div className="mb-3">
        <p className="text-xs uppercase text-gray-500 mb-1">CRM</p>
        <NavLink to="/crm/tasks" className={linkClass}>Tareas</NavLink>
        <NavLink to="/crm/project/123" className={linkClass}>Proyecto (demo)</NavLink>
      </div>
      <div>
        <p className="text-xs uppercase text-gray-500 mb-1">Cuenta</p>
        <NavLink to="/settings" className={linkClass}>Settings</NavLink>
      </div>
    </nav>
  )
}