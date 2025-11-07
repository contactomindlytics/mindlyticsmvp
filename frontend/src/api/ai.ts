import { get, post } from '../lib/api'

export type BudgetInfo = {
  limit_clp: number
  spent_clp: number
  remaining_clp: number
  over_limit: boolean
}

export async function getBudgets() {
  return get<{ user_day: BudgetInfo; company_month: BudgetInfo }>('/limits/budgets')
}

export async function getCosts(group_by: 'user' | 'company', window: 'day' | 'month') {
  return get<{ spent_clp: number; breakdown?: Record<string, number> }>(
    '/metrics/ai/costs',
    { group_by, window }
  )
}

export async function chat(payload: { message: string; want_premium?: boolean; project_id?: string; task_id?: string }) {
  return post<{
    answer: string
    mode_used: 'standard' | 'premium'
    tools_used?: string[]
    cost_estimate_clp?: number
    cached?: boolean
    explanation?: string
  }>('/ai/chat', payload)
}