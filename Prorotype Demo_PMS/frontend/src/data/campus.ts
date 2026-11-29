// Bản campus of a template (menu 2.2, INC-4): loading the requests and the writes of Campus HR (PM-11: Apply, propose,
// Theo / Giữ a new version, Withdraw) and Corporate HR (PM-12: approve, reject). Every campus write carries the revision of
// the bản campus the screen shows (DR-05). Rules (BR-02.3, BR-10, BR-39.6, BR-40, BR-41) live in the backend.
import { useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type CampusBlock = S['CampusBlock']
export type CampusChange = S['CampusChange']
export type Outcome = S['Outcome']
export type RequestRow = S['RequestRow']
export type RequestGroup = S['RequestGroup']
export type ChangeMark = S['ChangeMark']
export type RequestDetail = S['RequestDetail']
export type RequestLine = S['RequestLine']
export type ProposalIn = S['ProposalIn']
export type LevelIn = S['LevelIn']

/** Tab "Yêu cầu sửa đổi" (CR-018, DR-50): the requests grouped by template, every status, and the number on the tab
 *  (templates with a request waiting). Corporate HR every campus, Campus HR his campus (the backend filters). */
export const useCampusRequests = (enabled = true, cycle = '') => useQuery({
  queryKey: ['campus-requests', cycle], enabled,
  queryFn: () => unwrap(api.GET('/api/campus-requests', { params: { query: cycle ? { cycle } : {} } })),
})

export const useRequest = (req: string | undefined) => useQuery({
  queryKey: ['campus-request', req], enabled: !!req, retry: false,
  queryFn: () => unwrap(api.GET('/api/campus-requests/{req}', { params: { path: { req: req! } } })),
})

const campusPath = (code: string, org: string) => ({ params: { path: { code, org } } })
const reqPath = (req: string) => ({ params: { path: { req } } })

/** Apply = Apply Template Library to Employee (decision 0022 B1): follow (theo hết / bản mang sang), approved (bản đã
 *  duyệt), original (nguyên bản gốc); the system then gives goals. check = the confirm box, nothing saved. */
export type ApplyMode = 'follow' | 'approved' | 'original'
export type ApplyOut = S['ApplyOut']
export const applyCampus = (code: string, org: string, mode: ApplyMode, revision: number, check = false) =>
  api.POST('/api/templates/{code}/campus/{org}/apply', { ...campusPath(code, org), body: { mode, revision, check } })

/** Reset To Default of a rubric being written in a proposal (BR-07.2), worked out by the backend; part 'both' with no
 *  levels = the starting rubric of a KPI (bản gốc, or the rubric chung for a KPI the campus adds). Nothing is saved. */
export const resetCampusRubric = (code: string, org: string, kpi_code: string, part: 'range' | 'description' | 'both', levels: LevelIn[]) =>
  api.POST('/api/templates/{code}/campus/{org}/rubric-reset', { ...campusPath(code, org), body: { kpi_code, part, levels } })

export const proposeCampus = (code: string, org: string, body: ProposalIn) =>
  api.POST('/api/templates/{code}/campus/{org}/proposal', { ...campusPath(code, org), body })

export const answerVersion = (code: string, org: string, keep: string[], note: string, revision: number, check: boolean) =>
  api.POST('/api/templates/{code}/campus/{org}/version', { ...campusPath(code, org), body: { keep, note, revision, check } })

export const approveRequest = (req: string, comment: string) =>
  api.POST('/api/campus-requests/{req}/approve', { ...reqPath(req), body: { comment: comment || null } })

export const rejectRequest = (req: string, reason: string, line_reasons: Record<string, string>) =>
  api.POST('/api/campus-requests/{req}/reject', { ...reqPath(req), body: { reason, line_reasons } })

export const withdrawRequest = (req: string, reason: string) =>
  api.POST('/api/campus-requests/{req}/withdraw', { ...reqPath(req), body: { reason: reason || null } })
