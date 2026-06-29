import { create } from 'zustand'
import api from '../api/client'

interface AuthState {
  isAuthenticated: boolean
  username: string | null
  login: (username: string, password: string) => Promise<void>
  logout: () => Promise<void>
  checkAuth: () => Promise<void>
}

export const useAuthStore = create<AuthState>((set) => ({
  isAuthenticated: !!localStorage.getItem('authenticated'),
  username: localStorage.getItem('username'),

  login: async (username: string, password: string) => {
    const resp = await api.post('/auth/login', { username, password })
    localStorage.setItem('authenticated', 'true')
    localStorage.setItem('username', resp.data.username)
    api.defaults.headers.common['Authorization'] = `Bearer ${resp.data.access_token}`
    set({ isAuthenticated: true, username: resp.data.username })
  },

  logout: async () => {
    await api.post('/auth/logout')
    localStorage.removeItem('authenticated')
    localStorage.removeItem('username')
    delete api.defaults.headers.common['Authorization']
    set({ isAuthenticated: false, username: null })
  },

  checkAuth: async () => {
    try {
      const resp = await api.get('/auth/me')
      set({ isAuthenticated: true, username: resp.data.username })
    } catch {
      localStorage.removeItem('authenticated')
      set({ isAuthenticated: false, username: null })
    }
  },
}))
