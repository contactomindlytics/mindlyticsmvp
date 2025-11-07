import { useEffect, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getMe } from '../api/auth'
import { googleStatus, googleConnect } from '../api/integrations'
import { getBudgets, getCosts } from '../api/ai'
import Skeleton from '../components/ui/skeleton'
import Alert from '../components/ui/alert'
import { useAuthStore } from '../store/auth'

export default function Settings() {
  const token = useAuthStore((s) => s.token)
  const me = useQuery({ queryKey: ['me'], queryFn: getMe })
  const integrations = useQuery({ queryKey: ['integrations', 'google'], queryFn: googleStatus })
  const budgets = useQuery({ queryKey: ['budgets'], queryFn: getBudgets })
  const costsUserDay = useQuery({ queryKey: ['costs', 'user', 'day'], queryFn: () => getCosts('user', 'day') })
  const costsCompanyMonth = useQuery({ queryKey: ['costs', 'company', 'month'], queryFn: () => getCosts('company', 'month') })

  const [showSkeleton, setShowSkeleton] = useState(false)
  const anyLoading = me.isLoading || integrations.isLoading || budgets.isLoading || costsUserDay.isLoading || costsCompanyMonth.isLoading
  useEffect(() => {
    if (anyLoading) {
      setShowSkeleton(true)
      const t = setTimeout(() => setShowSkeleton(false), 200)
      return () => clearTimeout(t)
    } else {
      setShowSkeleton(false)
    }
  }, [anyLoading])

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-xl font-semibold">Settings / Cuenta</h1>

      {showSkeleton && <Skeleton className="h-24 w-full" />}

      {/* Perfil */}
      <section aria-labelledby="perfil-title" className="space-y-2">
        <h2 id="perfil-title" className="text-lg font-medium">Perfil</h2>
        {me.error ? (
          <Alert variant="destructive">Error cargando perfil</Alert>
        ) : (
          <div className="border rounded p-4 bg-white">
            <p className="text-sm text-gray-600">Nombre</p>
            <p className="font-medium">{me.data?.name ?? '—'}</p>
            <div className="mt-2 grid grid-cols-2 gap-3">
              <div>
                <p className="text-sm text-gray-600">Empresa</p>
                <p>{me.data?.company_name ?? '—'}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">ID Empresa</p>
                <p>{me.data?.company_id ?? '—'}</p>
              </div>
            </div>
          </div>
        )}
      </section>

      {/* Integraciones */}
      <section aria-labelledby="integrations-title" className="space-y-2">
        <h2 id="integrations-title" className="text-lg font-medium">Integraciones</h2>
        {integrations.error ? (
          <Alert variant="destructive">Error cargando estado de Google</Alert>
        ) : (
          <div className="border rounded p-4 bg-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Google</p>
                <p className="font-medium">{integrations.data?.linked ? 'Vinculado' : 'No vinculado'}</p>
                <p className="text-xs text-gray-600">Scopes: {(integrations.data?.scopes || []).join(', ') || '—'}</p>
              </div>
              <button
                className="px-3 py-2 rounded border hover:bg-gray-50"
                onClick={async () => {
                  try {
                    const { redirect_url } = await googleConnect()
                    window.location.href = redirect_url
                  } catch (e) {
                    // simple inline error
                    alert('No se pudo iniciar la vinculación')
                  }
                }}
                aria-label="Volver a vincular"
              >
                Volver a vincular
              </button>
            </div>
          </div>
        )}
      </section>

      {/* Límites y costos */}
      <section aria-labelledby="limits-title" className="space-y-2">
        <h2 id="limits-title" className="text-lg font-medium">Límites / Costos</h2>
        {(budgets.error || costsUserDay.error || costsCompanyMonth.error) && (
          <Alert variant="destructive">Error cargando límites o costos</Alert>
        )}
        <div className="grid md:grid-cols-2 gap-4">
          <div className="border rounded p-4 bg-white">
            <p className="text-sm text-gray-600">Presupuesto usuario (día)</p>
            <p className="font-medium">Gastado: {budgets.data?.user_day.spent_clp ?? '—'} CLP</p>
            <p className="text-sm">Restante: {budgets.data?.user_day.remaining_clp ?? '—'} CLP</p>
            <p className="text-sm">Sobre límite: {budgets.data?.user_day.over_limit ? 'Sí' : 'No'}</p>
          </div>
          <div className="border rounded p-4 bg-white">
            <p className="text-sm text-gray-600">Presupuesto empresa (mes)</p>
            <p className="font-medium">Gastado: {budgets.data?.company_month.spent_clp ?? '—'} CLP</p>
            <p className="text-sm">Restante: {budgets.data?.company_month.remaining_clp ?? '—'} CLP</p>
            <p className="text-sm">Sobre límite: {budgets.data?.company_month.over_limit ? 'Sí' : 'No'}</p>
          </div>
          <div className="border rounded p-4 bg-white">
            <p className="text-sm text-gray-600">Costos IA (usuario día)</p>
            <p className="font-medium">{costsUserDay.data?.spent_clp ?? '—'} CLP</p>
          </div>
          <div className="border rounded p-4 bg-white">
            <p className="text-sm text-gray-600">Costos IA (empresa mes)</p>
            <p className="font-medium">{costsCompanyMonth.data?.spent_clp ?? '—'} CLP</p>
          </div>
        </div>
      </section>

      {/* Solo desarrollo */}
      <section aria-labelledby="dev-title" className="space-y-2">
        <h2 id="dev-title" className="text-lg font-medium">Solo desarrollo</h2>
        <details className="border rounded bg-white">
          <summary className="px-4 py-2 cursor-pointer select-none">Ver opciones</summary>
          <div className="p-4">
            <p className="text-sm text-gray-600">Token actual:</p>
            <code className="block text-xs break-all bg-gray-50 p-2 rounded">{token ?? '—'}</code>
            <button
              className="mt-2 px-3 py-2 rounded border hover:bg-gray-50"
              onClick={() => token && navigator.clipboard.writeText(token)}
              aria-label="Copiar token"
            >
              Copiar token
            </button>
          </div>
        </details>
      </section>
    </div>
  )
}