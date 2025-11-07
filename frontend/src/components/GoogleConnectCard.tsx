import { useQuery } from '@tanstack/react-query'
import { googleStatus, googleConnect } from '../api/integrations'
import { queryClient } from '../lib/queryClient'

export default function GoogleConnectCard() {
  const { data, isLoading, error } = useQuery({ queryKey: ['google-status'], queryFn: googleStatus })

  const handleConnect = async () => {
    const { redirect_url } = await googleConnect()
    // Redirigir en misma ventana para mantener contexto de cookies
    window.location.href = redirect_url
  }

  return (
    <div className="bg-white rounded shadow p-4" aria-label="Conectar Google">
      <h2 className="text-lg font-semibold mb-2">Google</h2>
      {isLoading && <div className="text-gray-600">Cargando estado…</div>}
      {error && <div className="text-red-600" role="alert">Error al cargar estado</div>}
      {data && (
        <div>
          <p className="mb-2">Estado: {data.linked ? 'Conectado' : 'No conectado'}</p>
          <p className="mb-2">Scopes: {data.scopes?.join(', ') || '—'}</p>
          <p className="mb-2">Refresh token: {data.has_refresh_token ? 'Sí' : 'No'}</p>
          {!data.linked && (
            <button className="bg-blue-600 text-white px-3 py-2 rounded hover:bg-blue-700" onClick={handleConnect} aria-label="Conectar Google">
              Conectar
            </button>
          )}
          <button
            className="ml-2 px-3 py-2 rounded border hover:bg-gray-50"
            onClick={() => {
              queryClient.invalidateQueries({ queryKey: ['google-status'] })
              queryClient.invalidateQueries({ queryKey: ['signals'] })
            }}
            aria-label="Refrescar estado"
          >Refrescar estado</button>
        </div>
      )}
    </div>
  )
}