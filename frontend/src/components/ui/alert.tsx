import React from 'react'

type Props = {
  variant?: 'default' | 'info' | 'destructive'
  children: React.ReactNode
}

export function Alert({ variant = 'default', children }: Props) {
  const styles =
    variant === 'destructive'
      ? 'border-red-300 text-red-700 bg-red-50'
      : variant === 'info'
      ? 'border-blue-300 text-blue-700 bg-blue-50'
      : 'border-gray-300 text-gray-800 bg-white'
  return (
    <div role="status" className={`border rounded p-3 ${styles}`} aria-live="polite">
      {children}
    </div>
  )
}

export default Alert