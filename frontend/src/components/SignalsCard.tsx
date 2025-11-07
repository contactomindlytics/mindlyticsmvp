import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { calendarToday, driveRecent, gmailThreadsRecent } from '../api/signals'
import { googleStatus, googleConnect } from '../api/integrations'
import { useAuthStore } from '../store/auth'
import Skeleton from './ui/skeleton'
import EmptyState from './ui/empty-state'

export default function SignalsCard() {
  const [projectId, setProjectId] = useState('')
  const token = useAuthStore((s) => s.token)
  // Consultar estado de integración de Google primero
  const google = useQuery({
    queryKey: ['integrations', 'google'],
    queryFn: googleStatus,
    enabled: !!token,
    retry: false,
  })
  // Paginación local por panel
  const [calPage, setCalPage] = useState(1)
  const [gmailPage, setGmailPage] = useState(1)
  const [drivePage, setDrivePage] = useState(1)

  // Calendar depende de integración Google
  const calQuery = useQuery({
    queryKey: ['calendar', calPage],
    queryFn: () => calendarToday(calPage, 10),
    enabled: !!token && !!google.data?.linked,
    retry: false,
  })
  // Drive depende de projectId y de integración Google
  const driveQuery = useQuery({
    queryKey: ['drive', projectId, drivePage],
    queryFn: () => driveRecent(projectId || undefined, drivePage, 10),
    enabled: !!projectId && !!google.data?.linked,
    retry: false,
  })
  // Gmail depende de integración Google
  const gmailQuery = useQuery({
    queryKey: ['gmail', gmailPage],
    queryFn: () => gmailThreadsRecent(gmailPage, 10),
    enabled: !!token && !!google.data?.linked,
    retry: false,
  })

  return (
    <div className="bg-white rounded shadow p-4" aria-label="Señales rápidas">
      <h2 className="text-lg font-semibold mb-2">Signals rápidas</h2>
      <div className="grid md:grid-cols-3 gap-4">
        <section aria-label="Calendario hoy">
          <div className="flex items-baseline gap-2">
            <h3 className="font-medium">Calendario (hoy)</h3>
            <a href="/signals/calendar" className="text-xs text-blue-700 underline">Ver todo</a>
          </div>
          {!google.data?.linked && (
            <EmptyState
              title="Cuenta de Google no vinculada"
              subtitle="Conecta tu cuenta para ver eventos de hoy"
              ctaLabel="Vincular"
              onCta={async () => {
                try {
                  const { redirect_url } = await googleConnect()
                  window.location.href = redirect_url
                } catch (e) {
                  alert('No se pudo iniciar la vinculación')
                }
              }}
            />
          )}
          {calQuery.isLoading && (
            <div className="space-y-2 mt-2">
              <Skeleton className="h-4 w-3/4" />
              <Skeleton className="h-4 w-2/3" />
              <Skeleton className="h-4 w-1/2" />
            </div>
          )}
          {calQuery.error && <p className="text-red-600">Error</p>}
          {calQuery.data && (calQuery.data.items?.length ? (
            <>
              <ul className="list-disc pl-5">
                {calQuery.data.items.map((item, i) => (
                  <li key={i}>{item.summary || item.title || JSON.stringify(item)}</li>
                ))}
              </ul>
              <div className="flex justify-between mt-2">
                <button
                  className="px-2 py-1 rounded border text-sm hover:bg-gray-50"
                  disabled={!calQuery.data.prev_page}
                  onClick={() => setCalPage((p) => Math.max(1, p - 1))}
                >Anterior</button>
                <button
                  className="px-2 py-1 rounded border text-sm hover:bg-gray-50"
                  disabled={!calQuery.data.next_page}
                  onClick={() => setCalPage((p) => p + 1)}
                >Siguiente</button>
              </div>
            </>
          ) : (
            <EmptyState
              title="Sin eventos hoy"
              subtitle="No hay elementos para mostrar"
              ctaLabel="Ver todo"
              onCta={() => { window.location.href = '/signals/calendar' }}
            />
          ))}
        </section>

        <section aria-label="Drive recientes">
          <div className="flex items-baseline gap-2">
            <h3 className="font-medium">Drive recientes</h3>
            <a href="/signals/drive" className="text-xs text-blue-700 underline">Ver todo</a>
          </div>
          <label className="text-sm">Proyecto (opcional)</label>
          <input
            className="border rounded p-2 w-full mb-2"
            placeholder="project_id"
            value={projectId}
            onChange={(e) => setProjectId(e.target.value)}
            aria-label="project_id"
          />
          {!google.data?.linked && (
            <EmptyState
              title="Cuenta de Google no vinculada"
              subtitle="Conecta tu cuenta para ver archivos recientes"
              ctaLabel="Vincular"
              onCta={async () => {
                try {
                  const { redirect_url } = await googleConnect()
                  window.location.href = redirect_url
                } catch (e) {
                  alert('No se pudo iniciar la vinculación')
                }
              }}
            />
          )}
          {!projectId && (
            <EmptyState
              title="Falta project_id"
              subtitle="Introduce el ID de proyecto para ver resultados"
              ctaLabel="Ver todo"
              onCta={() => { window.location.href = '/signals/drive' }}
            />
          )}
          {projectId && driveQuery.isLoading && (
            <div className="space-y-2 mt-2">
              <Skeleton className="h-4 w-3/4" />
              <Skeleton className="h-4 w-2/3" />
              <Skeleton className="h-4 w-1/2" />
            </div>
          )}
          {projectId && driveQuery.error && <p className="text-red-600">Error</p>}
          {projectId && (
            <>
              {driveQuery.data && (driveQuery.data.items?.length ? (
                <>
                  <ul className="list-disc pl-5">
                    {driveQuery.data.items.map((item, i) => (
                      <li key={i}>{item.name || item.title || JSON.stringify(item)}</li>
                    ))}
                  </ul>
                  <div className="flex justify-between mt-2">
                    <button
                      className="px-2 py-1 rounded border text-sm hover:bg-gray-50"
                      disabled={!driveQuery.data.prev_page}
                      onClick={() => setDrivePage((p) => Math.max(1, p - 1))}
                    >Anterior</button>
                    <button
                      className="px-2 py-1 rounded border text-sm hover:bg-gray-50"
                      disabled={!driveQuery.data.next_page}
                      onClick={() => setDrivePage((p) => p + 1)}
                    >Siguiente</button>
                  </div>
                </>
              ) : (
                <EmptyState
                  title="Sin archivos recientes"
                  subtitle="No hay elementos para mostrar"
                  ctaLabel="Ver todo"
                  onCta={() => { window.location.href = '/signals/drive' }}
                />
              ))}
            </>
          )}
        </section>

        <section aria-label="Gmail threads recientes">
          <div className="flex items-baseline gap-2">
            <h3 className="font-medium">Gmail threads recientes</h3>
            <a href="/signals/gmail" className="text-xs text-blue-700 underline">Ver todo</a>
          </div>
          {!google.data?.linked && (
            <EmptyState
              title="Cuenta de Google no vinculada"
              subtitle="Conecta tu cuenta para ver hilos recientes"
              ctaLabel="Vincular"
              onCta={async () => {
                try {
                  const { redirect_url } = await googleConnect()
                  window.location.href = redirect_url
                } catch (e) {
                  alert('No se pudo iniciar la vinculación')
                }
              }}
            />
          )}
          {gmailQuery.isLoading && (
            <div className="space-y-2 mt-2">
              <Skeleton className="h-4 w-3/4" />
              <Skeleton className="h-4 w-2/3" />
              <Skeleton className="h-4 w-1/2" />
            </div>
          )}
          {gmailQuery.error && <p className="text-red-600">Error</p>}
          {gmailQuery.data && (gmailQuery.data.items?.length ? (
            <>
              <ul className="list-disc pl-5">
                {gmailQuery.data.items.map((item, i) => (
                  <li key={i}>{item.subject || item.snippet || JSON.stringify(item)}</li>
                ))}
              </ul>
              <div className="flex justify-between mt-2">
                <button
                  className="px-2 py-1 rounded border text-sm hover:bg-gray-50"
                  disabled={!gmailQuery.data.prev_page}
                  onClick={() => setGmailPage((p) => Math.max(1, p - 1))}
                >Anterior</button>
                <button
                  className="px-2 py-1 rounded border text-sm hover:bg-gray-50"
                  disabled={!gmailQuery.data.next_page}
                  onClick={() => setGmailPage((p) => p + 1)}
                >Siguiente</button>
              </div>
            </>
          ) : (
            <EmptyState
              title="Sin hilos recientes"
              subtitle="No hay elementos para mostrar"
              ctaLabel="Ver todo"
              onCta={() => { window.location.href = '/signals/gmail' }}
            />
          ))}
        </section>
      </div>
    </div>
  )
}