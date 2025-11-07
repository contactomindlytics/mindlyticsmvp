import { useQuery } from '@tanstack/react-query'
import { getCosts } from '../api/ai'
import Alert from './ui/alert'
import Skeleton from './ui/skeleton'

export default function MetricsCard() {
  const userDay = useQuery({ queryKey: ['metrics', 'user', 'day'], queryFn: () => getCosts('user', 'day') })
  const companyMonth = useQuery({ queryKey: ['metrics', 'company', 'month'], queryFn: () => getCosts('company', 'month') })

  const isLoading = userDay.isLoading || companyMonth.isLoading
  const hasError = !!userDay.error || !!companyMonth.error

  return (
    <div className="bg-white rounded shadow p-4" aria-label="Métricas IA (costos)">
      <h2 className="text-lg font-semibold mb-2">Métricas IA</h2>
      {isLoading && (
        <div className="grid md:grid-cols-2 gap-4">
          <div className="space-y-2">
            <Skeleton className="h-4 w-1/3" />
            <Skeleton className="h-6 w-1/2" />
          </div>
          <div className="space-y-2">
            <Skeleton className="h-4 w-1/3" />
            <Skeleton className="h-6 w-1/2" />
          </div>
        </div>
      )}
      {hasError && <Alert variant="destructive">Error al cargar métricas</Alert>}
      {!isLoading && !hasError && (
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <p className="text-sm text-gray-600">Costos (usuario/día)</p>
            <p className="font-medium"><span className="font-mono">{userDay.data?.spent_clp ?? '—'}</span> CLP</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Costos (empresa/mes)</p>
            <p className="font-medium"><span className="font-mono">{companyMonth.data?.spent_clp ?? '—'}</span> CLP</p>
          </div>
        </div>
      )}
    </div>
  )
}