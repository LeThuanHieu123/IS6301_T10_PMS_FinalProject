// Typed API client generated from the backend OpenAPI (plan 3.5). Never hand-write request types.
import createClient, { type Middleware } from 'openapi-fetch'
import type { paths } from './schema'

export const TOKEN_KEY = 'pms.token'

export function getToken(): string | null {
  try {
    return sessionStorage.getItem(TOKEN_KEY)
  } catch {
    return null
  }
}

export function setToken(token: string | null) {
  try {
    if (token) sessionStorage.setItem(TOKEN_KEY, token)
    else sessionStorage.removeItem(TOKEN_KEY)
  } catch {
    /* storage blocked: the session simply ends on reload */
  }
}

const auth: Middleware = {
  async onRequest({ request }) {
    const t = getToken()
    if (t) request.headers.set('Authorization', `Bearer ${t}`)
    return request
  },
}

export const api = createClient<paths>({ baseUrl: window.location.origin })
api.use(auth)

/** Error body of the backend (design 04 §2): 401 AUTH, 403 PM-xx, 409 BR / DR / TR, 422 VALIDATION. */
export type ApiError = { code: string; message?: string; detail?: unknown; fields?: Record<string, string> }

export function errorText(e: unknown): string {
  if (e instanceof Error) return e.message
  const err = e as ApiError | undefined
  if (!err) return 'Lỗi không xác định'
  if (err.message) return err.code ? `${err.message} (${err.code})` : err.message
  return err.code ?? 'Lỗi không xác định'
}

/** Throws the backend error body so screens can show "ngoài phạm vi" (403 PM-02) as it is. */
export async function unwrap<T>(p: Promise<{ data?: T; error?: unknown }>): Promise<T> {
  const { data, error } = await p
  if (error || data === undefined) throw error ?? new Error('Không có dữ liệu')
  return data
}

/** Per-field reasons of a refused save ({ field: message }), shown under each input of a form. */
export function fieldErrors(e: unknown): Record<string, string> {
  return (e as ApiError | undefined)?.fields ?? {}
}
