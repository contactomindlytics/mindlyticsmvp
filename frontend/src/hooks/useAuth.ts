import { useCallback } from 'react'
import { useAuthStore } from '../store/auth'
import { getMe } from '../api/auth'
import { queryClient } from '../lib/queryClient'

export function useAuth() {
  const token = useAuthStore((s) => s.token)
  const setToken = useAuthStore((s) => s.setToken)
  const clear = useAuthStore((s) => s.clear)
  const setSession = useAuthStore((s) => s.setSession)
  const session = useAuthStore((s) => s.session)

  const getToken = useCallback(() => token, [token])

  const logout = useCallback(() => {
    clear()
  }, [clear])

  const fetchMe = useCallback(async () => {
    // Prefetch via QueryClient and then set session info
    const me = await queryClient.fetchQuery({ queryKey: ['me'], queryFn: getMe })
    // Map known fields; backend may return company_id/company_name
    setSession({
      user_id: (me as any).user_id,
      company_id: (me as any).company_id,
      role: (me as any).role,
      name: (me as any).name,
      company_name: (me as any).company_name,
    })
    return me
  }, [setSession])

  return { getToken, setToken, logout, fetchMe, session }
}