import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { MemoryRouter } from 'react-router-dom'
import ChatPro from '../pages/ChatPro'

vi.mock('../api/ai', () => ({
  getBudgets: vi.fn(async () => ({
    user_day: { over_limit: false },
    company_month: { over_limit: false },
  })),
  chat: vi.fn(async () => ({
    answer: 'Hola!',
    mode_used: 'standard',
    tools_used: [],
    cost_estimate_clp: 0,
    cached: false,
  })),
}))

describe('ChatPro', () => {
  it('habilita Enviar cuando hay mensaje y llama a chat', async () => {
    const qc = new QueryClient()
    render(
      <MemoryRouter>
        <QueryClientProvider client={qc}>
          <ChatPro />
        </QueryClientProvider>
      </MemoryRouter>
    )

    const textarea = await screen.findByLabelText(/Mensaje de chat/i)
    const sendBtn = await screen.findByRole('button', { name: /Enviar/i })
    expect(sendBtn).toBeDisabled()

    await userEvent.type(textarea, 'Hola mundo')
    expect(sendBtn).not.toBeDisabled()

    await userEvent.click(sendBtn)

    const { chat } = await import('../api/ai')
    expect(chat).toHaveBeenCalled()
  })
})