import React, { useEffect } from 'react'
import { rehydrateAuth } from '../../store/auth'

type Props = { children: React.ReactNode }

export default function AuthProvider({ children }: Props) {
  useEffect(() => {
    rehydrateAuth()
  }, [])

  return <>{children}</>
}