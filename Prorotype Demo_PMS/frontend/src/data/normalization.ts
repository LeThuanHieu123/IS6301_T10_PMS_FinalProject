// Menu 4 Normalization: loading and saving (PM-32 - PM-36, Corporate HR only). Numbers come as Decimal strings from the
// backend; the screen only formats them (lib/norm.ts), never computes a level or a score.
import { useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type PoolRow = S['PoolRow']
export type Board = S['Board']
export type Member = S['Member']
export type LevelRow = S['LevelRow']
export type Preview = S['Preview']
export type RecordRow = S['RecordRow']
export type NormSettings = S['SettingsOut']
export type GuidelineIn = S['GuidelineIn']
export type NormCycle = S['NormCycle']
export type PublishInfo = S['PublishInfo']

const path = (cycle_id: number) => ({ params: { path: { cycle_id } } })

// Selector "Chu kỳ" of menu 4, the same as menu 3 (CR-033): cycle names from the backend, newest first.
export const usePoolCycles = () => useQuery({
  queryKey: ['pool-cycles'], queryFn: () => unwrap(api.GET('/api/pools/cycles')),
})

export const usePools = (year: number | undefined) => useQuery({
  queryKey: ['pools', year], enabled: !!year, queryFn: () => unwrap(api.GET('/api/pools', { params: { query: { year: year! } } })),
})

export const useBoard = (id: number | undefined) => useQuery({
  queryKey: ['board', id], enabled: !!id, retry: false,
  queryFn: () => unwrap(api.GET('/api/pools/{cycle_id}/board', path(id!))),
})

export const useRecords = (id: number | undefined) => useQuery({
  queryKey: ['norm-records', id], enabled: !!id,
  queryFn: () => unwrap(api.GET('/api/pools/{cycle_id}/records', path(id!))),
})

// Settings of the cycle being viewed (CR-034 B4, BR-27.3): a published one gives the snapshot kept at its publish, read only.
export const useNormSettings = (cycle_id: number | undefined, enabled = true) => useQuery({
  queryKey: ['norm-settings', cycle_id ?? null], enabled,
  queryFn: () => unwrap(api.GET('/api/normalization/settings', { params: { query: { cycle_id } } })),
})

export const previewLevels = (id: number, level_code: string | null, people: Record<string, string> | null) =>
  unwrap(api.POST('/api/pools/{cycle_id}/preview', { ...path(id), body: { level_code, people } }))

// `revision` = the board revision the screen read: a board another Corporate HR changed since is refused (409 DR-05).
export const applyPool = (id: number, level_code: string, reason: string, revision: number) =>
  api.POST('/api/pools/{cycle_id}/level', { ...path(id), body: { level_code, reason, revision } })

export const applyPerson = (gs_id: string, level_code: string, reason: string, revision: number) =>
  api.POST('/api/goal-sheets/{gs_id}/norm-level', { params: { path: { gs_id } }, body: { level_code, reason, revision } })

// `reason` = why the people still without a level keep their score (No Change 0%, BR-24.2, CR-033); null when there is nobody.
export const publishPool = (id: number, revision: number, reason: string | null) =>
  api.POST('/api/pools/{cycle_id}/publish', { ...path(id), body: { revision, reason } })

export const saveNormSettings = (guideline: GuidelineIn[], min_pool_size: number | null, cycle_id: number | null) =>
  api.PUT('/api/normalization/settings', { body: { guideline, min_pool_size, cycle_id } })

export const closeCycle = (id: number) => api.POST('/api/cycles/{cycle_id}/close', path(id))
