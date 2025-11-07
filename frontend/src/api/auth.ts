import { get } from '../lib/api'

export async function getMe() {
  return get<{ name: string; company_name?: string; company_id?: number }>('/auth/me')
}

export async function googleStart() {
  return get<{ redirect_url: string }>('/auth/google/start')
}