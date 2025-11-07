import React from 'react'

type Props = { children: React.ReactNode }
type State = { hasError: boolean }

export default class RouteErrorBoundary extends React.Component<Props, State> {
  constructor(props: Props) {
    super(props)
    this.state = { hasError: false }
  }

  static getDerivedStateFromError() {
    return { hasError: true }
  }

  componentDidCatch(error: any, errorInfo: any) {
    // eslint-disable-next-line no-console
    console.error('Route error boundary:', error, errorInfo)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="p-6">
          <div className="mx-auto max-w-2xl bg-white rounded shadow p-6" role="alert" aria-live="assertive">
            <h2 className="text-lg font-semibold mb-2">Algo salió mal</h2>
            <p className="text-sm text-gray-700 mb-3">La página encontró un error. Intenta recargar o vuelve al dashboard.</p>
            <div className="flex gap-2">
              <button className="px-3 py-2 border rounded" onClick={() => window.location.reload()} aria-label="Recargar">Recargar</button>
              <a className="px-3 py-2 border rounded" href="/dashboard" aria-label="Ir al Dashboard">Ir al Dashboard</a>
            </div>
          </div>
        </div>
      )
    }
    return this.props.children
  }
}