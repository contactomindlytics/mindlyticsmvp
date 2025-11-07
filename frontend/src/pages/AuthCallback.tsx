import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import Skeleton from '../components/ui/skeleton'
import { queryClient } from '../lib/queryClient'

export default function AuthCallback() {
  const [params] = useSearchParams()
  const { setToken, fetchMe } = useAuth()
  const navigate = useNavigate()
  const [status, setStatus] = useState<'loading' | 'error' | 'done'>('loading')

  useEffect(() => {
    const token = params.get('token')
    if (token) {
      ;(async () => {
        try {
          setToken(token)
          await fetchMe()
          // Invalidar estado de integraciones y señales tras auth
          queryClient.invalidateQueries({ queryKey: ['google-status'] })
          queryClient.invalidateQueries({ queryKey: ['signals'] })
          navigate('/dashboard', { replace: true })
          setStatus('done')
        } catch {
          setStatus('error')
        }
      })()
    } else {
      setStatus('error')
      setTimeout(() => navigate('/login', { replace: true }), 1200)
    }
  }, [params, setToken, fetchMe, navigate])

  return (
    <div className="min-h-screen flex items-center justify-center p-6">
      <div className="w-full max-w-md bg-white rounded shadow p-6">
        {status === 'loading' && (
          <div>
            <Skeleton className="h-6 w-40 mb-3" />
            <div className="text-gray-700">Procesando autenticación…</div>
          </div>
        )}
        {status === 'error' && (
          <div className="text-red-600" role="alert">Invalid OAuth state — reinicia login</div>
        )}
      </div>
    </div>
  )
}