import { useEffect, useRef, useState } from 'react'
import { useInfiniteQuery, useQuery } from '@tanstack/react-query'
import { driveRecent } from '../api/signals'
import { googleStatus } from '../api/integrations'
import GoogleConnectCard from '../components/GoogleConnectCard'
import Alert from '../components/ui/alert'
import Navbar from '../components/Navbar'
import { useNavigate } from 'react-router-dom'
import { queryClient } from '../lib/queryClient'
import { listTasks } from '../api/crm'
import { useAuthStore } from '../store/auth'

function getLink(item: any): string | undefined {
  return item?.url || item?.link || item?.web_url || item?.webViewLink || item?.htmlLink || undefined
}

export default function SignalsDrivePage() {
  const navigate = useNavigate()
  const [projectId, setProjectId] = useState('')
  const [pageSize, setPageSize] = useState(10)
  const [showSkeleton, setShowSkeleton] = useState(false)
  const sentinelRef = useRef<HTMLDivElement | null>(null)
  const token = useAuthStore((s) => s.token)

  const google = useQuery({ queryKey: ['integrations', 'google'], queryFn: googleStatus, enabled: !!token })
  const query = useInfiniteQuery({
    queryKey: ['signals', 'drive', { projectId: projectId || undefined, pageSize }],
    initialPageParam: 1,
    queryFn: ({ pageParam }: { pageParam: number }) => driveRecent(projectId || undefined, pageParam ?? 1, pageSize),
    getNextPageParam: (lastPage: { items: any[]; next_page?: number; prev_page?: number }) => lastPage?.next_page ?? undefined,
    enabled: !!token && !!google.data?.linked && !!projectId,
    retry: false,
  })

  const anyLoading = google.isLoading || query.isLoading
  useEffect(() => {
    if (anyLoading) {
      setShowSkeleton(true)
      const t = setTimeout(() => setShowSkeleton(false), 200)
      return () => clearTimeout(t)
    } else {
      setShowSkeleton(false)
    }
  }, [anyLoading])

  // Infinite scroll: fetch next page when reaching end
  useEffect(() => {
    const el = sentinelRef.current
    if (!el) return
    const obs = new IntersectionObserver((entries) => {
      if (entries.some((e) => e.isIntersecting)) {
        if (query.hasNextPage && !query.isFetchingNextPage) {
          query.fetchNextPage()
        }
      }
    })
    obs.observe(el)
    return () => obs.disconnect()
  }, [query.hasNextPage, query.isFetchingNextPage])

  const items = (query.data?.pages || []).flatMap((p: any) => p?.items || [])

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="mx-auto max-w-5xl p-4 space-y-4">
        <h1 className="text-xl font-semibold">Señales — Drive</h1>
        {google.error && <Alert variant="destructive">Error cargando integración Google</Alert>}
        {!google.data?.linked && (
          <div>
            <Alert variant="info">Cuenta de Google no vinculada</Alert>
            <div className="mt-2"><GoogleConnectCard /></div>
          </div>
        )}
        {showSkeleton && <div className="h-24 w-full bg-gray-100 animate-pulse rounded" />}
        {query.error && google.data?.linked && <Alert variant="destructive">Error cargando documentos</Alert>}
        {google.data?.linked && !showSkeleton && (
          <div>
            <div className="flex flex-wrap items-center gap-2 mb-2">
              <label className="text-sm" htmlFor="projectId">Proyecto</label>
              <input id="projectId" className="border rounded p-1 w-60 focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="project_id (opcional)" value={projectId} onChange={(e) => setProjectId(e.target.value)} aria-label="Project ID" />
              <label className="text-sm" htmlFor="pageSize">Por página</label>
              <input id="pageSize" className="border rounded p-1 w-20 focus:outline-none focus:ring-2 focus:ring-blue-500" type="number" value={pageSize} onChange={(e) => setPageSize(Number(e.target.value) || 10)} aria-label="Tamaño de página" />
              <button
                className="ml-auto px-2 py-1 rounded border text-sm hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-blue-500"
                disabled={!projectId}
                onClick={async () => {
                  const pid = projectId.trim()
                  if (!pid) return
                  await queryClient.prefetchQuery({ queryKey: ['crm', 'tasks', pid], queryFn: () => listTasks(pid) })
                  navigate(`/crm/tasks?project=${encodeURIComponent(pid)}`)
                }}
                aria-label="Ver tareas del proyecto"
              >Ver tareas del proyecto</button>
            </div>
            <ul className="space-y-2">
              {items.map((item: any, i: number) => {
                const url = getLink(item)
                return (
                  <li key={i} className="border rounded p-3 bg-white flex items-center justify-between">
                    <div>
                      <p className="font-medium">{item.name || item.title || 'Documento'}</p>
                      <p className="text-sm text-gray-600">{item.mimeType || item.type || ''}</p>
                    </div>
                    <div className="flex gap-2">
                      <button
                        className="px-2 py-1 rounded border text-sm hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-blue-500"
                        onClick={() => url && navigator.clipboard.writeText(url)}
                        disabled={!url}
                        aria-label="Copiar enlace"
                      >Copiar enlace</button>
                      <a
                        className="px-2 py-1 rounded border text-sm hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-blue-500"
                        href={url || '#'}
                        target="_blank"
                        rel="noreferrer"
                        aria-label="Abrir en Google"
                        onClick={(e) => !url && e.preventDefault()}
                      >Abrir en Google</a>
                    </div>
                  </li>
                )
              })}
            </ul>
            <div ref={sentinelRef} className="h-8" />
            <div className="mt-2 flex items-center gap-2">
              <button
                className="px-2 py-1 rounded border text-sm hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-blue-500"
                onClick={() => query.fetchNextPage()}
                disabled={!query.hasNextPage || query.isFetchingNextPage}
                aria-label="Ver más"
              >{query.isFetchingNextPage ? 'Cargando…' : (query.hasNextPage ? 'Ver más' : 'No hay más')}</button>
              {query.isFetchingNextPage && <span className="text-sm text-gray-500">Cargando siguientes documentos…</span>}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}