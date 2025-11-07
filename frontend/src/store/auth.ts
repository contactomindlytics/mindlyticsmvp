import { create } from 'zustand'

type Session = {
  user_id?: number
  company_id?: number
  role?: string
  name?: string
  company_name?: string
}

type AuthState = {
  token: string | null
  session: Session | null
  setToken: (t: string) => void
  setSession: (s: Session | null) => void
  clear: () => void
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  session: null,
  setToken: (t) => {
    localStorage.setItem('mindlytics_token', t)
    set({ token: t })
  },
  setSession: (s) => set({ session: s }),
  clear: () => {
    localStorage.removeItem('mindlytics_token')
    set({ token: null, session: null })
  },
}))

export function rehydrateAuth() {
  const stored = localStorage.getItem('mindlytics_token')
  if (stored) {
    useAuthStore.getState().setToken(stored)
  }
}