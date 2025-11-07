import { useQuery } from '@tanstack/react-query'
import { getBudgets, getCosts } from '../api/ai'
import Alert from './ui/alert'
import Skeleton from './ui/skeleton'

export default function BudgetsCard() {
  const { data: budgets, isLoading: bLoading, error: bError } = useQuery({ queryKey: ['budgets'], queryFn: getBudgets })
  const { data: userCosts } = useQuery({ queryKey: ['costs-user-day'], queryFn: () => getCosts('user', 'day') })
  const { data: companyCosts } = useQuery({ queryKey: ['costs-company-month'], queryFn: () => getCosts('company', 'month') })

  return (
    <div className="bg-white rounded shadow p-4" aria-label="Límites y métricas IA">
      <h2 className="text-lg font-semibold mb-2">Límites y métricas IA</h2>
      {budgets && (budgets.user_day.over_limit || budgets.company_month.over_limit) && (
        <Alert variant="info">Se superó el límite — Premium deshabilitado</Alert>
      )}
      {bLoading && (
        <div className="space-y-2 mt-2">
          <Skeleton className="h-4 w-2/3" />
          <Skeleton className="h-4 w-1/2" />
          <Skeleton className="h-2 w-full" />
          <Skeleton className="h-4 w-2/3" />
          <Skeleton className="h-4 w-1/2" />
          <Skeleton className="h-2 w-full" />
        </div>
      )}
      {bError && <div className="text-red-600" role="alert">Error al cargar presupuestos</div>}
      {budgets && (
        <div className="mb-4">
          <p>Presupuesto usuario/día: <span className="font-mono">{budgets.user_day.limit_clp}</span></p>
          <p>Gastado usuario/día: <span className="font-mono">{budgets.user_day.spent_clp}</span></p>
          <p>Restante usuario/día: <span className="font-mono">{budgets.user_day.remaining_clp}</span></p>
          <p className="text-sm text-gray-700">Sobre límite: <span className="font-mono">{budgets.user_day.over_limit ? 'sí' : 'no'}</span></p>
          <div className="h-2 my-2 bg-gray-200 rounded">
            <div
              className="h-2 bg-blue-600 rounded"
              style={{ width: `${Math.min(100, (budgets.user_day.spent_clp / Math.max(1, budgets.user_day.limit_clp)) * 100)}%` }}
              aria-label="Progreso presupuesto usuario/día"
            />
          </div>
          <p className="mt-2">Presupuesto empresa/mes: <span className="font-mono">{budgets.company_month.limit_clp}</span></p>
          <p>Gastado empresa/mes: <span className="font-mono">{budgets.company_month.spent_clp}</span></p>
          <p>Restante empresa/mes: <span className="font-mono">{budgets.company_month.remaining_clp}</span></p>
          <p className="text-sm text-gray-700">Sobre límite: <span className="font-mono">{budgets.company_month.over_limit ? 'sí' : 'no'}</span></p>
          <div className="h-2 my-2 bg-gray-200 rounded">
            <div
              className="h-2 bg-indigo-600 rounded"
              style={{ width: `${Math.min(100, (budgets.company_month.spent_clp / Math.max(1, budgets.company_month.limit_clp)) * 100)}%` }}
              aria-label="Progreso presupuesto empresa/mes"
            />
          </div>
        </div>
      )}
      <div className="grid md:grid-cols-2 gap-2">
        <div>
          <p className="font-medium">Costos por usuario (día)</p>
          <p>Gastado CLP: <span className="font-mono">{userCosts?.spent_clp ?? 0}</span></p>
        </div>
        <div>
          <p className="font-medium">Costos por empresa (mes)</p>
          <p>Gastado CLP: <span className="font-mono">{companyCosts?.spent_clp ?? 0}</span></p>
        </div>
      </div>
    </div>
  )
}