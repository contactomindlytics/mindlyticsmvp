import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getProject } from '../api/crm'
import Skeleton from '../components/ui/skeleton'
import Alert from '../components/ui/alert'

function getProjectLink(p: any): string | undefined {
  return p?.url || p?.link || p?.web_url || undefined
}

export default function CRMProject() {
  const { external_id = '' } = useParams()
  const query = useQuery({ queryKey: ['crm', 'project', external_id], queryFn: () => getProject(external_id), enabled: !!external_id })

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

  const project = query.data
  const link = getProjectLink(project)

  return (
    <div className="p-6">
      <h1 className="text-xl font-semibold mb-2">CRM · Proyecto</h1>
      <p className="text-sm text-muted-foreground mb-4">Contexto de proyecto externo: {external_id}</p>

      {query.error && <Alert variant="destructive">Error cargando proyecto</Alert>}
      {showSkeleton && <Skeleton className="h-24 w-full" />}
      {!showSkeleton && !query.error && (
        <div className="bg-white rounded shadow p-4">
          {project ? (
            <div>
              <p className="text-sm text-gray-600 mb-2">Datos del proyecto</p>
              <pre className="text-xs bg-gray-50 p-2 rounded overflow-auto max-h-64">{JSON.stringify(project, null, 2)}</pre>
              {link && (
                <div className="mt-3 flex gap-2">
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
                </div>
              )}
            </div>
          ) : (
            <Alert variant="info">No se encontró el proyecto.</Alert>
          )}
        </div>
      )}
    </div>
  )
}