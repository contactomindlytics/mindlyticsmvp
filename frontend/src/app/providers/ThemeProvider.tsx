import React, { useEffect } from 'react'
import { useUIStore } from '../../store/ui'

type Props = { children: React.ReactNode }

export default function ThemeProvider({ children }: Props) {
  const theme = useUIStore((s) => s.theme)

  useEffect(() => {
    const root = document.documentElement
    if (theme === 'dark') {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }
  }, [theme])

  return <>{children}</>
}