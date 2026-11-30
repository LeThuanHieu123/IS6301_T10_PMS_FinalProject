// Year-End, employee side (INC-7a, brief INC-07 "INC-7a"): the block of menu 6 tab Year-End (the Mid-Year block plus `phase`
// and `ye`), its writes (Lưu nháp / Submit of the self rating, Tổng kết, files) and the extension of menu 3. The Mid-Year parts
// call these through data/midyear.ts when the block they hold is a Year-End one (phaseOf). Every write carries the revision
// (DR-05) and answers with the whole block again.
import { useQuery, type QueryClient } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type YearEnd = S['YearEnd']
export type YearEndInfo = S['YearEndInfo']
export type Phase = 'MY' | 'YE'
type Line = S['LineIn']
type Boxes = { achievements: string; strengths: string; challenges: string; improvements: string; action_plan: string }

/** Which round a block belongs to: a Year-End block says so, a Mid-Year block has no `phase`. */
export const phaseOf = (b: object | undefined | null): Phase => (b && (b as { phase?: string }).phase === 'YE' ? 'YE' : 'MY')

/** The Year-End part of a block (`ye`), or null for a Mid-Year block. */
export const yeOf = (b: object | undefined | null): YearEndInfo | null => (b as { ye?: YearEndInfo } | null)?.ye ?? null

const path = (id: string) => ({ params: { path: { gs_id: id } } })

export const useYearEnd = (id: string | null | undefined) => useQuery({
  queryKey: ['year-end', id], enabled: !!id, retry: false,
  queryFn: () => unwrap(api.GET('/api/goal-sheets/{gs_id}/year-end', path(id!))),
})

/** After a write: the block is the answer; the lists and the goal sheet that show its status reload. */
export function refreshYearEnd(qc: QueryClient, b: YearEnd) {
  qc.setQueryData(['year-end', b.goal_sheet_id], b)
  qc.invalidateQueries({ queryKey: ['mid-year', b.goal_sheet_id] })        // the page header shows the status from it (menu 6)
  qc.invalidateQueries({ queryKey: ['goal-sheet', b.goal_sheet_id] })
  qc.invalidateQueries({ queryKey: ['goal-sheet-history', b.goal_sheet_id] })
  qc.invalidateQueries({ queryKey: ['goal-sheets'] })
}

export const suggestYearEnd = (id: string, kpi_code: string, achievement: string) =>
  api.POST('/api/goal-sheets/{gs_id}/year-end/suggest', { ...path(id), body: { side: 'Employee', kpi_code, achievement } })

export const saveYearEndSelf = (id: string, revision: number, lines: Line[]) =>
  api.PUT('/api/goal-sheets/{gs_id}/year-end/self', { ...path(id), body: { revision, lines } })

export const submitYearEndSelf = (id: string, revision: number, lines: Line[]) =>
  api.POST('/api/goal-sheets/{gs_id}/year-end/self/submit', { ...path(id), body: { revision, lines } })

export const saveYearEndSummary = (id: string, revision: number, boxes: Boxes) =>
  api.PUT('/api/goal-sheets/{gs_id}/year-end/self/summary', { ...path(id), body: { revision, ...boxes } })

/** `kpi_code` null = a file of the Tổng kết tab; the content is already base64 (data/midyear.ts reads the file). */
export const uploadYearEndFile = (id: string, kpi_code: string | null, file_name: string, content_base64: string) =>
  api.POST('/api/goal-sheets/{gs_id}/year-end/attachments', { ...path(id), body: { kpi_code, side: 'Employee', file_name, content_base64 } })

export const removeYearEndFile = (aid: number) => api.DELETE('/api/year-end/attachments/{aid}', { params: { path: { aid } } })

/** Gia hạn tự đánh giá Year-End (menu 3, PM-23): the new due date (yyyy-mm-dd) and the reason. */
export const extendYearEnd = (id: string, revision: number, due_date: string, reason: string) =>
  api.POST('/api/goal-sheets/{gs_id}/year-end/extend', { ...path(id), body: { revision, due_date, reason } })
