// Menu 8.2 Appraisal Cycle: loading and saving (PM-09). Campus HR works on his campus; Corporate HR reads every cycle.
import { useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type CycleRow = S['CycleRow']
export type Cycle = S['CycleDetail']
export type CycleIn = S['CycleIn']
export type CycleEvent = S['CycleEvent']

export const useCycles = () => useQuery({ queryKey: ['cycles'], queryFn: () => unwrap(api.GET('/api/cycles')) })

export const useCycle = (id: number | undefined) => useQuery({
  queryKey: ['cycle', id], enabled: !!id, retry: false,
  queryFn: () => unwrap(api.GET('/api/cycles/{cycle_id}', { params: { path: { cycle_id: id! } } })),
})

export const useCycleHistory = (id: number | undefined) => useQuery({
  queryKey: ['cycle-history', id], enabled: !!id,
  queryFn: () => unwrap(api.GET('/api/cycles/{cycle_id}/history', { params: { path: { cycle_id: id! } } })),
})

/** Clone form values: the source's dates moved to `year`, never its policy (BR-35.5). */
export const useClonePreview = (id: number | undefined, year: number) => useQuery({
  queryKey: ['cycle-clone', id, year], enabled: !!id, retry: false,
  queryFn: () => unwrap(api.GET('/api/cycles/{cycle_id}/clone-preview', { params: { path: { cycle_id: id! }, query: { year } } })),
})

export const createCycle = (body: CycleIn) => api.POST('/api/cycles', { body })

export const saveCycle = (id: number, body: CycleIn) => api.PUT('/api/cycles/{cycle_id}', { params: { path: { cycle_id: id } }, body })

export const activateCycle = (id: number) => api.POST('/api/cycles/{cycle_id}/activate', { params: { path: { cycle_id: id } } })
