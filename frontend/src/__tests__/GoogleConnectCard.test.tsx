import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import GoogleConnectCard from '../components/GoogleConnectCard'

vi.mock('../api/integrations', () => ({
  googleStatus: vi.fn(async () => ({ linked: false, scopes: [], has_refresh_token: false })),
  googleConnect: vi.fn(async () => ({ redirect_url: 'https://example.com/oauth' })),
}))

describe('GoogleConnectCard', () => {
  it('muestra botón Conectar cuando no está vinculado', async () => {
    const qc = new QueryClient()
    render(
      <QueryClientProvider client={qc}>
        <GoogleConnectCard />
      </QueryClientProvider>
    )

    // Espera a que cargue el estado
    const button = await screen.findByRole('button', { name: /Conectar/i })
    expect(button).toBeInTheDocument()
  })
})