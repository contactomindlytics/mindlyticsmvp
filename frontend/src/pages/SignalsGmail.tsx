import { useEffect, useRef, useState } from 'react'
import { useInfiniteQuery, useQuery } from '@tanstack/react-query'
import { gmailThreadsRecent } from '../api/signals'
import { googleStatus } from '../api/integrations'
import GoogleConnectCard from '../components/GoogleConnectCard'
import Alert from '../components/ui/alert'
import Navbar from '../components/Navbar'
import { useAuthStore } from '../store/auth'

function getLink(item: any): string | undefined {
  return item?.url || item?.link || item?.web_url || item?.webViewLink || item?.htmlLink || undefined
}

function isUnread(item: any): boolean {
  return (
    item?.unread === true ||
    item?.isUnread === true ||
    item?.metadata?.unread === true ||
    (Array.isArray(item?.labels) && item.labels.includes('UNREAD')) ||
    (Array.isArray(item?.labelIds) && item.labelIds.includes('UNREAD'))
  )
}

export default function SignalsGmailPage() {
  const [pageSize, setPageSize] = useState(10)
  const [showSkeleton, setShowSkeleton] = useState(false)
  const sentinelRef = useRef<HTMLDivElement | null>(null)
  const token = useAuthStore((s) => s.token)

  const google = useQuery({ queryKey: ['integrations', 'google'], queryFn: googleStatus, enabled: !!token })
  const query = useInfiniteQuery({
    queryKey: ['signals', 'gmail', { pageSize }],
    initialPageParam: 1,
    queryFn: ({ pageParam }: { pageParam: number }) => gmailThreadsRecent(pageParam ?? 1, pageSize),
    getNextPageParam: (lastPage: { items: any[]; next_page?: number; prev_page?: number }) => lastPage?.next_page ?? undefined,
    enabled: !!token && !!google.data?.linked,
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
        <h1 className="text-xl font-semibold">Señales — Gmail</h1>
        {google.error && <Alert variant="destructive">Error cargando integración Google</Alert>}
        {!google.data?.linked && (
          <div>
            <Alert variant="info">Cuenta de Google no vinculada</Alert>
            <div className="mt-2"><GoogleConnectCard /></div>
          </div>
        )}
        {showSkeleton && <div className="h-24 w-full bg-gray-100 animate-pulse rounded" />}
        {query.error && google.data?.linked && <Alert variant="destructive">Error cargando threads</Alert>}
        {google.data?.linked && !showSkeleton && (
          <div>
            <div className="flex items-center gap-2 mb-2">
              <label className="text-sm" htmlFor="pageSize">Por página</label>
              <input id="pageSize" className="border rounded p-1 w-20 focus:outline-none focus:ring-2 focus:ring-blue-500" type="number" value={pageSize} onChange={(e) => setPageSize(Number(e.target.value) || 10)} aria-label="Tamaño de página" />
            </div>
            <ul className="space-y-2">
              {items.map((item: any, i: number) => {
                const url = getLink(item)
                const unread = isUnread(item)
                return (
                  <li key={i} className="border rounded p-3 bg-white flex items-center justify-between">
                    <div>
                      <p className="font-medium flex items-center gap-2">
                        <span>{item.subject || item.snippet || 'Thread'}</span>
                        {unread && <span className="inline-block text-xs px-2 py-0.5 rounded bg-yellow-100 text-yellow-700" aria-label="No leído">No leído</span>}
                      </p>
                      <p className="text-sm text-gray-600">{item.date || item.updated || ''}</p>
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
              {query.isFetchingNextPage && <span className="text-sm text-gray-500">Cargando siguientes hilos…</span>}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}