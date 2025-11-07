import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { listTasks } from '../api/crm'
import Skeleton from '../components/ui/skeleton'
import Alert from '../components/ui/alert'
import EmptyState from '../components/ui/empty-state'
import { useNavigate } from 'react-router-dom'

function getTaskLink(t: any): string | undefined {
  return t?.url || t?.link || t?.web_url || undefined
}

export default function CRMTasks() {
  const [params, setParams] = useSearchParams()
  const externalId = params.get('project') || ''
  const navigate = useNavigate()

  const query = useQuery({ queryKey: ['crm', 'tasks', externalId], queryFn: () => listTasks(externalId), enabled: !!externalId })

  const [showSkeleton, setShowSkeleton] = useState(false)
  useEffect(() => {
    if (query.isLoading) {
      setShowSkeleton(true)
      const t = setTimeout(() => setShowSkeleton(false), 200)
      return () => clearTimeout(t)
    } else {
      setShowSkeleton(false)
    }
  }, [query.isLoading])

  const items = useMemo(() => query.data?.items ?? [], [query.data])

  return (
    <div className="p-6">
      <h1 className="text-xl font-semibold mb-2">CRM · Tareas</h1>
      <p className="text-sm text-muted-foreground mb-4">Proyecto externo: {externalId || '—'}</p>

      <div className="grid md:grid-cols-3 gap-3 mb-4">
        <div>
          <label htmlFor="externalId" className="text-sm">project (external_id)</label>
          <input
            id="externalId"
            className="border rounded p-2 w-full"
            placeholder="external_id"
            value={externalId}
            onChange={(e) => setParams({ project: e.target.value })}
            aria-label="project external_id"
          />
        </div>
      </div>

      {!externalId ? (
        <Alert variant="info">Introduce un external_id para listar tareas.</Alert>
      ) : query.error ? (
        <Alert variant="destructive">Error cargando tareas.</Alert>
      ) : showSkeleton ? (
        <Skeleton className="h-24 w-full" />
      ) : items.length === 0 ? (
        <EmptyState
          title="No hay tareas para este proyecto"
          subtitle="Verifica el external_id o consulta el detalle del proyecto."
          ctaLabel="Ver proyecto"
          onCta={() => navigate(`/crm/project/${externalId}`)}
          icon="📋"
        />
      ) : (
        <ul className="space-y-2">
          {items.map((t: any, i: number) => {
            const link = getTaskLink(t)
            return (
              <li key={i} className="p-3 border rounded">
                <div className="flex items-start justify-between gap-3">
                  <div className="truncate">
                    <p className="font-medium truncate">{t.title || t.name || `Tarea ${i + 1}`}</p>
                    <p className="text-sm text-gray-600 truncate">Estado: {t.status || t.state || '—'}</p>
                    <p className="text-sm text-gray-600 truncate">Asignado a: {t.assignee || t.owner || t.person || '—'}</p>
                  </div>
                  <div className="flex gap-2 shrink-0">
                    {link && (
                      <>
                        <button
                          className="px-3 py-2 rounded border hover:bg-gray-50"
                          onClick={() => navigator.clipboard.writeText(link)}
                          aria-label="Copiar enlace"
                        >
                          Copiar enlace
                        </button>
                        <a
                          className="px-3 py-2 rounded border hover:bg-gray-50"
                          href={link}
                          target="_blank"
                          rel="noreferrer"
                          aria-label="Abrir origen"
                        >
                          Abrir origen
                        </a>
                      </>
                    )}
                  </div>
                </div>
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}