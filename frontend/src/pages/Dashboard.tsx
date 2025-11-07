import GoogleConnectCard from '../components/GoogleConnectCard'
import { useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { queryClient } from '../lib/queryClient'
import { getBudgets, getCosts } from '../api/ai'
import { googleStatus } from '../api/integrations'
import { calendarToday, gmailThreadsRecent } from '../api/signals'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/auth'

export default function Dashboard() {
  const navigate = useNavigate()
  const token = useAuthStore((s) => s.token)

  useEffect(() => {
    // Prefetch presupuestos y métricas para carga más fluida
    queryClient.prefetchQuery({ queryKey: ['budgets'], queryFn: getBudgets })
    queryClient.prefetchQuery({ queryKey: ['metrics', 'user', 'day'], queryFn: () => getCosts('user', 'day') })
    queryClient.prefetchQuery({ queryKey: ['metrics', 'company', 'month'], queryFn: () => getCosts('company', 'month') })

    // Prefetch estado de Google y luego señales si está conectado
    ;(async () => {
      try {
        const status = await queryClient.fetchQuery({ queryKey: ['integrations', 'google'], queryFn: googleStatus })
        if (status?.linked) {
          queryClient.prefetchQuery({ queryKey: ['calendar', 1], queryFn: () => calendarToday(1, 10) })
          queryClient.prefetchQuery({ queryKey: ['gmail', 1], queryFn: () => gmailThreadsRecent(1, 10) })
        }
      } catch (_) {
        // silencio: prefetch best-effort
      }
    })()
  }, [])

  // Datos para resumen mínimal
  const google = useQuery({ queryKey: ['integrations', 'google'], queryFn: googleStatus, enabled: !!token, retry: false })
  const budgets = useQuery({ queryKey: ['budgets'], queryFn: getBudgets, enabled: !!token, retry: false })
  const userCosts = useQuery({ queryKey: ['metrics', 'user', 'day'], queryFn: () => getCosts('user', 'day'), enabled: !!token, retry: false })
  const companyCosts = useQuery({ queryKey: ['metrics', 'company', 'month'], queryFn: () => getCosts('company', 'month'), enabled: !!token, retry: false })
  const calQuery = useQuery({ queryKey: ['calendar', 1], queryFn: () => calendarToday(1, 10), enabled: !!token && !!google.data?.linked, retry: false })
  const gmailQuery = useQuery({ queryKey: ['gmail', 1], queryFn: () => gmailThreadsRecent(1, 10), enabled: !!token && !!google.data?.linked, retry: false })
  return (
    <div className="space-y-6">
      {/* Resumen de hoy minimalista */}
      <section className="relative overflow-hidden rounded-2xl border border-white/15 bg-gradient-to-br from-[#001F3F] via-[#1E488F] to-[#00804C] p-6 text-[#F6F7ED]">
        <div className="absolute -top-6 -left-6 h-16 w-16 rounded-full bg-[#DBE64C] opacity-90" aria-hidden="true" />
        <h2 className="text-2xl font-semibold">Resumen de hoy</h2>
        <p className="mt-1 text-sm text-[#F6F7ED]/80">Lo esencial para comenzar: cuenta, presupuesto y actividad.</p>
        <div className="mt-4 flex flex-wrap gap-2">
          <button
            className="inline-flex items-center rounded-lg bg-[#DBE64C] px-3 py-2 text-sm font-medium text-[#001F3F] shadow hover:bg-[#cfe043] focus-visible:ring-2"
            onClick={() => navigate('/chat')}
            aria-label="Abrir Chat"
          >
            Abrir Chat
          </button>
          <button
            className="inline-flex items-center rounded-lg bg-white/10 px-3 py-2 text-sm text-[#F6F7ED] hover:bg-white/20 focus-visible:ring-2"
            onClick={() => navigate('/signals/gmail')}
            aria-label="Ir a Gmail"
          >
            Gmail
          </button>
          <button
            className="inline-flex items-center rounded-lg bg-white/10 px-3 py-2 text-sm text-[#F6F7ED] hover:bg-white/20 focus-visible:ring-2"
            onClick={() => navigate('/signals/calendar')}
            aria-label="Ir a Calendar"
          >
            Calendar
          </button>
        </div>
      </section>

      {/* Tarjetas condensadas: Cuenta, Presupuesto, Actividad */}
      <section className="grid md:grid-cols-3 gap-4">
        {/* Cuenta */}
        <div className="rounded-xl border bg-white p-4 shadow">
          <h3 className="font-medium">Cuenta</h3>
          {google.isLoading && <p className="text-sm text-gray-600">Cargando estado…</p>}
          {google.error && <p className="text-sm text-red-600">Error consultando estado</p>}
          {google.data?.linked ? (
            <div className="mt-1 text-sm">
              <p>
                <span className="inline-block mr-2 h-2 w-2 rounded-full bg-green-600 align-middle" aria-hidden="true" />
                Google conectado
              </p>
              <p className="text-gray-600 mt-1">Tienes acceso a Gmail y Calendar</p>
            </div>
          ) : (
            <div className="mt-2">
              <GoogleConnectCard />
            </div>
          )}
        </div>

        {/* Presupuesto */}
        <div className="rounded-xl border bg-white p-4 shadow">
          <h3 className="font-medium">Presupuesto</h3>
          {(budgets.isLoading || userCosts.isLoading || companyCosts.isLoading) && (
            <p className="text-sm text-gray-600">Cargando presupuesto…</p>
          )}
          {(budgets.error || userCosts.error || companyCosts.error) && (
            <p className="text-sm text-red-600">No se pudo cargar presupuesto</p>
          )}
          {budgets.data && (
            <div className="mt-2 text-sm">
              <p>
                Usuario hoy gastado: <span className="font-mono">{userCosts.data?.spent_clp ?? 0}</span> CLP
              </p>
              <p>
                Empresa mes restante: <span className="font-mono">{budgets.data.company_month?.remaining_clp ?? 0}</span> CLP
              </p>
              <div className="h-2 my-2 bg-gray-200 rounded" aria-label="Progreso presupuesto empresa/mes">
                <div
                  className="h-2 bg-indigo-600 rounded"
                  style={{ width: `${Math.min(100, ((budgets.data.company_month?.spent_clp ?? 0) / Math.max(1, budgets.data.company_month?.limit_clp ?? 1)) * 100)}%` }}
                />
              </div>
            </div>
          )}
        </div>

        {/* Actividad hoy */}
        <div className="rounded-xl border bg-white p-4 shadow">
          <h3 className="font-medium">Actividad</h3>
          {google.data?.linked ? (
            <div className="mt-2 text-sm">
              <p>Eventos hoy: <span className="font-mono">{(calQuery.data?.items || []).length}</span></p>
              <p>Hilos Gmail recientes: <span className="font-mono">{(gmailQuery.data?.items || []).length}</span></p>
              <div className="mt-2 flex gap-2">
                <button className="px-2 py-1 rounded border text-xs hover:bg-gray-50" onClick={() => navigate('/signals/calendar')}>Ver calendario</button>
                <button className="px-2 py-1 rounded border text-xs hover:bg-gray-50" onClick={() => navigate('/signals/gmail')}>Ver Gmail</button>
              </div>
            </div>
          ) : (
            <p className="text-sm text-gray-600">Conecta tu cuenta para ver actividad</p>
          )}
        </div>
      </section>
    </div>
  )
}