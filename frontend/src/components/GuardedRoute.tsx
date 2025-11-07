import { Navigate } from 'react-router-dom'
import { useAuthStore } from '../store/auth'

type Props = {
  element: JSX.Element
}

export default function GuardedRoute({ element }: Props) {
  const token = useAuthStore((s) => s.token)
  if (!token) return <Navigate to="/login" replace />
  return element
}