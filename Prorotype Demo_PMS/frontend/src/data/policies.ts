// Menu 8.1 Appraisal Policy: loading and saving (PM-10). Every rule (BR-35) is checked by the backend; a refused save
// comes back as { code, message, fields } so the form shows each reason under its input.
import { useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type PolicyRow = S['PolicyRow']
export type Policy = S['PolicyDetail']
export type PolicyIn = S['PolicyIn']
export type PolicyHistoryRow = S['HistoryRow']

export const usePolicies = () => useQuery({ queryKey: ['policies'], queryFn: () => unwrap(api.GET('/api/policies')) })

export const usePolicy = (code: string | undefined) => useQuery({
  queryKey: ['policy', code], enabled: !!code, retry: false,
  queryFn: () => unwrap(api.GET('/api/policies/{code}', { params: { path: { code: code! } } })),
})

export const usePolicyHistory = (code: string | undefined) => useQuery({
  queryKey: ['policy-history', code], enabled: !!code,
  queryFn: () => unwrap(api.GET('/api/policies/{code}/history', { params: { path: { code: code! } } })),
})

export const createPolicy = (body: PolicyIn) => api.POST('/api/policies', { body })

export const savePolicy = (code: string, body: PolicyIn) => api.PUT('/api/policies/{code}', { params: { path: { code } }, body })

export const togglePolicy = (code: string, active: boolean) =>
  api.POST('/api/policies/{code}/toggle', { params: { path: { code } }, body: { active } })

export const deletePolicy = (code: string) => api.DELETE('/api/policies/{code}', { params: { path: { code } } })
