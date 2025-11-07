import React from 'react'

type Props = {
  className?: string
}

export function Skeleton({ className = '' }: Props) {
  return <div className={`animate-pulse bg-gray-200 rounded ${className}`} aria-hidden="true" />
}

export default Skeleton