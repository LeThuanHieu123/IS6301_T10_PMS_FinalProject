// Menu 3 Employee Goal Setting (INC-5): loading goal sheets and the writes of Campus HR (PM-16 giao lại thủ công, one row
// or several), Corporate HR (PM-16 on goal sheets of a Campus HR) and the Employee (PM-17: open a rubric, Submit). No Apply
// here: the Campus HR presses Apply at menu 2.2 and the system gives goals (decision 0022 B1). Every write on a goal sheet
// carries its revision (DR-05). Rules live in the backend (services/goal).
import { useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type GoalList = S['GoalList']
export type GoalRow = S['GoalRow']
export type GoalDetail = S['GoalDetail']
export type GoalKra = S['GoalKra']
export type GoalKpi = S['GoalKpi']
export type AssignPreview = S['AssignPreview']
export type Choice = S['Choice']
export type GoalHistoryRow = S['GoalHistoryRow']

export const useGoalSheets = (cycle: string) => useQuery({
  queryKey: ['goal-sheets', cycle],
  queryFn: () => unwrap(api.GET('/api/goal-sheets', { params: { query: cycle ? { cycle } : {} } })),
})

export const useGoalSheet = (id: string) => useQuery({
  queryKey: ['goal-sheet', id], enabled: !!id, retry: false,
  queryFn: () => unwrap(api.GET('/api/goal-sheets/{gs_id}', { params: { path: { gs_id: id } } })),
})

export const useGoalHistory = (id: string) => useQuery({
  queryKey: ['goal-sheet-history', id], enabled: !!id,
  queryFn: () => unwrap(api.GET('/api/goal-sheets/{gs_id}/history', { params: { path: { gs_id: id } } })),
})

const path = (id: string) => ({ params: { path: { gs_id: id } } })

/** Recorded only when the employee himself opens it (BR-15.1); the answer says if Submit is on now. */
export const markRubricViewed = (id: string, kpi_code: string) =>
  api.POST('/api/goal-sheets/{gs_id}/rubric-viewed', { ...path(id), body: { kpi_code } })

export const submitGoals = (id: string, revision: number) => api.POST('/api/goal-sheets/{gs_id}/submit', { ...path(id), body: { revision } })

/** Giao lại template for several rows "trùng template" at once (decision 0022 B3); one refused row refuses all. */
export const reassignMany = (sheets: { goal_sheet_id: string; revision: number | null }[], template_code: string, check = false) =>
  api.POST('/api/goal-sheets/reassign', { body: { sheets, template_code, check } })

export const reassignGoals = (id: string, template_code: string, revision: number, check = false) =>
  api.POST('/api/goal-sheets/{gs_id}/reassign', { ...path(id), body: { template_code, revision, check } })
