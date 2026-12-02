// Year-End (brief INC-07 "INC-7a", "INC-7b"): the block of menus 6, 5 and 3 tab Year-End (the Mid-Year block plus `phase`, `ye`,
// `score`, `talk`), its writes (Lưu nháp / Submit of each side, Tổng kết, files), the extension of menu 3 and the talk L1 ↔ HR. The Mid-Year parts
// call these through data/midyear.ts when the block they hold is a Year-End one (phaseOf). Every write carries the revision
// (DR-05) and answers with the whole block again.
import { useQuery, type QueryClient } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type YearEnd = S['YearEnd']
export type YearEndInfo = S['YearEndInfo']
export type YearEndScore = S['YearEndScore']
export type TalkOut = S['TalkOut']
export type FinalResult = S['FinalResult']
export type YeSide = 'Employee' | 'L1'
export type Phase = 'MY' | 'YE'
type Line = S['LineIn']
type Boxes = { achievements: string; strengths: string; challenges: string; improvements: string; action_plan: string }

/** Which round a block belongs to: a Year-End block says so, a Mid-Year block has no `phase`. */
export const phaseOf = (b: object | undefined | null): Phase => (b && (b as { phase?: string }).phase === 'YE' ? 'YE' : 'MY')

/** The score part of a Year-End block (after the L1 Submit, never for the employee), else null. */
export const scoreOf = (b: object | undefined | null): YearEndScore | null => (b as { score?: YearEndScore | null } | null)?.score ?? null

/** The talk L1 ↔ HR of a Year-End block: null when the reader may not see it (the employee, VIS-6) or for a Mid-Year block. */
export const talkOf = (b: object | undefined | null): TalkOut[] | null => (b as { talk?: TalkOut[] | null } | null)?.talk ?? null

/** The result after publish (INC-8, PM-35): null before publish; for the employee no percent and no score (Q-04). */
export const finalOf = (b: object | undefined | null): FinalResult | null => (b as { final?: FinalResult | null } | null)?.final ?? null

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

const SIDE_PATH: Record<YeSide, string> = { Employee: 'self', L1: 'l1' }
const sidePath = (id: string, side: YeSide) => ({ params: { path: { gs_id: id, side: SIDE_PATH[side] } } })

export const suggestYearEnd = (id: string, kpi_code: string, achievement: string, side: YeSide = 'Employee') =>
  api.POST('/api/goal-sheets/{gs_id}/year-end/suggest', { ...path(id), body: { side, kpi_code, achievement } })

export const saveYearEndSide = (id: string, revision: number, lines: Line[], side: YeSide = 'Employee') =>
  api.PUT('/api/goal-sheets/{gs_id}/year-end/{side}', { ...sidePath(id, side), body: { revision, lines } })

export const submitYearEndSide = (id: string, revision: number, lines: Line[], side: YeSide = 'Employee') =>
  api.POST('/api/goal-sheets/{gs_id}/year-end/{side}/submit', { ...sidePath(id, side), body: { revision, lines } })

export const saveYearEndSummary = (id: string, revision: number, boxes: Boxes, side: YeSide = 'Employee') =>
  api.PUT('/api/goal-sheets/{gs_id}/year-end/{side}/summary', { ...sidePath(id, side), body: { revision, ...boxes } })

/** `kpi_code` null = a file of the Tổng kết tab; the content is already base64 (data/midyear.ts reads the file). */
export const uploadYearEndFile = (id: string, kpi_code: string | null, file_name: string, content_base64: string, side: YeSide = 'Employee') =>
  api.POST('/api/goal-sheets/{gs_id}/year-end/attachments', { ...path(id), body: { kpi_code, side, file_name, content_base64 } })

/** Trao đổi nội bộ L1 ↔ HR (PM-22): on the whole goal sheet (kpi_code null) or one KPI; the answer is the whole block. */
export const addTalk = (id: string, content: string, kpi_code: string | null) =>
  api.POST('/api/goal-sheets/{gs_id}/year-end/talk', { ...path(id), body: { content, kpi_code } })

/** Demo tools (CR-001): every goal sheet of 2026 still open gets its self rating and its L1 rating. */
export const generateYearEnd = () => api.POST('/api/demo/year-end/generate', {})

export const removeYearEndFile = (aid: number) => api.DELETE('/api/year-end/attachments/{aid}', { params: { path: { aid } } })

/** Gia hạn tự đánh giá Year-End (menu 3, PM-23): the new due date (yyyy-mm-dd) and the reason. */
export const extendYearEnd = (id: string, revision: number, due_date: string, reason: string) =>
  api.POST('/api/goal-sheets/{gs_id}/year-end/extend', { ...path(id), body: { revision, due_date, reason } })
