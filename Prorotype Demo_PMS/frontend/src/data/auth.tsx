import { createContext, useContext, useState, type ReactNode } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api, getToken, setToken } from '@/data/api'
import type { components } from '@/data/schema'

export type Me = components['schemas']['MeOut']

type AuthState = {
  me: Me | undefined
  loading: boolean
  offline: boolean
  loadError: string
  signIn: (token: string) => Promise<void>
  signOut: () => void
}

const Ctx = createContext<AuthState | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const qc = useQueryClient()
  const [token, setTokenState] = useState<string | null>(() => getToken())
  const { data, isLoading, isError, error } = useQuery({
    queryKey: ['me', token],
    enabled: !!token,
    retry: false,
    queryFn: async () => {
      const { data, error, response } = await api.GET('/api/auth/me')
      const status = response.status
      if (status === 401) {
        setToken(null)
        setTokenState(null)
      }
      if (!data) throw error ?? new Error(`HTTP ${status}`)
      return data
    },
  })

  const signIn = async (t: string) => {
    qc.clear()
    setToken(t)
    setTokenState(t)
  }
  const signOut = () => {
    setToken(null)
    setTokenState(null)
    qc.clear()
  }
  return <Ctx.Provider value={{ me: token ? data : undefined, loading: !!token && isLoading, offline: !!token && isError, loadError: describe(error), signIn, signOut }}>{children}</Ctx.Provider>
}

function describe(e: unknown): string {
  if (!e) return ''
  if (e instanceof TypeError) return 'Không kết nối được backend (http://localhost:8000). Chạy scripts/dev.ps1 rồi tải lại trang.'
  const err = e as { code?: string; message?: string }
  if (err.message?.startsWith('HTTP 5')) return `Backend chưa sẵn sàng (${err.message}). Chạy scripts/dev.ps1 rồi tải lại trang.`
  return `Không lấy được thông tin đăng nhập: ${err.message ?? err.code ?? 'lỗi không xác định'}`
}

export function useAuth(): AuthState {
  const v = useContext(Ctx)
  if (!v) throw new Error('useAuth outside AuthProvider')
  return v
}
