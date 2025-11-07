import { useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'

type Item = { label: string; path: string }

const ITEMS: Item[] = [
  { label: 'Dashboard', path: '/dashboard' },
  { label: 'Chat Pro', path: '/chat' },
  { label: 'Signals · Calendar', path: '/signals/calendar' },
  { label: 'Signals · Drive', path: '/signals/drive' },
  { label: 'Signals · Gmail', path: '/signals/gmail' },
  { label: 'CRM · Tareas', path: '/crm/tasks' },
  { label: 'Settings / Cuenta', path: '/settings' },
]

export default function CommandPalette() {
  const navigate = useNavigate()
  const location = useLocation()
  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [activeIndex, setActiveIndex] = useState(0)
  const inputRef = useRef<HTMLInputElement | null>(null)

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const isCmdK = (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'
      if (isCmdK) {
        e.preventDefault()
        setOpen(true)
      }
      if (open && e.key === 'Escape') {
        setOpen(false)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open])

  useEffect(() => {
    if (open) {
      setTimeout(() => inputRef.current?.focus(), 0)
    } else {
      setQuery('')
      setActiveIndex(0)
    }
  }, [open])

  useEffect(() => {
    // Close palette on route change
    setOpen(false)
  }, [location.pathname])

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return ITEMS
    return ITEMS.filter((i) => i.label.toLowerCase().includes(q) || i.path.toLowerCase().includes(q))
  }, [query])

  const onSelect = (item: Item) => {
    navigate(item.path)
  }

  const onKeyDown = (e: React.KeyboardEvent<HTMLDivElement>) => {
    if (!open) return
    if (e.key === 'ArrowDown') {
      e.preventDefault()
      setActiveIndex((i) => Math.min(i + 1, filtered.length - 1))
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      setActiveIndex((i) => Math.max(i - 1, 0))
    } else if (e.key === 'Enter') {
      e.preventDefault()
      const item = filtered[activeIndex]
      if (item) onSelect(item)
    }
  }

  if (!open) return null

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="cmdk-title"
      className="fixed inset-0 z-50"
      onKeyDown={onKeyDown}
    >
      <div className="absolute inset-0 bg-black/30" onClick={() => setOpen(false)} aria-hidden="true" />
      <div className="relative mx-auto mt-24 max-w-lg rounded bg-white shadow-lg border">
        <div className="p-3 border-b">
          <h2 id="cmdk-title" className="text-sm text-gray-700">Command Palette</h2>
          <input
            ref={inputRef}
            className="mt-2 w-full border rounded p-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Buscar… (Cmd+K para abrir/ESC para cerrar)"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            aria-label="Buscar comandos"
          />
        </div>
        <ul className="max-h-64 overflow-auto">
          {filtered.length === 0 ? (
            <li className="p-3 text-sm text-gray-600">No hay resultados</li>
          ) : filtered.map((item, idx) => (
            <li
              key={item.path}
              className={`p-3 text-sm cursor-pointer ${idx === activeIndex ? 'bg-gray-100' : ''}`}
              onMouseEnter={() => setActiveIndex(idx)}
              onClick={() => onSelect(item)}
              tabIndex={0}
              aria-label={`Ir a ${item.label}`}
            >
              <div className="flex justify-between">
                <span>{item.label}</span>
                <span className="text-xs text-gray-500">{item.path}</span>
              </div>
            </li>
          ))}
        </ul>
        <div className="p-2 border-t text-xs text-gray-600 flex justify-between">
          <span>Usa ↑ ↓ y Enter para navegar</span>
          <span>ESC para cerrar</span>
        </div>
      </div>
    </div>
  )
}