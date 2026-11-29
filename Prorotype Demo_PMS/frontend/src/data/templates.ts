// Menu 2.2 template bản gốc: loading and saving (PM-05, PM-06, PM-08). Every write carries the revision the screen
// shows; a stale one comes back as DR-05 and the screen asks to reload. Rules (BR-02, BR-08, BR-38) live in the backend.
import { useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type TemplateRow = S['TemplateRow']
export type Template = S['TemplateDetail']
export type TemplateIn = S['TemplateIn']
export type KraLine = S['KraLine']
export type KpiLine = S['KpiLine']
export type Level = S['Level']
export type LevelIn = S['LevelIn']
export type RubricChung = S['RubricChung']
export type RubricPart = 'range' | 'description' | 'both'

/** cycle = the cycle selector of 2.2 (decision 0022 B3): the campus status shown is the one of that cycle; '' = the
 *  backend's default (the cycle the reader's campus works on). */
export const useTemplates = (cycle = '') => useQuery({
  queryKey: ['templates', cycle], queryFn: () => unwrap(api.GET('/api/templates', { params: { query: cycle ? { cycle } : {} } })),
})

export const useTemplate = (code: string | undefined, cycle = '') => useQuery({
  queryKey: ['template', code, cycle], enabled: !!code, retry: false,
  queryFn: () => unwrap(api.GET('/api/templates/{code}', { params: { path: { code: code! }, query: cycle ? { cycle } : {} } })),
})

export const useTemplateHistory = (code: string | undefined) => useQuery({
  queryKey: ['template-history', code], enabled: !!code,
  queryFn: () => unwrap(api.GET('/api/templates/{code}/history', { params: { path: { code: code! } } })),
})

const path = (code: string) => ({ params: { path: { code } } })
const kpiPath = (code: string, kpi_code: string) => ({ params: { path: { code, kpi_code } } })

export const createTemplate = (body: TemplateIn) => api.POST('/api/templates', { body })

export const saveTemplate = (code: string, body: TemplateIn) => api.PUT('/api/templates/{code}', { ...path(code), body })

export const deleteTemplate = (code: string, revision: number) =>
  api.DELETE('/api/templates/{code}', { params: { path: { code }, query: { revision } } })

export const publishTemplate = (code: string, revision: number) => api.POST('/api/templates/{code}/publish', { ...path(code), body: { revision } })

export const revokeTemplate = (code: string, revision: number, reason: string) =>
  api.POST('/api/templates/{code}/revoke', { ...path(code), body: { revision, reason } })

export const editRubric = (code: string, kpi_code: string, revision: number, levels: LevelIn[]) =>
  api.PUT('/api/templates/{code}/rubrics/{kpi_code}', { ...kpiPath(code, kpi_code), body: { revision, levels } })

/** Rubric chung of the template (CR-011): the KPI lines still Default follow it (backend). */
export const editRubricChung = (code: string, revision: number, levels: LevelIn[]) =>
  api.PUT('/api/templates/{code}/rubric', { ...path(code), body: { revision, levels } })

export const resetRubricChung = (code: string, revision: number, part: RubricPart) =>
  api.POST('/api/templates/{code}/rubric/reset', { ...path(code), body: { revision, part } })

export const resetRubric = (code: string, kpi_code: string, revision: number, part: RubricPart) =>
  api.POST('/api/templates/{code}/rubrics/{kpi_code}/reset', { ...kpiPath(code, kpi_code), body: { revision, part } })
