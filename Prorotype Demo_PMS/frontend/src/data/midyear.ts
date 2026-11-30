// Mid-Year (INC-6): the block of a goal sheet for menu 6 (employee), menu 5 (person rating) and menu 3 (tab Mid-Year),
// its writes (Lưu nháp / Submit of each side, comments, files) and the lists of menu 5 / 6. Every write carries the
// revision (DR-05) and answers with the whole block again. Progress and suggested levels come from the backend (suggest).
// The same parts show the Year-End block of the employee (INC-7a): the writes below take its `phase` and go to data/yearend.ts.
import { useQuery, type QueryClient } from '@tanstack/react-query'
import { api, getToken, unwrap } from '@/data/api'
import type { components } from '@/data/schema'
import {
  refreshYearEnd, removeYearEndFile, saveYearEndSide, saveYearEndSummary, submitYearEndSide, suggestYearEnd, uploadYearEndFile,
  type Phase, type YearEnd,
} from '@/data/yearend'

type S = components['schemas']
export type MidYear = S['MidYear']
export type MyKpi = S['MyKpi']
export type MyKra = S['MyKra']
export type SideOut = S['SideOut']
export type CommentOut = S['CommentOut']
export type ReplyOut = S['CommentOut']          // a reply is a comment with replies under it (BR-16.5, three tiers, CR-026)
export type Reactions = S['Reactions']
export type SummarySide = S['SummarySide']
export type ReactionKind = 'like' | 'love' | 'clap' | 'wow' | 'sad'
export type FileOut = S['FileOut']
export type Suggestion = S['Suggestion']
export type TeamRow = S['TeamRow']
export type LineIn = S['LineIn']
export type Side = 'Employee' | 'L1'

const path = (id: string) => ({ params: { path: { gs_id: id } } })

export const useMidYear = (id: string | null | undefined) => useQuery({
  queryKey: ['mid-year', id], enabled: !!id, retry: false,
  queryFn: () => unwrap(api.GET('/api/goal-sheets/{gs_id}/mid-year', path(id!))),
})

export const useTeamReview = (cycle: string) => useQuery({
  queryKey: ['team-review', cycle],
  queryFn: () => unwrap(api.GET('/api/team-review', { params: { query: cycle ? { cycle } : {} } })),
})

export const useMyAppraisal = (cycle: string) => useQuery({
  queryKey: ['my-appraisal', cycle],
  queryFn: () => unwrap(api.GET('/api/my-appraisal', { params: { query: cycle ? { cycle } : {} } })),
})

/** After a write: the block is the answer; lists that show its dates and counts reload. */
export function refresh(qc: QueryClient, b: MidYear) {
  if ((b as Partial<YearEnd>).phase === 'YE') return refreshYearEnd(qc, b as YearEnd)
  qc.setQueryData(['mid-year', b.goal_sheet_id], b)
  qc.invalidateQueries({ queryKey: ['team-review'] })
  qc.invalidateQueries({ queryKey: ['goal-sheet', b.goal_sheet_id] })
  qc.invalidateQueries({ queryKey: ['goal-sheets'] })
}

export const suggest = (id: string, side: Side, kpi_code: string, achievement: string, phase: Phase = 'MY') => phase === 'YE'
  ? suggestYearEnd(id, kpi_code, achievement, side)
  : api.POST('/api/goal-sheets/{gs_id}/mid-year/suggest', { ...path(id), body: { side, kpi_code, achievement } })

const SIDE_PATH: Record<Side, string> = { Employee: 'self', L1: 'l1' }

export const saveSide = (id: string, side: Side, revision: number, lines: LineIn[], phase: Phase = 'MY') => phase === 'YE'
  ? saveYearEndSide(id, revision, lines, side)
  : api.PUT('/api/goal-sheets/{gs_id}/mid-year/{side}', { params: { path: { gs_id: id, side: SIDE_PATH[side] } }, body: { revision, lines } })

export const submitSide = (id: string, side: Side, revision: number, lines: LineIn[], phase: Phase = 'MY') => phase === 'YE'
  ? submitYearEndSide(id, revision, lines, side)
  : api.POST('/api/goal-sheets/{gs_id}/mid-year/{side}/submit', { params: { path: { gs_id: id, side: SIDE_PATH[side] } }, body: { revision, lines } })

/** A comment; with `parent_id` a reply to a comment or a reply (BR-16.5); `files` go with it (BR-16.7). It is a form: the typed
 *  body only says which fields exist, the serializer puts the files in. */
export const addComment = (id: string, content: string, kpi_code: string | null, parent_id: number | null = null, files: File[] = []) =>
  api.POST('/api/goal-sheets/{gs_id}/comments', {
    ...path(id),
    body: { text: content },
    bodySerializer: () => {
      const form = new FormData()
      form.append('text', content)
      if (kpi_code) form.append('kpi_code', kpi_code)
      if (parent_id !== null) form.append('parent_id', String(parent_id))
      files.forEach((f) => form.append('files', f))
      return form
    },
  })

/** The caller's reaction on a comment or reply; null takes it back (BR-16.6). */
export const reactTo = (feedback_id: number, reaction: ReactionKind | null) =>
  api.PUT('/api/comments/{feedback_id}/reaction', { params: { path: { feedback_id } }, body: { reaction } })

export const SUMMARY_BOXES = ['achievements', 'strengths', 'challenges', 'improvements', 'action_plan'] as const
export type SummaryBoxes = Record<(typeof SUMMARY_BOXES)[number], string>

/** The five boxes of the Tổng kết tab of one side (BR-47.1); the answer is the whole block. */
export const saveSummary = (id: string, side: Side, revision: number, boxes: SummaryBoxes, phase: Phase = 'MY') => phase === 'YE'
  ? saveYearEndSummary(id, revision, boxes, side)
  : api.PUT('/api/goal-sheets/{gs_id}/mid-year/{side}/summary', { params: { path: { gs_id: id, side: SIDE_PATH[side] } }, body: { revision, ...boxes } })

export const removeFile = (aid: number, phase: Phase = 'MY') => phase === 'YE'
  ? removeYearEndFile(aid)
  : api.DELETE('/api/attachments/{aid}', { params: { path: { aid } } })

function asBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const r = new FileReader()
    r.onload = () => resolve(String(r.result).split(',')[1] ?? '')
    r.onerror = () => reject(r.error)
    r.readAsDataURL(file)
  })
}

/** `kpi_code` null = a file of the Tổng kết tab (BR-47.2). */
export async function uploadFile(id: string, kpi_code: string | null, side: Side, file: File, phase: Phase = 'MY') {
  const content_base64 = await asBase64(file)
  if (phase === 'YE') return uploadYearEndFile(id, kpi_code, file.name, content_base64, side)
  return api.POST('/api/goal-sheets/{gs_id}/attachments', { ...path(id), body: { kpi_code, side, file_name: file.name, content_base64 } })
}

/** The browser saves the file; the request carries the token, so a plain link cannot be used. */
export async function downloadFile(f: FileOut): Promise<string | null> {
  const res = await fetch(`/api/attachments/${f.id}`, { headers: { Authorization: `Bearer ${getToken() ?? ''}` } })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    return body.message ?? 'Không tải được file'
  }
  const url = URL.createObjectURL(await res.blob())
  const a = document.createElement('a')
  a.href = url
  a.download = f.name
  a.click()
  URL.revokeObjectURL(url)
  return null
}
