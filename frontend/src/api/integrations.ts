import { get, post } from '../lib/api'
import { z } from 'zod'

const RawGoogleStatusSchema = z.object({
  status: z.enum(['linked', 'not_linked']).optional(),
  linked: z.boolean().optional(),
  provider: z.string().optional(),
  scopes: z.union([z.array(z.string()), z.string(), z.record(z.string(), z.unknown())]).optional(),
  has_refresh_token: z.boolean().optional(),
})

type GoogleStatus = {
  linked: boolean
  scopes: string[]
  has_refresh_token?: boolean
}

function normalizeScopes(scopes: unknown): string[] {
  if (Array.isArray(scopes)) return scopes.filter((s) => typeof s === 'string') as string[]
  if (typeof scopes === 'string') return scopes.split(/\s+/).filter(Boolean)
  if (scopes && typeof scopes === 'object') return Object.keys(scopes as Record<string, unknown>)
  return []
}

export async function googleStatus(): Promise<GoogleStatus> {
  const raw = await get<unknown>('/integrations/google/status')
  const parsed = RawGoogleStatusSchema.safeParse(raw)
  if (!parsed.success) {
    // Fallback seguro
    return { linked: false, scopes: [], has_refresh_token: false }
  }
  const data = parsed.data
  const linked = typeof data.linked === 'boolean' ? data.linked : data.status === 'linked'
  return {
    linked,
    scopes: normalizeScopes(data.scopes),
    has_refresh_token: data.has_refresh_token,
  }
}

export async function googleConnect() {
  return post<{ redirect_url: string }>('/integrations/google/connect')
}