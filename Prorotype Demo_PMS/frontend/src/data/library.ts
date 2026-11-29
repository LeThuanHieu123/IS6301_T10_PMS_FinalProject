// Menu 2.1 KRA - KPI Library: loading and saving (PM-04). Every rule (BR-42) is checked by the backend; a refused save
// comes back as { code, message, fields } so the form shows each reason under its input.
import { useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type KraRow = S['KraRow']
export type KpiRow = S['KpiRow']
export type Kpi = S['KpiDetail']
export type KpiIn = S['KpiIn']

export const useKras = () => useQuery({ queryKey: ['kras'], queryFn: () => unwrap(api.GET('/api/kras')) })

export const useKpis = () => useQuery({ queryKey: ['kpis'], queryFn: () => unwrap(api.GET('/api/kpis')) })

export const useKpi = (code: string | undefined) => useQuery({
  queryKey: ['kpi', code], enabled: !!code, retry: false,
  queryFn: () => unwrap(api.GET('/api/kpis/{code}', { params: { path: { code: code! } } })),
})

export type KraIn = S['KraIn']

export const createKra = (body: KraIn) => api.POST('/api/kras', { body })

/** Sửa a KRA: its name and Mô tả (CR-015 mục 4); the code never changes (DR-44). */
export const saveKra = (code: string, body: KraIn) => api.PUT('/api/kras/{code}', { params: { path: { code } }, body })

/** Kích hoạt / Hủy kích hoạt a KRA (decision 0014 B2): the normal on / off of the library. */
export const activateKra = (code: string) => api.POST('/api/kras/{code}/activate', { params: { path: { code } } })

export const inactivateKra = (code: string) => api.POST('/api/kras/{code}/inactivate', { params: { path: { code } } })

export const createKpi = (body: KpiIn) => api.POST('/api/kpis', { body })

/** Checks a KPI form without saving (dialog "Tạo KPI mới" of a template: the KPI is saved with the template). */
export const checkKpi = (body: KpiIn) => api.POST('/api/kpis/check', { body })

export const saveKpi = (code: string, body: KpiIn) => api.PUT('/api/kpis/{code}', { params: { path: { code } }, body })

export const activateKpi = (code: string) => api.POST('/api/kpis/{code}/activate', { params: { path: { code } } })

export const inactivateKpi = (code: string) => api.POST('/api/kpis/{code}/inactivate', { params: { path: { code } } })
