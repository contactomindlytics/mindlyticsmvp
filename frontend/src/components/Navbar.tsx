import { useQuery } from '@tanstack/react-query'
import { getMe } from '../api/auth'
import { useAuth } from '../hooks/useAuth'
import { useUIStore } from '../store/ui'
import CommandPalette from './CommandPalette'

export default function Navbar() {
  const { logout } = useAuth()
  const { data: me } = useQuery({ queryKey: ['me'], queryFn: getMe })
  const collapsed = useUIStore((s) => s.sidebarCollapsed)
  const setCollapsed = useUIStore((s) => s.setSidebarCollapsed)

  return (
    <header className="bg-white/95 backdrop-blur border-b">
      <div className="mx-auto max-w-7xl px-4 py-3 flex justify-between items-center">
        <div className="flex items-center gap-2">
          <button
            className="px-2 py-1 rounded border text-sm hover:bg-gray-50"
            onClick={() => setCollapsed(!collapsed)}
            aria-label={collapsed ? 'Abrir menú' : 'Cerrar menú'}
          >{collapsed ? 'Abrir menú' : 'Cerrar menú'}</button>
          <h1 className="text-lg font-semibold">MindLytics</h1>
          <span className="text-xs text-gray-500">Beta</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            className="px-2 py-1 rounded border text-sm hover:bg-gray-50"
            aria-label="Buscar (Cmd+K)"
            onClick={() => {
              // CommandPalette se abre con Cmd+K; este botón actúa como acceso rápido
              const evt = new KeyboardEvent('keydown', { key: 'k', metaKey: true })
              window.dispatchEvent(evt)
            }}
          >Buscar</button>
          <button className="px-2 py-1 rounded border text-sm text-red-600 hover:bg-gray-50" onClick={logout} aria-label="Cerrar sesión">Cerrar sesión</button>
        </div>
      </div>
      {/* Command Palette global */}
      <CommandPalette />
    </header>
  )
}