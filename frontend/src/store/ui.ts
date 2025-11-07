import { create } from 'zustand'

type Theme = 'light' | 'dark'

type UIState = {
  theme: Theme
  sidebarCollapsed: boolean
  setTheme: (t: Theme) => void
  toggleTheme: () => void
  setSidebarCollapsed: (v: boolean) => void
}

export const useUIStore = create<UIState>((set, get) => ({
  theme: 'light',
  sidebarCollapsed: false,
  setTheme: (t) => set({ theme: t }),
  toggleTheme: () => set({ theme: get().theme === 'light' ? 'dark' : 'light' }),
  setSidebarCollapsed: (v) => set({ sidebarCollapsed: v }),
}))